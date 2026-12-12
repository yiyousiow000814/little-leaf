"""Bind catalog and SFX source bytes to the existing provenance records."""

import hashlib
import json
from pathlib import Path
import unittest
import wave


ROOT = Path(__file__).resolve().parents[2]
AUDIO = ROOT / "game/assets/audio"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class AudioProvenanceTests(unittest.TestCase):
    def check_bytes(self, path, record):
        self.assertTrue(path.resolve().is_relative_to(ROOT), path)
        data = path.read_bytes()
        self.assertEqual(len(data), record.get("size_bytes", record.get("bytes")), path)
        self.assertEqual(hashlib.sha256(data).hexdigest(), record["sha256"], path)

    def test_registered_auditions_and_supplied_loops(self):
        # The preservation ledger records the original package separately
        # from the later decisions in the listening reference register.
        art = ROOT / "docs/art-audio"
        register = read(art / "reference-studies/music-reference-register.json")
        ledger = read(art / "scores/corner-cafe-loops/SOURCE_PRESERVATION_MANIFEST.json")
        packages = {p["name"]: p["archive_sha256"] for p in ledger["original_package_sources"]}
        rows = register["references"]
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        references = {row["id"]: row for row in rows if "member" in row}
        # These two are the short controls. Never substitute full V2 for A
        # or exchange the control and reduced-harmony excerpts.
        self.assertEqual(references["harmony-study-A"]["member"], "A_V2_control.mp3")
        self.assertEqual(references["harmony-study-B"]["member"], "B_reduced_harmony.mp3")
        self.assertIn("corner-cafe-reference-rearrangement-112", references)
        for identity in ("corner-cafe-main-street-112", "corner-cafe-shop-rhythm-fix-112"):
            self.assertIn("loop_derivative", references[identity])
        for identity, ref in references.items():
            self.assertEqual(packages[ref["container"]], ref["container_sha256"], identity)
            clips = [ref]
            if "loop_derivative" in ref:
                clips.append(ref["loop_derivative"])
            for clip in clips:
                with self.subTest(identity=identity, member=clip["member"]):
                    matches = [item for item in ledger["files"]
                               if item.get("source", {}).get("package") == ref["container"]
                               and item["source"].get("member") == clip["member"]]
                    self.assertEqual(len(matches), 1)
                    item = matches[0]
                    self.assertIs(item["exact_original_bytes"], True)
                    self.assertEqual(item["original_sha256"], clip["sha256"])
                    self.assertEqual(item["sha256"], clip["sha256"])
                    self.check_bytes(ROOT / item["path"], item)

    def test_music_sources_and_runtime_copies(self):
        catalog = read(ROOT / "game/data/music_catalog.json")
        recordings = {row["audio_path"].replace("res://", "game/", 1)
                      for song in catalog["songs"] for row in song["recordings"]}
        verified = set()
        originals = read(AUDIO / "MUSIC_PROVENANCE_ADDENDUM.json")["tracks"]
        self.assertEqual(len(originals), 3)
        for track in originals:
            path = "game/" + track["project_relative_path"]
            self.check_bytes(ROOT / path, track)
            verified.add(path)
        for track in read(AUDIO / "SUPPLIED_MUSIC_PRESERVATION.json")["tracks"]:
            self.check_bytes(ROOT / track["path"], track)
            verified.add(track["path"])
        for track in read(AUDIO / "DOWNLOADS_RUNTIME_SOURCES.json")["source_files"]:
            # Retired editions retain their source recording, even when the
            # corresponding runtime copy no longer belongs to the catalog.
            self.check_bytes(ROOT / track["source"], track)
            if track["path"] in recordings:
                self.check_bytes(ROOT / track["path"], track)
                verified.add(track["path"])
        self.assertTrue(recordings)
        self.assertEqual(recordings - verified, set())

    def test_transaction_and_cleanup_sources(self):
        effects = AUDIO / "sfx"
        for manifest, key, expected in (
            ("SFX_DERIVATION.json", "id", {"cash", "placement"}),
            ("COIN_FEEDBACK_PROVENANCE.json", "event", {"coin_drop", "coin_pickup"}),
        ):
            rows = read(effects / manifest)["assets"]
            self.assertCountEqual([row[key] for row in rows], expected)
            for row in rows:
                path = effects / row["runtime_file"]
                self.check_bytes(path, row)
                if row[key] == "cash":
                    self.assertEqual(row["source_sha256"], row["sha256"])
                if row[key] == "placement":
                    with wave.open(str(path), "rb") as wav:
                        self.assertEqual(wav.getnframes(), row["frames"])
                        self.assertEqual(wav.getframerate(), row["rate"])
                        self.assertEqual(wav.getnchannels(), row["channels"])
                        self.assertEqual(f"PCM_{wav.getsampwidth() * 8}", row["subtype"])
