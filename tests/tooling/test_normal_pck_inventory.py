"""Directory-only checks; neither game assets nor browser/CI execution are required."""
import hashlib
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest

from tools.ci import normal_pck_inventory as inv


class Pack:
    """An ordinary standalone v3 layout with real data bytes for independent test slicing."""
    def __init__(self, rows):
        self.data = bytearray(112)
        directory = bytearray(struct.pack("<I", len(rows)))
        self.records = []
        for name, payload in rows:
            offset = len(self.data)
            self.data += payload + bytes(-len(payload) % 16)
            path = name.encode()
            padded = path + bytes(-len(path) % 4)
            self.records.append((len(directory), len(padded)))
            directory += struct.pack("<I", len(padded)) + padded
            directory += struct.pack("<QQ16sI", offset - 112, len(payload),
                                     hashlib.md5(payload, usedforsecurity=False).digest(), 0)
        self.directory = len(self.data)
        self.data[:104] = inv.HEADER.pack(b"GDPC", 3, 4, 6, 3, 2, 112, self.directory, bytes(64))
        self.data += directory

    def meta(self, row):
        start, pad = self.records[row]
        return self.directory + start + 4 + pad

    def read(self):
        return inv.inventory(io.BytesIO(self.data), len(self.data))


class DirectoryTests(unittest.TestCase):
    def test_realistic_lookup_groups_and_declared_only_duplicates(self):
        src = "assets/exterior/blossom/PearlExitTurn.png"
        token = hashlib.md5(("res://" + src).encode(), usedforsecurity=False).hexdigest()
        texture = ".godot/imported/PearlExitTurn.png-" + token + ".ctex"
        data = [(src + ".import", b"import config"), (texture, b"X" * 199),
                ("assets/audio/\u5c0f\u53f6.ogg", b"equal"), ("scripts/twin.gdc", b"equal"),
                ("web/zero.bin", b""), ("data/a.json", b"x"),
                (".godot/imported/unmapped.ctex", b"unmapped")]
        p = Pack(data)
        trace = []

        class Guard(io.BytesIO):
            def read(self, n=-1):
                off = self.tell()
                self_test.assertTrue(n >= 0 and (off + n <= 104 or off >= p.directory))
                trace.append((off, n))
                return super().read(n)

        self_test = self
        r = inv.inventory(Guard(p.data), len(p.data))
        self.assertEqual(trace, [(0, 104), (p.directory, len(p.data) - p.directory)])
        self.assertEqual(r["pck_bytes_read"], sum(n for _, n in trace))
        self.assertEqual(r["member_stored_bytes"], sum(len(b) for _, b in data))
        self.assertEqual(r["member_stored_bytes"] + r["header_alignment_and_directory_bytes"], len(p.data))
        self.assertEqual(sum(v[2] for v in r["groups"]), r["member_stored_bytes"])
        self.assertIn(["exterior: parking departure", 1, 199], r["groups"])
        self.assertIn(["import metadata", 1, 13], r["groups"])
        self.assertIn(["imported; source unmapped", 1, 8], r["groups"])
        self.assertEqual(r["duplicate_metadata_hints"],
                         [[5, hashlib.md5(b"equal", usedforsecurity=False).hexdigest(), 2]])
        for name, off, size, digest in r["members"]:
            self.assertEqual(bytes(p.data[off:off + size]), dict(data)[name])
        # No misleading digest or duplicate group when the table doesn't declare a checksum.
        for i in (2, 3):
            m = p.meta(i)
            p.data[m+16:m+32] = bytes(16)
        self.assertEqual(p.read()["duplicate_metadata_hints"], [])
        self.assertIsNone(next(row[3] for row in p.read()["members"] if row[0].endswith("twin.gdc")))

    def test_header_and_index_envelopes(self):
        for off, fmt, value in ((0, "4s", b"NOPE"), (4, "I", 2), (8, "I", 3), (12, "I", 5),
                                (16, "I", 4), (20, "I", 3), (20, "I", 6), (24, "Q", 100),
                                (24, "Q", 127), (32, "Q", 0), (32, "Q", 2**62), (40, "I", 1)):
            with self.subTest(off=off, value=value):
                p = Pack([("data/test", b"x")])
                struct.pack_into("<" + fmt, p.data, off, value)
                with self.assertRaises(ValueError):
                    p.read()
        for count in (0, 9, 8193):
            p = Pack([("ok", b"")])
            struct.pack_into("<I", p.data, p.directory, count)
            with self.assertRaises(ValueError):
                p.read()
        for delta in (-1, 1, 2*inv.MIB, (4 << 30) + 1):
            p = Pack([("data/test", b"x")])
            with self.assertRaises(ValueError):
                inv.inventory(io.BytesIO(p.data), len(p.data) + delta)
        p = Pack([("ok", b"")])
        p.data.extend(b"trailing")
        with self.assertRaises(ValueError):
            p.read()

    def test_paths_and_member_extents(self):
        for name in ("", "../a", "a/../b", "foo/./b", "a//b", "/abc", "path/", "user://slot",
                     "path\\escape", "a\0b", "a\nb", "abc\u200db", "x" * 1025):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    Pack([(name, b"x")]).read()
        with self.assertRaises(ValueError):
            Pack([("same", b"x"), ("same", b"y")]).read()
        for val in (3, 0, 2048):
            p = Pack([("good", b"x")])
            struct.pack_into("<I", p.data, p.directory + 4, val)
            with self.assertRaises(ValueError):
                p.read()
        for raw_path in (b"\x80abc", b"\0\0\0\0"):
            p = Pack([("good", b"x")])
            p.data[p.directory+8:p.directory+12] = raw_path
            with self.assertRaises(ValueError):
                p.read()
        for rel, fmt, val in ((0, "Q", 0), (0, "Q", 1), (0, "Q", 2**63),
                              (8, "Q", 2**63), (32, "I", 1), (32, "I", 2), (32, "I", 4)):
            p = Pack([("first", b"one"), ("next", b"two")])
            struct.pack_into("<" + fmt, p.data, p.meta(1) + rel, val)
            with self.assertRaises(ValueError):
                p.read()

    def test_manifest_current_and_only_one_report(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            web = root / "web-build/web"
            web.mkdir(parents=True)
            pck = web / "index.pck"
            pck.write_bytes(Pack([("project.binary", b"x")]).data)
            (web / "decoy-profile").write_text("never read or retained")
            p = web / "release-manifest.json"
            manifest = {"source_commit": "a" * 40, "workflow_run": "11", "workflow_attempt": "2",
                        "godot": inv.GODOT, "packed_smoke": "passed", "files": {"index.pck": {
                            "sha256": hashlib.sha256(pck.read_bytes()).hexdigest(), "bytes": pck.stat().st_size}}}
            p.write_text(json.dumps(manifest))
            args = (root, "a" * 40, "11", "2")
            for key, bad in (("workflow_attempt", "1"), ("source_commit", "b"*40), ("godot", "4.5"),
                             ("workflow_run", "12"), ("packed_smoke", "failed")):
                p.write_text(json.dumps(dict(manifest, **{key: bad})))
                with self.assertRaises(ValueError):
                    inv.write_report(*args)
            for key, val in (("bytes", True), ("bytes", pck.stat().st_size - 1), ("sha256", "xyz")):
                bad = json.loads(json.dumps(manifest))
                bad["files"]["index.pck"][key] = val
                p.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    inv.write_report(*args)
            p.write_text(json.dumps(manifest))
            self.assertFalse((root / "browser-evidence").exists())
            pck.rename(web / "real"); pck.symlink_to(web / "real")
            with self.assertRaises(ValueError):
                inv.write_report(*args)
            pck.unlink(); (web / "real").rename(pck)
            (root / "browser-evidence").symlink_to(web, target_is_directory=True)
            with self.assertRaises(ValueError):
                inv.write_report(*args)
            (root / "browser-evidence").unlink()
            inv.write_report(*args)
            target = root / "browser-evidence/normal-pack-directory/members.json"
            self.assertEqual([v for v in (root / "browser-evidence").rglob("*") if v.is_file()], [target])
            report = json.loads(target.read_bytes())
            self.assertEqual(report["manifest_pck_sha256"], manifest["files"]["index.pck"]["sha256"])
            self.assertEqual([r[0] for r in report["members"]], ["project.binary"])
            with self.assertRaises(FileExistsError):
                inv.write_report(*args)

    def test_oversize_output_rejected_before_any_write(self):
        # The pack and file table are inside their input limits, while the human-readable JSON isn't.
        pack = Pack([("a%05d"%i + "x"*670, b"") for i in range(1600)])
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            web = root / "web-build/web"
            web.mkdir(parents=True)
            (web / "index.pck").write_bytes(pack.data)
            (web / "release-manifest.json").write_text(json.dumps({
                "source_commit":"b"*40,"workflow_run":"1","workflow_attempt":"1","godot":inv.GODOT,
                "packed_smoke":"passed","files":{"index.pck":{"bytes":len(pack.data),"sha256":"1"*64}}}))
            with self.assertRaisesRegex(ValueError, "bounded evidence size"):
                inv.write_report(root, "b"*40, "1", "1")
            self.assertFalse((root / "browser-evidence").exists())
