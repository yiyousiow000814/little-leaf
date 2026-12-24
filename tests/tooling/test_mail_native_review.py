"""Fast diagnostic/source guards; synthetic PNG headers are not pixel evidence."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch

from tools.build.project_layout import projected_shells
from tests.tooling import current_main_review_receipt as current_main_receipt

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("mail_review", ROOT / "tools/diagnostics/mail_native_review.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class MailNativeReviewTests(unittest.TestCase):
    def check_current_main_postimage(self):
        # Local Godot 4.6.3 Mail claim/render/UI and live pending-claim checks,
        # receipt 7a4ca1078ba1eedc44751f6d168e43c767d4c6e914b8f1ad256be6e655653337.
        # Six-path review manifest 8da990e757d6da53f8098b0ccd41db6ae9dfce3f055b4c4d81a666eef1b70c0c.
        # Headless behavior only; this is not a new historical capture.
        # PR410 headless claim/render/UI passed on the exact new Main in run
        # 47326422583 (jobs 145018834416, 145018834308, 145018834589).
        # PR415 current-source headless Mail/Storage/Intro checks: 47760581622.
        # Combined desktop contact/audio revision passed current headless Mail,
        # Storage, Parking UI and Intro checks; historical capture remains immutable.
        # Native default-loop selection changes only the current Main postimage.
        # PR422 exact Main passed headless Mail claim/render/UI (17/75/118 checks),
        # run 47944543267; the historical capture is unchanged.
        # Fixed-workface arrival reuse: exact headless Mail claim/render/UI
        # passed 17/75/118 checks on cc9fff8c + this Main postimage.
        # Historical capture unchanged; local engine receipt SHA-256: 715b131240a35ea62a035ba568f4f2f6c0e202407f0c34f1341cb19c9d6587ef.
        # Route-cache contract comment only (no executable Main change).
        # Exact headless Mail claim/render/UI: 17/75/118 checks.
        # Historical capture unchanged; local engine receipt SHA-256: 883c14c46cd84a66cf046b0eac17a2efc077dd67f7eefe93d1d678b74a0fde9d.
        self.assertEqual(review.sha(ROOT / "game/scripts/main.gd"), current_main_receipt.CURRENT_MAIN_SHA256,
                         "current Mail Main postimage")

    def test_current_main_rejects_stale_and_unexpected_postimages(self):
        main = ROOT / "game/scripts/main.gd"
        original = review.sha
        for stale in ("4d318dd9f63a7e3fd5fb04fcc80f58886662f7d69d46a70f14e3a37a75e9b607",
                      "ac49ba2ababf93738e3a8d50852804e404c7c49bfbab6eb8d56b8543bd77467c", "0" * 64):
            with self.subTest(stale=stale):
                with patch.object(review, "sha", side_effect=lambda p: stale if p == main else original(p)):
                    with self.assertRaisesRegex(AssertionError, "current Mail Main postimage"):
                        self.check_current_main_postimage()

    def test_exact_postimages_and_no_unreviewed_production(self):
        main = "game/scripts/main.gd"
        captured_main = "a585cfa764e893bb974343fe8dc77d5365ff8b8ac7ae17be5dbf6167bdf47b78"
        adapter = "platform/web/little_leaf_firebase.js"
        captured_adapter = "d63b7ec0343aebb534e9c0b4f86197519ce7ac2dbf14476d510dcaeba550d027"
        boot = "platform/web/little_leaf_firebase_boot.mjs"
        captured_boot = "39f7cbefab4a6155e79ff00537dde479b88b0b87b314d38014bcf1764ea32635"
        # The ownership continuation is not part of the historical Mail capture.
        current_adapter = "d637747b96d713d691b8f9675bdd05a77a3a686dc3ec752022751ddca87375f0"
        # Current compact UI is separately headless-tested by Toolbar Help and Support Mail.
        # ee10954 decor naming on Windows. See current_main_review_receipt.
        # Prior compact UI SHA256 e10792973b90a4c273f96798a7ebdd25045579592093c54a987bb10c74d5e009.
        # #583 tutorial keyboard entry: bb7e8071c5bf164e7d6a9b6f194fac4d58d30259, same-tree PR build.
        # https://github.com/yiyousiow000814/little-leaf/actions/runs/49073978280 (attempt 1)
        # Toolbar Help 2348, Support Mail 17/75/149, tutorial 355; headless, not new visuals.
        # Merged native summary SHA256 2da0d567c65383e06dbcd01ba3f6c21ec4a4b935c503e231ce80f8448335e139.
        # Prior compact UI SHA256 b0de30b0a19a47ead53003cc297d60a8af6e845dfdafc4f6a447483c3fc102e5.
        # #577 Decorate hit ownership: 744885473b5d3a7f52c9e9f3938abc03d922be95.
        # Godot 4.6.3 headless: Toolbar Help 2348, Mail 17/75/149, tutorial 357.
        # Prior compact UI SHA256 a034e155c24a2382724ab44a41c45a7e5f2854ca510289f9541bc9d3e98cdfd8.
        # The original Mail capture remains pinned below.
        # #700 retains the browser codec in both shells, including record player saves.
        # Keep the historical capture frozen and verify its successors separately.
        # Retired bin removed from grants and labels. Existing v17 saves remain readable.
        # Loading shell successor: only the live presentation changed. Mail claim/render/UI
        # 17/75/149 on run 51306177962; current boot contract rechecked, not a new visual capture.
        current_layout = {
            # #748 uses an empty candidate before loading either Web authority.
            # Hosted native 51468377280, Mail 17/75/149. Frozen capture unchanged.
            "game/scripts/persistence/cafe_web_save.gd": "13c87bf7c21c88672c5c5ccf01661fc5bca1f044a62925181574f1b47a55ccc2",
            "platform/firebase/support_mail_contract.mjs": "3843c99035f4d9b9f8f7bee38c590bbc79af80c51f5d5a5fa67b5e7f6d36c88a",
            "platform/web/little_leaf_vault.js": "2b533c0d3877a232bf6c659e22898f3016163cca24871955a7e1f1ad6233b132",
            "platform/web/little_leaf_crazygames_shell.html": "191adf17d46687554355c7e1f97e976cf67c308a2632fb855f8cfd7972ba0c9b",
            "platform/web/little_leaf_shell.html": "06e88b420bafe00ab9497d4c7739cf9ddd25d77664827a0c8bba073358bfb129",
            "game/scripts/ui/cafe_compact_ui.gd": "273f53c5fbfea07ed45b24a0a9aeb4766b37e01ca54b6413ce59d17d35abfce5",
            "game/scripts/ui/cafe_support_mail.gd": "ad190cc53268240210dcb881d82b7877889d594470caf3a38d3f16cfd35c4a1a",
            # #697 retired counter removed from grants, preview still gated. Mail UI 149.
            review.FIXTURE: "55ef33fceada9021f33881e046a056c08ab7a66fa8aea252ed2561874ff27da7",
        }
        # #662 tracks templates above and preserves the exact pre-extraction runtime bytes.
        self.assertEqual({path: hashlib.sha256(data).hexdigest()
                          for path, data in projected_shells(ROOT).items()}, {
            "web/little_leaf_crazygames_shell.html": "5541a8f14bd389a3f109067573d2ffbc6e79826ed1bdcd1acd7d7a4c1f18f8e3",
            "web/little_leaf_shell.html": "0bf5ff8cc02eb9ce64bb12d7702279c9e5b1c516e640010d061223400b067a6a",
        })
        original = review.sha
        for path, digest in current_layout.items():
            self.assertEqual(original(ROOT / path), digest, path)
        self.assertEqual(review.REVIEWED_POSTIMAGES[main], captured_main)
        self.assertEqual(review.REVIEWED_POSTIMAGES[adapter], captured_adapter)
        self.assertEqual(review.REVIEWED_POSTIMAGES[boot], captured_boot)
        self.check_current_main_postimage()
        self.assertEqual(original(ROOT / adapter), current_adapter)
        # The old capture verifier still refuses a successor on live files.
        with self.assertRaisesRegex(RuntimeError, "postimage"):
            review.verify_postimages(review.REVIEWED_POSTIMAGES, ROOT)

        def historical_sha(path):
            # Exercise the frozen guard with only the archived postimages
            # replaced; every other byte is read normally.
            if path == ROOT / main:
                return captured_main
            if path == ROOT / adapter:
                return captured_adapter
            if path == ROOT / boot:
                return captured_boot
            name = path.relative_to(ROOT).as_posix()
            if name in current_layout:
                return review.FIXTURE_SHA if name == review.FIXTURE else review.REVIEWED_POSTIMAGES[name]
            return original(path)

        with patch.object(review, "sha", side_effect=historical_sha):
            review.verify_postimages(review.REVIEWED_POSTIMAGES, ROOT)
            with self.assertRaisesRegex(RuntimeError, "paths"):
                review.verify_postimages([*review.REVIEWED_POSTIMAGES, "game/scripts/unreviewed.gd"], ROOT)
        for name in (main, adapter, boot, "platform/firebase/support_mail_service.mjs", *current_layout):
            with patch.object(review, "sha", side_effect=lambda p: "0" * 64 if p == ROOT / name else historical_sha(p)):
                with self.assertRaises(RuntimeError):
                    review.verify_postimages(review.REVIEWED_POSTIMAGES, ROOT)

    def test_three_composer_frames_are_structural_evidence_not_acceptance(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            for surface in review.SURFACES:
                for size in review.SIZES:
                    (folder / f"{surface}-{size}.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 8
                        + struct.pack(">II", *map(int, size.split("x"))) + b"\0" * 1100)
            receipt = {"synthetic_only": True, "player_save_used": False, "rendered_pngs": True,
                       "display": "X11", "renderer": "gl_compatibility"}
            (folder / "capture-receipt.json").write_text(json.dumps(receipt))
            log = 'OpenGL API - Compatibility\nSUPPORT_MAIL_UI_RESULT {"checks":200,"failures":[]}\n'
            result = review.check_frames(folder, log)
            self.assertEqual(len(result["frames"]), 3)
            self.assertFalse(result["pixels_inspected"])
            for bad in (log.replace("OpenGL API", "headless"), log + log,
                        log.replace('"failures":[]', '"failures":["overflow"]')):
                with self.assertRaises(RuntimeError):
                    review.check_frames(folder, bad)
            receipt["player_save_used"] = True
            (folder / "capture-receipt.json").write_text(json.dumps(receipt))
            with self.assertRaisesRegex(RuntimeError, "isolated"):
                review.check_frames(folder, log)

    def test_workflow_is_same_repo_read_only_and_has_no_deployment_route(self):
        source = (ROOT / ".github/workflows/mail-native-review.yml").read_text()
        for required in ("number == 329", "codex/support-mail-gifts-item20-011", "contents: read",
                         "head.repo.full_name == github.repository", "persist-credentials: false",
                         "--native-only", "--verify-only", "if: always()", "--ignore-scripts",
                         "setup-node@249970729cb0ef3589644e2896645e5dc5ba9c38", "node-version: '22.20.0'",
                         "GOOGLE_APPLICATION_CREDENTIALS: ''", "FIREBASE_TOKEN: ''",
                         "METADATA_SERVER_DETECTION: 'none'", "grep -q 'MetadataLookupWarning'"):
            self.assertIn(required, source)
        for forbidden in ("workflow_dispatch", "pull_request_target", "secrets.", "write-manifest",
                          "firebase deploy", "contents: write", "id-token:", "rules deploy"):
            self.assertNotIn(forbidden, source)
        self.assertNotIn("functions", json.loads((ROOT / "platform/firebase/firebase.json").read_text()))
        native_condition = source.split("  native:\n", 1)[1].split("    if: ", 1)[1].splitlines()[0]
        self.assertIn("head.sha == '02875bce37c54a29b122f85c200b544acddcdc67'", native_condition)
        self.assertEqual(source.count("head.sha == '02875bce37c54a29b122f85c200b544acddcdc67'"), 1)
        emulator_condition = source.split("  emulator:\n", 1)[1].splitlines()[0]
        self.assertIn("head.sha == '1bf6ee8de84496fd27ccd1f9b23658c4fa6b63fa'", emulator_condition)
        self.assertEqual(source.count("head.sha == '1bf6ee8de84496fd27ccd1f9b23658c4fa6b63fa'"), 1)

    def test_admin_emulator_fixtures_refuse_non_loopback_before_initialization(self):
        for name in ("support_mail.test.mjs", "support_mail_audience.emulator.test.mjs", "support_storage_routing.rules.test.mjs", "support_mail_rules.test.mjs"):
            source = (ROOT / "platform/firebase" / name).read_text()
            self.assertIn("FIRESTORE_EMULATOR_HOST||''", source)
            self.assertIn("127\\.0\\.0\\.1|localhost", source)
            self.assertLess(source.index("assert.match(process.env.FIRESTORE_EMULATOR_HOST"), source.index("initializeTestEnvironment({" if name=="support_mail_rules.test.mjs" else "initializeApp({"))
            self.assertIn("projectId:'demo-little-leaf", source)

    def test_reuses_retained_native_and_atlas_guards_without_regeneration(self):
        source = (ROOT / "tools/diagnostics/mail_native_review.py").read_text()
        for required in ("native.execute_native", "native.check_closure", "atlas.asset(name)", "stage_project",
                         '"atlas_regenerated": False', '"player_save_used": False', "OLD_PR_HEAD"):
            self.assertIn(required, source)
        self.assertNotIn("--write-manifest", source)
        self.assertNotIn('run("atlas-native"', source)
        self.assertEqual(review.BASE, "f6ebeccd9fb8d2ded28895dc2f134c2a491f1ced")
        self.assertEqual(review.PRIOR_CAPTURE_HEAD, "1bf6ee8de84496fd27ccd1f9b23658c4fa6b63fa")
        self.assertEqual(review.PRIOR_CAPTURE_RUN, 39017375011)
        self.assertIn("--capture-composer-only", source)


if __name__ == "__main__":
    unittest.main()
