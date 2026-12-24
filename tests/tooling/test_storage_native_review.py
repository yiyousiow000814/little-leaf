"""Fast synthetic guards for the bounded diagnostic, not native qualification."""
import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import struct
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from tests.tooling import current_main_review_receipt as current_main_receipt

from tests.tooling.storage_atlas_history import ATLAS_ROLLBACKS, CURRENT_ATLAS_MANIFEST_SHA, LAST_THREE_ATLAS_SHA

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("storage_native_review", ROOT / "tools/diagnostics/storage_native_review.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)

# #534 head 75c13437, run 48911067017 job 150426424205, 707 headless
# Storage UI checks. No new pixel claims against the frozen PR349 capture.
# Superseded Shop SHA256 c925593714ab454d602c571680d3db8caa2dcb38fd665eadee1a5a97b36d528a.
# ee10954 decor thumbnails passed Storage UI and picking on Windows headless.
# See current_main_review_receipt for both exact-source reports.
# Superseded Shop SHA256 be3b435d76413f64d376c23ff86055154d799ee2acb7569a3f2ddcdee3251d27.
# Virtual window evidence is reviewed alongside Main in current_main_review_receipt.
# #700 current shop, HUD and Storage UI tested in the shared Main run.
CURRENT_SHOP_SHA = "c39b4269d7daa0664d16272eba04d493b938c767906f700bfc9bd76802e2d380"
STORAGE_TEST = "tests/presentation/test_storage_ui.gd"
# EXT08, head fe93f3ff. Headless 390x844 and 844x390 extension regression.
# Preserve PR349's exact historical test bytes separately from current QA.
TOOLBAR_TEST = "tests/presentation/test_toolbar_help.gd"
CURRENT_TOOLBAR_TEST_SHA = "6f6acf0967dfe6391ea0cb5ca15bcbf0ab37571ccd39f623ca7c03f727650928"
CURRENT_STORAGE_TEST_SHA = "9da7131315837ab351e0ae26b548131e452b20e5228f6c22c69a7e42bc069072"
# PR410 current headless Storage/Parking, Intro and live layout checks passed
# in run 47326422583 (jobs 145018834318, 145018834447 and 145018834451).
HUD_TEST = "tests/presentation/test_hud_layout.gd"
# #755 adds dismissal before toolbar input. Run 51514349950, HUD 716.
CURRENT_HUD_TEST_SHA = "fd440d2fc93bc14436e74ce4d58785c77a355961e47f81e34450136b6c159f92"
# PR705 mobile sign at 0e2e18d2. HUD layout, intro, mobile toolbar and
# recovery UI checked, plus 390x844 and 844x390 Web sign landings.
CURRENT_HUD_SHA = "f6a8356497a326064d03be2b6e30b9daada5183e9f93cfe5ba5a28201bdc0f48"
# Current overlap probe measures the tail from actual WAV playback. The original
# Storage capture's source identity remains pinned in REVIEWED_POSTIMAGES.
CURRENT_FEEDBACK_SFX_SHA = "9d425fa408c8caeba0bd987ec46bd6266d1e805e1bbac5ae2f7f7467fe119ac7"
# PR415 current-source headless Mail/Storage/Intro checks: 47760581622.
# Combined desktop contact/audio revision passed current headless Mail,
# Storage, Parking UI and Intro checks; historical capture remains immutable.
# Native default-loop selection changes only the current Main postimage.
# PR422 exact Main passed headless Storage UI and Intro (685/1672 checks),
# run 47944543267; the historical capture is unchanged.
# Fixed-workface arrival reuse: exact headless Storage UI and Intro passed
# 685/1672 checks on cc9fff8c + this Main postimage; prior captures unchanged.
# Local engine receipt SHA-256: 715b131240a35ea62a035ba568f4f2f6c0e202407f0c34f1341cb19c9d6587ef.
# Route-cache contract comment only (no executable Main change).
# Exact headless Storage UI/Intro: 685/1672 checks; prior captures unchanged.
# Local engine receipt SHA-256: 883c14c46cd84a66cf046b0eac17a2efc077dd67f7eefe93d1d678b74a0fde9d.


class StorageNativeReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="storage-diagnostic-contract-")
        self.folder = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def atlas(self):
        value = {"source_commit": "a" * 40, "checks": 3, "failures": [],
                 "baseline_sha256": list(review.EXPECTED_RGBA), "candidate_sha256": list(review.EXPECTED_RGBA),
                 "engine": "4.6.3-stable (official)", "display_server": "X11", "renderer": "gl_compatibility",
                 "player_data_used": False, "game_instance_created": False,
                 "runtime_requests": [{"name": name, "state": "ready", "prebaked": True,
                                       "rgba_sha256": review.EXPECTED_RGBA[i]} for i, name in enumerate(review.NAMES)]}
        self.write("atlas-parity.json", value)
        for filename in ("saved-png-check.json", "source-png-check.json"):
            self.write(filename, {"source_commit": "a" * 40, "failures": [], "rows": [
                {"name": name, "passed": True, "source_rgba": review.EXPECTED_RGBA[i],
                 "regenerated_rgba": review.EXPECTED_RGBA[i], "imported_rgba": review.EXPECTED_RGBA[i]}
                for i, name in enumerate(review.NAMES)]})
        return value

    def write(self, name, value):
        (self.folder / name).write_text(json.dumps(value))

    def test_fixed_native_five_paths_pass(self):
        self.atlas()
        self.assertEqual(review.check_atlas(self.folder, "a" * 40)["checks"], 3)

    def test_matching_generated_and_imported_is_not_its_own_reference(self):
        value = self.atlas()
        value["baseline_sha256"][0] = value["candidate_sha256"][0] = "0" * 64
        self.write("atlas-parity.json", value)
        with self.assertRaisesRegex(RuntimeError, "fixed references"):
            review.check_atlas(self.folder, "a" * 40)

    def test_headless_and_unofficial_renderer_refused(self):
        for key, value in (("display_server", "headless"), ("renderer", "vulkan"), ("engine", "4.6.2")):
            with self.subTest(key=key):
                record = self.atlas(); record[key] = value; self.write("atlas-parity.json", record)
                with self.assertRaisesRegex(RuntimeError, "native GL"):
                    review.check_atlas(self.folder, "a" * 40)

    def test_stale_source_and_missing_receipt_refused(self):
        self.atlas()
        with self.assertRaises(RuntimeError):
            review.check_atlas(self.folder, "b" * 40)
        self.write("saved-png-check.json", {"source_commit": "a" * 40, "failures": [], "rows": []})
        with self.assertRaisesRegex(RuntimeError, "PNG decoding"):
            review.check_atlas(self.folder, "a" * 40)

    def test_runtime_fallback_and_wrong_saved_pixels_refused(self):
        value = self.atlas(); value["runtime_requests"][1]["prebaked"] = False
        self.write("atlas-parity.json", value)
        with self.assertRaisesRegex(RuntimeError, "READY"):
            review.check_atlas(self.folder, "a" * 40)
        self.atlas()
        value = json.loads((self.folder / "source-png-check.json").read_text())
        value["rows"][2]["source_rgba"] = "0" * 64; self.write("source-png-check.json", value)
        with self.assertRaisesRegex(RuntimeError, "PNG reference"):
            review.check_atlas(self.folder, "a" * 40)

    def test_closure_rejects_count_hash_and_reference_changes(self):
        current = {str(i): str(i) for i in range(83)}
        for i, name in enumerate(sorted(review.STALE)):
            current.pop(str(i)); current[name] = str(i)
        previous = current.copy()
        manifest = {"source_sha256": previous, "atlases": {
            n: {"rgba_sha256": review.EXPECTED_RGBA[i]} for i, n in enumerate(review.NAMES)}}
        expected = review.digest(json.dumps(current, sort_keys=True, separators=(",", ":")).encode())
        with patch.object(review, "CLOSURE_SHA", expected):
            review.check_closure(current, manifest)
            with self.assertRaisesRegex(RuntimeError, "83-input"):
                review.check_closure({}, manifest)
            wrong = copy.deepcopy(current); wrong["82"] = "changed"
            with self.assertRaisesRegex(RuntimeError, "differs"):
                review.check_closure(wrong, manifest)
            wrong = copy.deepcopy(manifest); wrong["source_sha256"]["82"] = "stale"
            with self.assertRaisesRegex(RuntimeError, "Qualified source"):
                review.check_closure(current, wrong)
            wrong = copy.deepcopy(manifest); wrong["atlases"]["heads"]["rgba_sha256"] = "0" * 64
            with self.assertRaisesRegex(RuntimeError, "Fixed"):
                review.check_closure(current, wrong)

    def frames(self):
        # Deliberately structural PNG headers, not real screenshot/pixel evidence.
        for state in ("parking-unowned", "parking-owned"):
            for size in ((566, 360),):
                (self.folder / f"{state}-{size[0]}x{size[1]}.png").write_bytes(
                    b"\x89PNG\r\n\x1a\n" + b"\0" * 8 + struct.pack(">II", *size) + b"\0" * 1100)
        return ('Godot Engine v4.6.3.stable.official.7d41c59c4\nOpenGL API - Compatibility\n'
                'PARKING_DECOR_UI_RESULT {"checks":160,"failures":[],"player_save_used":false}\n')

    def test_two_parking_frame_contract_never_accepts_pixels(self):
        result = review.check_frames(self.folder, self.frames())
        self.assertEqual(len(result["frames"]), 2)
        self.assertFalse(result["pixels_inspected"])

    def test_missing_wrong_size_failed_or_headless_ui_refused(self):
        log = self.frames()
        for bad in (log.replace('"checks":160', '"checks":99'), log.replace('"failures":[]', '"failures":["bad"]'),
                    log.replace("OpenGL API", "headless"), log + log):
            with self.assertRaises(RuntimeError):
                review.check_frames(self.folder, bad)
        (self.folder / "parking-owned-566x360.png").write_bytes(b"not a PNG")
        with self.assertRaisesRegex(RuntimeError, "Invalid"):
            review.check_frames(self.folder, log)
        (self.folder / "parking-owned-566x360.png").unlink()
        with self.assertRaisesRegex(RuntimeError, "Incomplete"):
            review.check_frames(self.folder, log)

    def test_historical_helpers_and_fixture_are_pinned(self):
        # The capture tool rejects later helpers. The live helpers validate the
        # two remaining atlases, independently of the frozen three-atlas review.
        current = {'parity.gd': '8be806abf8160698bdf7ae5d5e590fb7255e17d0912ab31ee770548b98c9e9aa',
                   'check_saved.gd': '9e7043516b6867377a31326844d3bc79d48cbc6ba4d64e682f1afbef75724b77',
                   'check_source_png.gd': 'dd1eb898ff5635175b0eabac9fa58e52bc22982494b01381e4c1c4a6a4037047'}
        self.assertEqual(set(current), set(review.HELPERS))
        for name, sha in current.items():
            self.assertEqual(review.file_sha(ROOT / "tests/diagnostics/canonical_atlas" / name), sha)
        self.assertEqual(len(review.EXPECTED_RGBA), 3)
        self.assertEqual(len(review.STALE), 4)
        self.assertEqual(review.REVIEWED_SOURCE, "9127a53d31258c28eaa37e06cc1752e8bd48b9f4")

    def test_only_reviewed_ui_postimages_may_change(self):
        names = ("main.gd", "shop.gd", "fixture.gd")
        for name in names:
            (self.folder / name).write_text(name)
        expected = {name: review.file_sha(self.folder / name) for name in names}
        with patch.object(review, "REVIEWED_POSTIMAGES", expected):
            review.check_reviewed_postimages(names, self.folder)
            with self.assertRaisesRegex(RuntimeError, "Unreviewed"):
                review.check_reviewed_postimages((*names, "model.gd"), self.folder)
            with self.assertRaisesRegex(RuntimeError, "Unreviewed"):
                review.check_reviewed_postimages(names[:-1], self.folder)
            (self.folder / names[0]).write_text("changed")
            with self.assertRaisesRegex(RuntimeError, "postimage"):
                review.check_reviewed_postimages(names, self.folder)

    def test_atlas_reuse_stays_bound_to_original_receipt(self):
        self.assertEqual(review.PRIOR_ATLAS["source"], "207409f5f19187e13f005de0f8a832b69f430cb9")
        self.assertEqual(review.PRIOR_ATLAS["receipt_sha256"], "ea7452ab917c85ae36f261e0372471291d1941254717e3b9736716dff7a18133")
        self.assertEqual(set(review.REVIEWED_POSTIMAGES), {"game/scripts/main.gd", "game/scripts/ui/cafe_shop_ui.gd",
            "game/scripts/ui/cafe_hud.gd", "game/data/prebaked_atlas_manifest.json", review.FIXTURE,
            "tests/presentation/test_storage_ui.gd", "tests/presentation/test_intro_lifecycle_headless.gd",
            "tests/presentation/test_toolbar_help.gd",
            "tests/presentation/test_hud_layout.gd", "tests/audio/test_feedback_sfx.gd"})
        self.assertEqual(review.REVIEWED_PARENT, "654cb9a873f6813b7838daa155d559bfcaf66122")
        self.check_current_postimages()
        source = (ROOT / "tools/diagnostics/storage_native_review.py").read_text()
        self.assertNotIn('run("atlas-native"', source)
        self.assertNotIn('run(name, engine +', source)

    def check_current_postimages(self):
        # The retired 875d6df capture and its pins remain unchanged. This one
        # later, uncaptured subpixel alignment fix requires ordinary CI qualification,
        # not a new native visual receipt. PR329 adds only reviewed mail refresh hooks
        # to Main; these are uncaptured by the old Storage fixture and will be
        # independently bound by the mail capture. PR351 separately regenerated all
        # three atlases with exact original pixels and adopted two source hashes.
        # PR352 independently repeats original-three qualification for standby retention.
        # PR371 independently requalifies the original atlases and changes only
        # scoped producer metadata. Independently qualified PR373 advances one
        # atlas producer and the current Main postimage. Independently qualified
        # PR378 advances three sink producers and PR380 independently qualifies
        # two floor-stance closure changes. None of these is evidence from the
        # old Storage capture. Other pins stay.
        # Current staff sync and forwarding-only Intro fixture are separate
        # from the frozen capture. Godot 4.6.3 Storage/Parking and live Cancel
        # behavior: c629a16bf8fdb309fcb474beced2645845d2e68badebc9ff86a6705f8cf01a98.
        # Six-path review manifest 8da990e757d6da53f8098b0ccd41db6ae9dfce3f055b4c4d81a666eef1b70c0c.
        # The same exact Main and Intro postimages passed current Intro/Pause
        # and first-payment checks; none asserts new historical pixels.
        for name, captured_sha in review.REVIEWED_POSTIMAGES.items():
            expected = captured_sha
            if name == "game/scripts/ui/cafe_shop_ui.gd":
                self.assertEqual(captured_sha, "5d3590d6e715eb5f09c2d82a11eaa99e4ca6d1da31e0638acbdeb9eecb3da22f")
                expected = CURRENT_SHOP_SHA
            if name == HUD_TEST:
                self.assertEqual(captured_sha, "f2462fd139623a85c430b23797397845337cd140c8c03f1d0802932f3efac572")
                expected = CURRENT_HUD_TEST_SHA
            if name == TOOLBAR_TEST:
                self.assertEqual(captured_sha, "0878e9ee1f7391720b60a772daa03fee2e61e7dda04e09ce46e02a02435d8962")
                expected = CURRENT_TOOLBAR_TEST_SHA
            if name == STORAGE_TEST:
                self.assertEqual(captured_sha, "d934d9a86331ce368f69655d8297c789aa9d6ab17b8094e30dbf468af5b08355")
                expected = CURRENT_STORAGE_TEST_SHA
            if name == "game/scripts/ui/cafe_hud.gd":
                expected = CURRENT_HUD_SHA
            if name == "game/scripts/main.gd":
                self.assertEqual(captured_sha, "4c1fb1afcb0d1c72797bd42b07937bb5828f4c389f0e1607a57c1aa9a50192be")
                expected = current_main_receipt.CURRENT_MAIN_SHA256
            if name == "tests/presentation/test_intro_lifecycle_headless.gd":
                self.assertEqual(captured_sha, "1dd53cc071c75f442077c9db626f5298d186f8db3a10d73d5bac4d51ca867693")
                expected = "b9e3f3d51804a0f315f629dd58f1b8dd922d5b6843075cd77612515956afea69"
            if name == "game/data/prebaked_atlas_manifest.json":
                self.assertEqual(captured_sha, "81724088c204877ce1f31d2620f8cd9db27aabffca12f2bc3d74d813c526b283")
                expected = CURRENT_ATLAS_MANIFEST_SHA
            if name == "tests/audio/test_feedback_sfx.gd":
                # Desktop overlap verification is newer than the immutable Storage capture.
                self.assertEqual(captured_sha, "67e2f6cc113b2b41dc6521c7035fb1001e2d4e665604bee131ca5d9b8cfd3305")
                expected = CURRENT_FEEDBACK_SFX_SHA
            self.assertEqual(review.file_sha(ROOT / name), expected, name)

    def test_post_capture_exceptions_accept_only_exact_qualified_postimages(self):
        expected = dict(review.REVIEWED_POSTIMAGES)
        expected["game/scripts/ui/cafe_shop_ui.gd"] = CURRENT_SHOP_SHA
        expected[STORAGE_TEST] = CURRENT_STORAGE_TEST_SHA
        expected[HUD_TEST] = CURRENT_HUD_TEST_SHA
        expected[TOOLBAR_TEST] = CURRENT_TOOLBAR_TEST_SHA
        expected["game/scripts/ui/cafe_hud.gd"] = CURRENT_HUD_SHA
        expected["game/scripts/main.gd"] = current_main_receipt.CURRENT_MAIN_SHA256
        intro = "tests/presentation/test_intro_lifecycle_headless.gd"
        expected[intro] = "b9e3f3d51804a0f315f629dd58f1b8dd922d5b6843075cd77612515956afea69"
        sfx = "tests/audio/test_feedback_sfx.gd"
        expected[sfx] = CURRENT_FEEDBACK_SFX_SHA
        expected["game/data/prebaked_atlas_manifest.json"] = CURRENT_ATLAS_MANIFEST_SHA
        def current(path):
            return expected[path.relative_to(ROOT).as_posix()]
        with patch.object(review, "file_sha", side_effect=current):
            self.check_current_postimages()
            for name in (HUD_TEST, TOOLBAR_TEST, STORAGE_TEST, "game/scripts/ui/cafe_shop_ui.gd", "game/scripts/ui/cafe_hud.gd", "game/scripts/main.gd", intro,
                         "game/data/prebaked_atlas_manifest.json", sfx):
                exact = expected[name]
                expected[name] = "0" * 64
                with self.assertRaisesRegex(AssertionError, re.escape(name)):
                    self.check_current_postimages()
                expected[name] = exact
            # Valid prior digests are stale for the current scope, too.
            for stale_main in ("4d318dd9f63a7e3fd5fb04fcc80f58886662f7d69d46a70f14e3a37a75e9b607",
                               "ac49ba2ababf93738e3a8d50852804e404c7c49bfbab6eb8d56b8543bd77467c"):
                expected["game/scripts/main.gd"] = stale_main
                with self.assertRaisesRegex(AssertionError, r"game/scripts/main\.gd"):
                    self.check_current_postimages()
            expected["game/scripts/main.gd"] = current_main_receipt.CURRENT_MAIN_SHA256
            expected[intro] = "1dd53cc071c75f442077c9db626f5298d186f8db3a10d73d5bac4d51ca867693"
            with self.assertRaisesRegex(AssertionError, re.escape(intro)):
                self.check_current_postimages()

            expected[intro] = "b9e3f3d51804a0f315f629dd58f1b8dd922d5b6843075cd77612515956afea69"
            expected[sfx] = review.REVIEWED_POSTIMAGES[sfx]
            with self.assertRaisesRegex(AssertionError, re.escape(sfx)):
                self.check_current_postimages()

    def test_frozen_capture_refuses_current_main_intro_and_sfx_independently(self):
        captured = dict(review.REVIEWED_POSTIMAGES)
        current = {
            "game/scripts/main.gd": current_main_receipt.CURRENT_MAIN_SHA256,
            "tests/audio/test_feedback_sfx.gd": CURRENT_FEEDBACK_SFX_SHA,
            "tests/presentation/test_intro_lifecycle_headless.gd":
                "b9e3f3d51804a0f315f629dd58f1b8dd922d5b6843075cd77612515956afea69",
        }

        def captured_digest(path):
            return captured[path.relative_to(ROOT).as_posix()]

        with patch.object(review, "file_sha", side_effect=captured_digest):
            review.check_reviewed_postimages(captured, ROOT)

        for path, digest in current.items():
            with self.subTest(path=path):
                def current_digest(filename):
                    return digest if filename == ROOT / path else captured_digest(filename)
                with patch.object(review, "file_sha", side_effect=current_digest):
                    with self.assertRaisesRegex(RuntimeError, "postimage"):
                        review.check_reviewed_postimages(captured, ROOT)

    def test_qualified_manifest_keeps_complete_old_provenance_and_new_receipt(self):
        manifest = json.loads((ROOT / "game/data/prebaked_atlas_manifest.json").read_text())
        old, separator, current = manifest["provenance"].partition("; PR351 wall-slice retention qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(old.encode()), "692ba2e9ec9079827a41275b7a57b055a356dfe4636b7a9000e3153b1f7f6091")
        self.assertIn("source cdcebf38d3a2b0f2f548fc6bd799bd53b08bbaa5 / tree ddf72dd27b78431a7e773ee65a1e56446ab528f0", current)
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/39027499315", current)
        self.assertIn("92a7df57c6cbc61473e85518d2dfa8d19f734ac5190a0031852ede9e3d1e373b", current)
        self.assertIn("b23351e0973159c2033c8d8fbe169c6f31f596cef99a9d00b773bc61a9f1078b", current)
        self.assertEqual(set(manifest["atlases"]), {"furniture", "moving"})
        previous = self.before_live_cast(manifest)
        self.assertEqual(tuple(previous["atlases"][name]["rgba_sha256"] for name in review.NAMES), review.EXPECTED_RGBA)

    def before_live_cast(self, manifest):
        # Reconstruct the last three-atlas snapshot from the unchanged live
        # provenance prefix. Reject mutations on either side of the transition.
        def digest(data):
            return review.digest((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode())
        self.assertEqual(digest(manifest), CURRENT_ATLAS_MANIFEST_SHA)
        prior, marker, _ = manifest["provenance"].partition(" | Native 3D cast.")
        self.assertTrue(marker)
        archived = json.loads(Path(__file__).with_name("storage_atlas_683.json").read_text())
        previous = {**manifest, **archived, "provenance": prior}
        self.assertEqual(digest(previous), LAST_THREE_ATLAS_SHA)
        return previous

    def reverse_recent_atlas_qualifications(self, manifest):
        manifest = self.before_live_cast(manifest)
        for row in ATLAS_ROLLBACKS:
            prior, separator, suffix = manifest["provenance"].partition(row.marker)
            self.assertTrue(separator, row.marker)
            if isinstance(row.accepted_suffix, str):
                self.assertEqual(suffix, row.accepted_suffix, row.marker)
            else:
                # Two historical receipts required anchored fragments, not exact suffix text.
                for fragment in row.accepted_suffix:
                    self.assertIn(fragment, suffix, row.marker)
            sources = dict(manifest["source_sha256"])
            if row.source_count is not None:
                self.assertEqual(len(sources), row.source_count, row.marker)
            for name, qualified in row.additions:
                self.assertIn(name, sources)
                self.assertEqual(sources.pop(name), qualified, name)
            for name, qualified, previous in row.sources:
                self.assertEqual(sources[name], qualified, name)
                sources[name] = previous
            manifest = {**manifest, "provenance": prior, "source_sha256": sources}
            self.assertEqual(review.digest((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()),
                             row.prior_manifest_sha256, row.marker)
        return manifest

    def test_recent_atlas_qualification_rows_have_distinct_identities_and_fixed_order(self):
        markers = tuple(row.marker for row in ATLAS_ROLLBACKS)
        self.assertEqual(len(markers), len(set(markers)))
        parent_hashes = tuple(row.prior_manifest_sha256 for row in ATLAS_ROLLBACKS)
        self.assertEqual(len(parent_hashes), len(set(parent_hashes)))
        for row in ATLAS_ROLLBACKS:
            names = [name for name, _, _ in row.sources] + [name for name, _ in row.additions]
            self.assertEqual(len(names), len(set(names)))
        manifest = json.loads((ROOT / "game/data/prebaked_atlas_manifest.json").read_text())
        reordered = (ATLAS_ROLLBACKS[1], ATLAS_ROLLBACKS[0], *ATLAS_ROLLBACKS[2:])
        with patch.dict(globals(), ATLAS_ROLLBACKS=reordered):
            with self.assertRaises(AssertionError):
                self.reverse_recent_atlas_qualifications(manifest)

    def test_new_atlas_producer_requires_reviewed_name_and_hash(self):
        manifest = json.loads((ROOT / "game/data/prebaked_atlas_manifest.json").read_text())
        name = "scripts/gameplay/cafe_menu.gd"
        for replacement in (name, "scripts/gameplay/unreviewed.gd"):
            altered = dict(manifest["source_sha256"])
            altered[replacement] = "0" * 64 if replacement == name else altered.pop(name)
            with self.subTest(replacement=replacement), self.assertRaises(AssertionError):
                self.reverse_recent_atlas_qualifications({**manifest, "source_sha256": altered})

    def test_recent_atlas_qualification_refuses_unrecorded_and_duplicate_provenance(self):
        manifest = json.loads((ROOT / "game/data/prebaked_atlas_manifest.json").read_text())
        original = manifest["provenance"]
        bad = {"unrecorded": original + "; unrecorded Atlas receipt"}
        for row in ATLAS_ROLLBACKS:
            self.assertEqual(original.count(row.marker), 1)
            bad[row.marker] = original.replace(row.marker, row.marker * 2, 1)
        for label, provenance in bad.items():
            with self.subTest(label=label), self.assertRaises(AssertionError):
                self.reverse_recent_atlas_qualifications({**manifest, "provenance": provenance})

    def test_standby_manifest_preserves_entire_prior_provenance(self):
        manifest = self.reverse_recent_atlas_qualifications(
            json.loads((ROOT / "game/data/prebaked_atlas_manifest.json").read_text()))
        prior, separator, current = manifest["provenance"].partition("; PR352 standby retention qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "6272265281c71dd6c892e5b1b7d4047bd1d83669dd3ba7130cc8d92da7f5a243")
        self.assertIn("source 6b89414ced6240a277259e89dd215f5c9a09d0cd / tree 44f68461777f0637b8bc493c1f2ee0d0b54518b3", current)
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/39037439249", current)
        self.assertIn("37d9904f066b111c8b7ece5b53f2339459760f52f1a04378f11ede1362fd28e2", current)
        self.assertIn("6117588144ac91122aadd90d6651fff158b07dd1647f6ba3b9ef992fff1dabde", current)
        self.assertEqual(manifest["source_sha256"]["scripts/rendering/cafe_native_draw_node.gd"], "485c298089fb735ccad3e99af0980b19eb4d44b5e434b1f1dc2c1a7c6baa60a3")
        litter = self.check_wall_atlas_manifest(manifest)
        indexed_dining = self.check_litter_eligibility_manifest(litter)
        cold_floor = self.check_indexed_dining_manifest(indexed_dining)
        indexed_sink = self.check_cold_floor_manifest(cold_floor)
        previous = self.check_service_lookup_manifest(self.check_indexed_sink_manifest(indexed_sink))
        self.assertEqual(self.check_scaling_manifest(previous)["scripts/rendering/illustrated_cafe.gd"], "11ff59969cf60918b5e2b48c1df7f436b76d48ee9798530d82d8caa7d178023e")

    def check_wall_atlas_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition(" PR394 wall command atlas qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "5e0cef4483a60b6b7a3db8d1eda9aa9bece0cf0479c93491fbce57dee5a082e0")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44501632272", current)
        self.assertIn("a06ad8262c03ef41413680108568c0d805eeed80 / tree 12bcc8de40a3418bdd30aba7821ae34a6924265a", current)
        self.assertIn("2b91bc227842189787a055ce3fc17b32927bbd87b589eeb2907d65a49e957a67", current)
        self.assertIn("f49d24dba91f1c21bdb2586d1cff028f7d2f375b265e07f39c3bfc148a84e30a", current)
        closure = "3bffeb54cce0f5fc43cbd10b323257ff6f5403a264f5882adccf238f2ea5ca89"
        self.assertIn(closure, current)
        digest = lambda value: review.digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        sources = dict(manifest["source_sha256"])
        self.assertEqual(len(sources), 85)
        self.assertEqual(digest(sources), closure)
        self.assertEqual(digest(manifest["atlases"]), "6a5dd21da0a1a548f8489624abaf0d2cc738634c4605abd0de48219aa9db5714")
        transitions = {
            "scripts/rendering/cafe_character_pick_geometry.gd": (
                "4dee5fdaaf6145f02fc0154d5997b791441aa390d0bd548cec80b5fbfe286bf3",
                "f09338d941fbf246c48d4fa1bbefab761c143a55c5f872751f5e35dc72bb633e"),
            "scripts/rendering/cafe_shape_2d.gd": (
                "1a50c97cfe511b76ee9df4450670a63384064a1e3c32ea8db67d00be438967ed",
                "59e0ceb4747d31eb37636495550b581e942874f4318c9f1cea900166c0a185df"),
            "scripts/rendering/illustrated_cafe.gd": (
                "ab7f4942e446c1e0d4116635d8aa5329b2ae82ff5ec6bd0cc99db2c86ee1926b",
                "b7cc3deeb173088f50076f1eecab52683258923b7c3e145d4122f48a7ca3a28a"),
            "scripts/rendering/illustrated_openings.gd": (
                "068253f3f5ee43f419831697476f14221ffa61938e1c39b097095a85f84e3493",
                "8e6f40c7bb868de97a309a50bc6ef06cd0202f54877132945e317c5e34e6ff2f"),
        }
        for key, (qualified, old) in transitions.items():
            self.assertEqual(sources[key], qualified)
            sources[key] = old
        previous = {**manifest, "provenance": prior, "source_sha256": sources}
        self.assertEqual(digest(sources), "9da60ed3f96cb893c75137f236eeb21e2ec38f6e69d2479bba9e18e90a7fa799")
        self.assertEqual(review.digest((json.dumps(previous, indent=2, ensure_ascii=False) + "\n").encode()),
                         "a9a808ba773c0a204e5fb7f812bd2b4fb45428b0bdf14d009403a427c59703cb")
        return previous

    def check_litter_eligibility_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition(" PR387 litter eligibility qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "eb05895d92f43cf72088207a5f20e41a19fa8d76fe45091f2ebeee119fc4fb03")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44482218573", current)
        self.assertIn("079cee5bc8f02be6f5753940aec708a2f61c94c0 / tree a5ec61adc47fc606dcee0643e2f5c0028be7d1ef", current)
        self.assertIn("05bafb1c54e035fb48e25c59a6d8a1bf467929eed8df536a24755876544a4db9", current)
        closure = "9da60ed3f96cb893c75137f236eeb21e2ec38f6e69d2479bba9e18e90a7fa799"
        self.assertIn(closure, current)
        digest = lambda value: review.digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        sources = dict(manifest["source_sha256"])
        self.assertEqual(len(sources), 85)
        self.assertEqual(digest(sources), closure)
        self.assertEqual(digest(manifest["atlases"]), "6a5dd21da0a1a548f8489624abaf0d2cc738634c4605abd0de48219aa9db5714")
        key = "scripts/gameplay/cafe_floor_tasks.gd"
        self.assertEqual(sources[key], "194af821c04b964f7b61d6b861e7b3b00add0d5889d1ff2fc24b13b878919ebd")
        sources[key] = "ff807c9cb438039a2e92f53270f330b57b86fa8f195b6a222a86dfc45c7c1a51"
        previous = {**manifest, "provenance": prior, "source_sha256": sources}
        self.assertEqual(digest(sources), "b37c21d185648fc18c3ecff80f0022fa554d97edd8b3137ad9bd39101bf9dc8f")
        self.assertEqual(review.digest((json.dumps(previous, indent=2, ensure_ascii=False) + "\n").encode()),
                         "919066cf3f50b2c15137cad73be410aa19b5d02316bd8ac92a33214d50fd594d")
        return previous

    def check_indexed_dining_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition(" PR384 indexed dining qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "773b862f5dd05421f337f07efc53605581d4f3dfcbe201dc97a2641aaf51b7cd")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44480827344", current)
        self.assertIn("f5f40581991a6ea104ff6494b5d4a49e2dabc840 / tree 7dbf1502548fa991bb6a863e216bae9c0093038c", current)
        self.assertIn("dc95e6226c3c2765567b176f465a6ff5d1f0981995a9a288a6844e55a8ae5171", current)
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44479666754", current)
        closure = "b37c21d185648fc18c3ecff80f0022fa554d97edd8b3137ad9bd39101bf9dc8f"
        self.assertIn(closure, current)
        digest = lambda value: review.digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        sources = dict(manifest["source_sha256"])
        self.assertEqual(len(sources), 85)
        self.assertEqual(digest(sources), closure)
        self.assertEqual(digest(manifest["atlases"]), "6a5dd21da0a1a548f8489624abaf0d2cc738634c4605abd0de48219aa9db5714")
        key = "scripts/rendering/illustrated_cafe.gd"
        self.assertEqual(sources[key], "b7cc3deeb173088f50076f1eecab52683258923b7c3e145d4122f48a7ca3a28a")
        sources[key] = "543564c57d1dbdff604941f1f3938877789d2d7366877bd185eeb206bc2966f2"
        previous = {**manifest, "provenance": prior, "source_sha256": sources}
        self.assertEqual(digest(sources), "3e2fbbc903834631e612cc3b782903a67683ac3dc85c08a94ce35332cc207b27")
        self.assertEqual(review.digest((json.dumps(previous, indent=2, ensure_ascii=False) + "\n").encode()),
                         "b61766be3f15497dac26add7ace0dd78fc98de5edec51e0908cefcd680b1403a")
        return previous

    def check_cold_floor_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition(" PR380 cold floor qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "f06915e4ae6620b95e1d178b841b2eb44a9cad5bbe063824b1ffcab8fc6df455")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44477371804", current)
        self.assertIn("51b97f1149b6d27736e4f64b73233023ab88afc0 / tree 581c159c8edf753d14a285f3dcb2ee2d41d371ad", current)
        self.assertIn("54248f764624ad53db6f7f43a98345a58722122986b562f775f6848c28907102", current)
        closure = "3e2fbbc903834631e612cc3b782903a67683ac3dc85c08a94ce35332cc207b27"
        self.assertIn(closure, current)
        digest = lambda value: review.digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        sources = dict(manifest["source_sha256"])
        self.assertEqual(len(sources), 85)
        self.assertEqual(digest(sources), closure)
        self.assertEqual(digest(manifest["atlases"]), "6a5dd21da0a1a548f8489624abaf0d2cc738634c4605abd0de48219aa9db5714")
        # Reverse exactly the one changed floor producer and one newly reachable
        # collision dependency; retain the whole PR378 closure and old history.
        self.assertEqual(sources.pop("scripts/gameplay/cafe_wall_collision.gd"),
                         "9a40d56cf81f1a84774359c8030369362df9b50a7455b83e704fc84f2a1b3db1")
        key = "scripts/gameplay/floor_cleaning_approach.gd"
        self.assertEqual(sources[key], "b43fec8c370d608faeaec5a57c9c40894ad699b36fdce8d58bb5f88e189243fe")
        sources[key] = "82f41e439423558f0d73b29456f934cada2bc653a1612e41932b4d2fc9d98fda"
        previous = {**manifest, "provenance": prior, "source_sha256": sources}
        self.assertEqual(len(sources), 84)
        self.assertEqual(digest(sources), "8cec2b771aeae3e3019a8381434ce011c692df6a2a9e01feb9fda19ee4efe352")
        self.assertEqual(review.digest((json.dumps(previous, indent=2, ensure_ascii=False) + "\n").encode()),
                         "4fb76f2a2d4bc23e5a212fe8d1015dad17ba8221eb4376097c4d8cfb3f242ae4")
        return previous

    def check_indexed_sink_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition(" PR378 indexed sink qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "c9cc47138a0bda4d3efe7fc09075241a866074cd8b8097b6aa4ce69d35b23c21")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44475039228", current)
        self.assertIn("d4fb134fde0dce38527b0cf83cf4388974c293da / tree 3c5a582f8e0e5e86832c4e0acb6b1e5c130f24d9", current)
        self.assertIn("fe82884184892e06cb793192295828e069f308059178feed15240f7271d320ff", current)
        closure = "8cec2b771aeae3e3019a8381434ce011c692df6a2a9e01feb9fda19ee4efe352"
        self.assertIn(closure, current)
        digest = lambda value: review.digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        sources = dict(manifest["source_sha256"])
        self.assertEqual(len(sources), 84)
        self.assertEqual(digest(sources), closure)
        self.assertEqual(digest(manifest["atlases"]), "6a5dd21da0a1a548f8489624abaf0d2cc738634c4605abd0de48219aa9db5714")
        transitions = {
            "scripts/gameplay/cafe_dishwashing.gd": (
                "b11e60709bf0ab3935029b55046e03416560e2ff736dbd138056027c1ac5f23a",
                "cb25c060b424ba6decf7aa457f4ca9e0dad4375a808111a775bb7811ca18e769"),
            "scripts/rendering/cafe_sink_wash_art.gd": (
                "295a503c4f8b7341155d9108e2056c6aaefaab76bde255210a2c58252f256b28",
                "d92f06eef5a8d6aeb9376dfd0ded365d3450746e4140d8d5037a6344c829b416"),
            "scripts/rendering/illustrated_cafe.gd": (
                "543564c57d1dbdff604941f1f3938877789d2d7366877bd185eeb206bc2966f2",
                "9f1a5bf162959679f19196e0e797870f4da6da86049c5f0f1dbb958e36edfb90"),
        }
        # Reverse only the individually qualified rows. The historical check
        # below still validates the complete prior closure and receipts.
        for key, (qualified, old) in transitions.items():
            self.assertEqual(sources[key], qualified)
            sources[key] = old
        previous = {**manifest, "provenance": prior, "source_sha256": sources}
        self.assertEqual(digest(sources), "722eabf4511fec4021832c036bdefd4c919ed3c71c2f6627ccd04a1ac1aff7bd")
        self.assertEqual(review.digest((json.dumps(previous, indent=2, ensure_ascii=False) + "\n").encode()),
                         "9fb67ddd0509386234815272cbfc1e197be3cb722181cb1cd3d28f33fe2f8369")
        return previous

    def check_service_lookup_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition("; PR373 service lookup qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "e096f74b00b7fb06b848c5f5bcfa3b695ac7e944bd39e02ed133ae9973fa5ef7")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44470208736", current)
        self.assertIn("29251c48c3a8e940bef4a8f600365833ac735dd4 / tree 60ea36b5aafe117a7ec0eaf336684a3f56b60dbb", current)
        self.assertIn("76715f7cbb0edcdbc5d6eec97368a1fc8bc0a200d8306c546607a59e71a1cc82", current)
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44471097329", current)
        closure = "722eabf4511fec4021832c036bdefd4c919ed3c71c2f6627ccd04a1ac1aff7bd"
        self.assertIn(closure, current)
        sources = dict(manifest["source_sha256"])
        self.assertEqual(len(sources), 84)
        self.assertEqual(review.digest(json.dumps(sources, sort_keys=True, separators=(",", ":")).encode()), closure)
        # Only the qualified producer may advance. Reconstruct and verify the
        # complete pinned predecessor before checking PR371 and PR352 as before.
        key = "scripts/rendering/illustrated_cafe.gd"
        self.assertEqual(sources[key], "9f1a5bf162959679f19196e0e797870f4da6da86049c5f0f1dbb958e36edfb90")
        sources[key] = "6c53121163021b0dcef679bee61ae6e608da1af551a588d2632dac5f796325cb"
        previous = {**manifest, "provenance": prior, "source_sha256": sources}
        self.assertEqual(review.digest((json.dumps(previous, indent=2, ensure_ascii=False) + "\n").encode()),
                         "0681e6e3e78ee5637b787960ad02305617db4dc1f6acb214479c01bf4c905b67")
        return previous

    def check_scaling_manifest(self, manifest):
        prior, separator, current = manifest["provenance"].partition("; PR371 scaling-path qualification ")
        self.assertTrue(separator)
        self.assertEqual(review.digest(prior.encode()), "626c50c1a18b6dec8f54712aee2ed7d72b49e0749d668201d84475963d434456")
        self.assertIn("https://github.com/yiyousiow000814/little-leaf/actions/runs/44467477097", current)
        self.assertIn("a01104edc9eafc7edbe4705ff2c85a8c242353d2 / tree dd1a6146cac410a0ef989398e00e125f4db22922", current)
        self.assertIn("93af2eaa795842eb5311673165ec7e043aaa225179a7557c4a9a72dfbf996520", current)
        closure = "843ef265f30925961f72048a0b4c71dc1ecd6c401e61095eb576cf26f0e19e1c"
        self.assertIn(closure, current)
        digest = lambda value: review.digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())
        self.assertEqual(digest(manifest["atlases"]), "6a5dd21da0a1a548f8489624abaf0d2cc738634c4605abd0de48219aa9db5714")
        self.assertEqual(tuple(manifest["atlases"][name]["rgba_sha256"] for name in review.NAMES), review.EXPECTED_RGBA)
        previous = dict(manifest["source_sha256"])
        self.assertEqual(len(previous), 84)
        self.assertEqual(digest(previous), closure)
        # Undo exactly the four qualified replacements and one addition to
        # check the complete standby producer closure, not only changed rows.
        transitions = {
            "scripts/gameplay/cafe_dining_sets.gd": (
                "f4545e3abe35582d6b980ae2bfddb5046d3da809cc9be44b2817ec6369ac5b28",
                "300fe1979fd31f3700dbb02441cd0c96ba17406f4388755ef5e8bccf395a3dd3"),
            "scripts/gameplay/cafe_wall_openings.gd": (
                "a90a9416d0f400f1b9cfa73bb09702b677744cbb7d178f3897a5f7228cb9721e",
                "3bb835e16cbce15dd0e51e8716c6896bc6fbf7407d5296fe4fc673d88a0de933"),
            "scripts/rendering/illustrated_cafe.gd": (
                "11ff59969cf60918b5e2b48c1df7f436b76d48ee9798530d82d8caa7d178023e",
                "6c53121163021b0dcef679bee61ae6e608da1af551a588d2632dac5f796325cb"),
            "scripts/rendering/illustrated_openings.gd": (
                "e17458b8b35b04aca43da1ba38c8d6098a9d35ca71f8f03e2a0d4e83aaf57672",
                "8e6f40c7bb868de97a309a50bc6ef06cd0202f54877132945e317c5e34e6ff2f"),
            "scripts/rendering/illustrated_wall_queries.gd": (
                None, "356fef3f88e7ca586c6bd73f64e55c4c453fd3bd411a09bf497cf0eed6c09bec"),
        }
        for name, (old, qualified) in transitions.items():
            self.assertEqual(previous.pop(name), qualified, name)
            if old is not None:
                previous[name] = old
        self.assertEqual(len(previous), 83)
        self.assertEqual(digest(previous), "6117588144ac91122aadd90d6651fff158b07dd1647f6ba3b9ef992fff1dabde")
        return previous

    def test_engine_error_is_retained_and_stops_before_timeout(self):
        log = self.folder / "early-error.log"
        started = time.monotonic()
        code, reason = review.execute_native(
            [sys.executable, "-c", 'import time; print("SCRIPT ERROR: synthetic", flush=True); time.sleep(60)'],
            os.environ.copy(), log, timeout=10)
        self.assertNotEqual(code, 0)
        self.assertEqual(reason, "engine reported an error")
        self.assertIn("SCRIPT ERROR: synthetic", log.read_text())
        self.assertLess(time.monotonic() - started, 5)

    def test_silent_owned_process_is_bounded(self):
        code, reason = review.execute_native([sys.executable, "-c", "import time; time.sleep(60)"],
                                            os.environ.copy(), self.folder / "timeout.log", timeout=.15)
        self.assertNotEqual(code, 0)
        self.assertEqual(reason, "native stage timed out")

    @unittest.skipUnless(os.name == "nt", "Windows denies deletion of open log files")
    def test_failed_windows_launcher_releases_child_log_handle(self):
        log = self.folder / "child.log"
        launcher = (
            "import subprocess, sys, time; "
            "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(15)'], "
            "stdout=sys.stdout, stderr=sys.stderr); "
            "print('SCRIPT ERROR: synthetic child', flush=True); time.sleep(15)"
        )
        code, reason = review.execute_native([sys.executable, "-c", launcher],
                                            os.environ.copy(), log, timeout=5)
        self.assertNotEqual(code, 0)
        self.assertEqual(reason, "engine reported an error")
        self.assertIn("synthetic child", log.read_text())
        log.unlink()

    def test_workflow_is_read_only_pr349_and_not_a_deployment_route(self):
        text = (ROOT / ".github/workflows/storage-native-review.yml").read_text()
        for required in ("number == 349", "feat/decorate-storage", "contents: read", "persist-credentials: false",
                         "github.event.pull_request.head.sha == '875d6df54327ab410b659facfb544b0a61dc4ed6'",
                         "--native-only", "github.event.pull_request.head.sha", "if: always()"):
            self.assertIn(required, text)
        for forbidden in ("workflow_dispatch", "pull_request_target", "secrets.", "write-manifest", "build_web.py",
                          "firebase", "needs:", "contents: write", "id-token:"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
