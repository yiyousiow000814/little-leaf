"""Exercise exact Latest authorization and readback without a remote API writer."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from release import delivery_summary
from release import unified_latest as latest
from release.release_metadata import fixed_itch_path
from release.safari_acceptance import DEVICES
from release.verify_web_destination import FIREBASE


def fixture():
    scope = {"operation": latest.OPERATION, "repository": latest.REPOSITORY, "channel": "stable",
             "tag": "v0.1.11", "tag_object": "a" * 40, "source_commit": "c" * 40,
             "release": {"id": 24},
             "expected_latest": {"id": 23, "tag": "v0.1.10d", "tag_object": "b" * 40, "source_commit": "d" * 40},
             "desktop": dict.fromkeys(latest.DOWNLOADS), "web": dict.fromkeys(latest.WEB_TARGETS),
             "custody": {"common": {"capture_run": 4}, "web": {"qualification_run": 5},
                         "desktop": {target: {"capture_run": 3} for target in latest.TARGETS}},
             "native_acceptance": dict.fromkeys(latest.TARGETS),
             "safari_acceptance": {f"{target}/{device}": 7 for target in latest.WEB_TARGETS for device in DEVICES}}
    new = {"id": 24, "tag": scope["tag"], "tag_object": scope["tag_object"], "source_commit": scope["source_commit"]}
    return scope, new


class UnifiedLatestTests(unittest.TestCase):
    def test_one_approved_update_and_independent_latest_readback(self):
        scope, new = fixture()
        approval, review = (b"grant", b"signature"), {"run_id": 11}
        update = Mock()
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(latest, "recheck_candidate") as reconcile,
            patch.object(latest, "recheck_web_publications") as recheck_web,
            patch.object(latest, "recheck_web_delivery") as recheck_live,
            patch.object(latest, "latest_baseline", side_effect=[scope["expected_latest"], scope["expected_latest"], new]),
            patch.object(latest, "authorize", return_value="e" * 64) as authorize,
        ):
            path = Path(scratch) / "receipt.json"
            result = latest.promote(Mock(), scope, approval, review, path, update=update)
            self.assertEqual(json.loads(path.read_bytes()), result)
            self.assertEqual(result["status"], "latest-updated-and-verified")
            self.assertEqual(result["protected_review"], review)
            update.assert_called_once_with(24)
            self.assertEqual(reconcile.call_count, 2)
            recheck_web.assert_called_once()
            recheck_live.assert_called_once()
            self.assertEqual(authorize.call_count, 2)
            self.assertEqual(authorize.call_args.kwargs["expected_scope"], scope)

    def test_drift_and_lost_update_never_repeat_or_claim_success(self):
        scope, new = fixture()
        approval, review = (b"grant", b"signature"), {"run_id": 11}
        with (tempfile.TemporaryDirectory() as scratch, patch.object(latest, "recheck_candidate"),
              patch.object(latest, "recheck_web_publications"), patch.object(latest, "recheck_web_delivery")):
            path = Path(scratch) / "receipt.json"
            for baselines, error, writes in (
                ([new], "changed since", 0),
                ([scope["expected_latest"], new], "changed before", 0),
                ([scope["expected_latest"]] * 3, "did not read back", 1),
            ):
                update = Mock()
                with (
                    self.subTest(error=error),
                    patch.object(latest, "latest_baseline", side_effect=baselines),
                    patch.object(latest, "authorize", return_value="e" * 64),
                    self.assertRaisesRegex(ValueError, error),
                ):
                    latest.promote(Mock(), scope, approval, review, path, update=update)
                self.assertEqual(update.call_count, writes)
            self.assertEqual(json.loads(path.read_bytes())["status"], "latest-update-outcome-unconfirmed")
            path.unlink()
            update = Mock()
            with (
                patch.object(latest, "latest_baseline", return_value=scope["expected_latest"]),
                patch.object(latest, "authorize", side_effect=["e" * 64, ValueError("Approval expired during readback")]),
                self.assertRaisesRegex(ValueError, "expired during readback"),
            ):
                latest.promote(Mock(), scope, approval, review, path, update=update)
            update.assert_not_called()
            self.assertFalse(path.exists())

    def test_new_web_request_blocks_latest_before_any_update(self):
        scope, _ = fixture()
        scope["common_run"] = 50
        scope["web"] = {"web-firebase": {"qualification_run": 52, "original_publication_run": 90},
                        "web-itch": {"qualification_run": 52, "original_publication_run": 91}}
        api, update = Mock(), Mock()
        cutoff = "2026-12-01T00:00:00Z"
        api.read.return_value = {"id": 50, "run_attempt": 1, "head_sha": scope["source_commit"], "created_at": cutoff}
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(latest, "recheck_candidate"),
            patch.object(latest, "latest_baseline", return_value=scope["expected_latest"]),
            patch.object(latest, "authorize", return_value="e" * 64),
            patch.object(latest, "recheck_web_delivery"),
            patch.object(delivery_summary, "latest_web_publication", side_effect=[
                {"id": 90, "run_attempt": 1, "status": "completed"},
                {"id": 92, "run_attempt": 1, "status": "queued"},
            ]) as newest,
        ):
            receipt = Path(scratch) / "receipt.json"
            with self.assertRaisesRegex(ValueError, "no longer the newest"):
                latest.promote(api, scope, (b"grant", b"signature"), {"run_id": 11}, receipt, update=update)
            update.assert_not_called()
            api.read.assert_called_once_with("actions/runs/50/attempts/1")
            self.assertEqual(newest.call_args.args, (api, "web-itch", scope["web"]["web-itch"], cutoff))
            self.assertFalse(receipt.exists())

    def test_drift_in_public_entries_headers_or_provider_revision_blocks_latest(self):
        scope, _ = fixture()
        fixed = FIREBASE.rstrip("/") + fixed_itch_path(scope["tag"], scope["source_commit"])
        frame = "https://html-classic.itch.zone/html/987/index.html"
        record = {"size": 31, "sha256": "a" * 64, "headers": {"cache-control": ["no-cache"]}}
        scope["web"] = {
            target: {"selected_entry": entry, "fixed_entry": fixed,
                     "entry_observations": {entry: record, fixed: record}, "provider_revision": {"id": identity}}
            for target, entry, identity in (("web-firebase", FIREBASE, 5), ("web-itch", frame, 8))
        }
        update, hosting, itch = Mock(), Mock(), Mock()
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(latest, "recheck_candidate"),
            patch.object(latest, "recheck_web_publications"),
            patch.object(latest, "latest_baseline", return_value=scope["expected_latest"]),
            patch.object(latest, "authorize", return_value="e" * 64),
            patch("release.verify_web_destination.selected_itch_entry", return_value=frame) as selected,
            patch("release.verify_web_destination.revisit_provider") as provider,
            patch("release.fixed_entry_evidence._verify_payload") as verify_entry,
        ):
            receipt = Path(scratch) / "receipt.json"

            def promote():
                latest.promote(Mock(), scope, (b"grant", b"signature"), {"run_id": 11}, receipt,
                               update=update, hosting=hosting, itch_status=itch)

            provider.side_effect = lambda target, row, **kwargs: row["provider_revision"]
            latest.recheck_web_delivery(scope, hosting=hosting, itch_status=itch)
            self.assertEqual([call.args[1] for call in verify_entry.call_args_list], [FIREBASE, fixed, frame, fixed])

            verify_entry.side_effect = ValueError("Public effective headers differ")
            with self.assertRaisesRegex(ValueError, "headers differ"):
                promote()
            verify_entry.side_effect = None
            provider.side_effect = [{"id": 6}]
            with self.assertRaisesRegex(ValueError, "provider revision changed for web-firebase"):
                promote()
            provider.side_effect = lambda target, row, **kwargs: row["provider_revision"]
            selected.side_effect = [frame, frame.replace("987", "988")]
            with self.assertRaisesRegex(ValueError, "itch entry changed during final readback"):
                promote()
            with self.assertRaisesRegex(ValueError, "both current Web provider readers"):
                latest.recheck_web_delivery(scope, hosting=None, itch_status=itch)
            update.assert_not_called()
            self.assertFalse(receipt.exists())

    def test_missing_destination_or_approval_stops_the_writer(self):
        scope, _ = fixture()
        update = Mock()
        with tempfile.TemporaryDirectory() as scratch, patch.object(latest, "recheck_candidate") as recheck:
            path = Path(scratch) / "receipt.json"
            with self.assertRaisesRegex(ValueError, "all five destinations"):
                latest.promote(Mock(), dict(scope, web={}), (b"", b""), {}, path, update=update)
            with self.assertRaisesRegex(ValueError, "reviewed custody evidence"):
                latest.promote(Mock(), dict(scope, custody={}), (b"", b""), {}, path, update=update)
            recheck.assert_not_called()
            with (
                patch.object(latest, "latest_baseline", return_value=scope["expected_latest"]),
                patch.object(latest, "authorize", side_effect=ValueError("signature fixture rejected")),
                self.assertRaisesRegex(ValueError, "signature fixture rejected"),
            ):
                latest.promote(Mock(), scope, (b"", b""), {}, path, update=update)
            update.assert_not_called()

    def test_exact_release_already_latest_is_read_only(self):
        scope, new = fixture()
        scope["expected_latest"] = new
        update = Mock()
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(latest, "recheck_candidate"),
            patch.object(latest, "latest_baseline", return_value=new),
        ):
            result = latest.promote(Mock(), scope, (b"", b""), {}, Path(scratch) / "receipt.json", update=update)
        self.assertEqual(result["status"], "already-latest")
        update.assert_not_called()

    def test_rest_update_changes_only_latest_for_the_exact_release_id(self):
        with patch.object(latest.subprocess, "run") as run:
            latest.update_release(24)
            run.assert_called_once_with(
                ["gh", "api", "--method", "PATCH", f"repos/{latest.REPOSITORY}/releases/24",
                 "--raw-field", "make_latest=true", "--silent"], timeout=60, check=True)
