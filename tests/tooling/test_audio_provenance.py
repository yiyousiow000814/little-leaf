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
