from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.ci import retain_public_launcher as tool


class PublicLauncherTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.web = self.root / "web-build/web"
        self.ev = self.root / "web-build/evidence"
        self.dst = self.root / "browser-evidence/normal-public-launcher"
        self.web.mkdir(parents=True)
        self.ev.mkdir()
        self.source = self.web / "index.js"
        self.data = b"/* synthetic public launcher for this unit test */"
        self.digest = sha256(self.data).hexdigest()
        self.source.write_bytes(self.data)
        self.identity = ("a" * 40, "100", "2")
        commit, run_id, attempt = self.identity
        self.manifest = {"source_commit": commit, "workflow_run": run_id, "workflow_attempt": attempt,
                         "owned_boot_pack": {"id": tool.PATCH_ID, "file": "index.js", "output_sha256": self.digest},
                         "files": {"index.js": {"sha256": self.digest, "bytes": len(self.data)}}}
        self.proof = {"status": "passed", "export_js_sha256": self.digest}
        self.patch = patch.object(tool, "OUTPUT", self.digest)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.flush()

    def flush(self):
        (self.web / "release-manifest.json").write_text(json.dumps(self.manifest))
        (self.ev / "pack-handoff-protocol.json").write_text(json.dumps(self.proof))

    def check_hold(self, identity=None):
        with self.assertRaises((ValueError, KeyError)):
            tool.retain(self.root, *(identity or self.identity))
        self.assertFalse((self.dst / "index.js").exists())

    def test_only_one_exclusive_public_file(self):
        for name in ("index.pck", "index.wasm", "index.html", "fixture-profile"):
            (self.web / name).write_text("not an input")
        tool.retain(self.root, *self.identity)
        self.assertEqual([p.name for p in self.dst.iterdir()], ["index.js"])
        self.assertEqual((self.dst / "index.js").read_bytes(), self.data)
        with self.assertRaises(ValueError):
            tool.retain(self.root, *self.identity)

    def test_reject_other_source_run_or_attempt(self):
        c, r, a = self.identity
        for identity in (("b" * 40, r, a), (c, "101", a), (c, r, "1"), ("HEAD", r, a), (c, "0", a)):
            with self.subTest(identity=identity):
                self.check_hold(identity)

    def test_reject_manifest_identity(self):
        for key, value in (("id", "other"), ("file", "index.wasm"), ("output_sha256", "b" * 64)):
            p = self.manifest["owned_boot_pack"]
            old = p[key]
            p[key] = value
            self.flush()
            self.check_hold()
            p[key] = old
        row = self.manifest["files"]["index.js"]
        for key, value in (("sha256", "b" * 64), ("bytes", len(self.data) + 1)):
            old = row[key]
            row[key] = value
            self.flush()
            self.check_hold()
            row[key] = old

    def test_reject_different_or_unbounded_payload(self):
        for data in (b"", b"x" * len(self.data), b"x" * ((512 << 10) + 1)):
            self.source.write_bytes(data)
            self.check_hold()

    def test_reject_other_or_failed_handoff(self):
        for k, v in (("export_js_sha256", "b" * 64), ("status", "failed")):
            old = self.proof[k]
            self.proof[k] = v
            self.flush()
            self.check_hold()
            self.proof[k] = old

    def test_never_follow_input_or_output_links(self):
        self.source.rename(self.web / "other")
        self.source.symlink_to("other")
        self.check_hold()
        self.source.unlink()
        (self.web / "other").rename(self.source)
        (self.root / "browser-evidence").symlink_to(self.web, target_is_directory=True)
        self.check_hold()
        self.assertFalse((self.web / "normal-public-launcher").exists())
