"""Exercise reviewed device evidence without claiming physical device runs."""

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from release import delivery_summary as summary
from release import safari_acceptance as safari
from release.common_firebase import embedded_path
from release.firebase_release_gate import REPOSITORY
from release.release_authority import canonical
from release.verify_web_destination import FIREBASE, ITCH
from tests.tooling.test_delivery_summary_evidence import QUALIFIED, SOURCE, TAG, common as common_fixture

NOW = datetime(2026, 12, 11, tzinfo=timezone.utc)


def common():
    return dict(common_fixture(), schema_version=3)


def physical(device="iPhone", *, target="web-itch", at="2026-12-10T00:05:00Z"):
    fixed = FIREBASE + embedded_path(common()).lstrip("/")
    return {"target": target, "device": device, "device_model": f"{device} 14",
            "os_version": "18.5", "safari_version": "18.5", "method": "manual-physical-safari",
            "profile": "synthetic-test", "observed_at": at,
            "checks": dict.fromkeys(safari.CHECKS, True), "evidence_sha256": "5" * 64,
            "evidence_url": "https://github.com/user-attachments/assets/12345678-1234-1234-1234-123456789abc",
            "launch_url": ITCH if target == "web-itch" else FIREBASE,
            "runtime_entry": fixed if target == "web-itch" else FIREBASE,
            "loaded_tag": TAG, "loaded_source_commit": SOURCE}


def publication(target="web-itch"):
    release = common()
    fixed = FIREBASE + embedded_path(release).lstrip("/")
    selected = "https://html-classic.itch.zone/html/123/index.html" if target == "web-itch" else FIREBASE
    assets = {selected: {"sha256": "1" * 64}, fixed: {"sha256": "2" * 64}}
    return dict(summary.identity(release), **QUALIFIED, target=target, status="verified", publication_attempt=1,
                publication_run=62, publication_status="completed" if target == "web-itch" else "already-current",
                url=ITCH if target == "web-itch" else FIREBASE, selected_entry=selected, fixed_entry=fixed,
                provider_revision=({"build_id": 12, "upload_id": 8, "version": TAG[1:]} if target == "web-itch"
                                   else {"release": "release-fixture", "version": "hosting-fixture"}), served_assets=assets,
                served_assets_sha256=hashlib.sha256(canonical(assets)).hexdigest())


class SafariAcceptanceTests(unittest.TestCase):
    def test_requires_physical_device_synthetic_profile_and_ordered_checks(self):
        row = physical()
        self.assertEqual(safari.observation(row, NOW), row)
        for change in ({"method": "desktop-webkit"}, {"profile": "live"}, {"device_model": "iPhone Simulator"},
                       {"device": "iPad"}, {"evidence_url": "https://example.com/recording"},
                       {"checks": dict(row["checks"], synthetic_save=False)},
                       {"observed_at": "2026-12-25T00:05:00Z"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                safari.observation(row | change, NOW)

    def test_actions_recording_requires_matching_artifact_run_and_digest(self):
        row = dict(physical(), evidence_url=f"https://github.com/{REPOSITORY}/actions/runs/11/artifacts/22")
        api = Mock()
        expected = {"id": 22, "workflow_run": {"id": 11}, "digest": "sha256:" + row["evidence_sha256"],
                    "expired": False}
        api.read.return_value = expected
        safari.verify_recording_reference(api, row)
        api.read.assert_called_once_with("actions/artifacts/22")
        for change in ({"workflow_run": {"id": 12}}, {"digest": "sha256:" + "0" * 64}, {"expired": True}):
            api.read.return_value = expected | change
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "authenticated repository artifact"):
                safari.verify_recording_reference(api, row)

    def test_signed_scope_binds_observed_marker_entry_and_exact_provider_revision(self):
        row, web = physical(), publication()
        scope = safari.expected_scope(common(), QUALIFIED, web, row)
        self.assertEqual(scope["web"]["provider_revision"], web["provider_revision"])
        self.assertEqual(scope["web"]["served_assets_sha256"], web["served_assets_sha256"])
        for change in ({"loaded_source_commit": "b" * 40}, {"runtime_entry": FIREBASE},
                       {"launch_url": FIREBASE}, {"loaded_tag": "v0.1.12"}):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "loaded release marker"):
                safari.expected_scope(common(), QUALIFIED, web, row | change)
        with self.assertRaisesRegex(ValueError, "public inventory"):
            safari.expected_scope(common(), QUALIFIED, dict(web, served_assets_sha256="0" * 64), row)

    def test_latest_reviewed_observation_per_device_refuses_stale_revision_and_delayed_receipt(self):
        web = publication()
        phone = physical(at="2026-12-10T00:06:00Z")
        phone["checks"]["cold_reopen"] = False
        rows = {71: phone, 72: physical(), 73: physical("iPad"), 74: physical("iPad")}
        parent = common()
        records, reviews = {}, {}
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            for run_id, row in rows.items():
                bound = dict(web, provider_revision={"id": 11}) if run_id == 74 else web
                scope = safari.expected_scope(parent, QUALIFIED, bound, row)
                reviews[run_id] = {"run_id": run_id, "reviewer_ids": [12]}
                records[run_id] = {"schema": safari.SCHEMA, "run": run_id, "scope": scope,
                                   "accepted_at": "2026-12-10T01:00:00Z", "approval_sha256": "3" * 64,
                                   "protected_review": reviews[run_id],
                                   "scope_sha256": hashlib.sha256(canonical(scope)).hexdigest()}
                folder = root / str(run_id)
                folder.mkdir()
                (folder / "safari-acceptance.json").write_bytes(canonical(records[run_id]))
                (folder / "approval.json").write_bytes(b"grant fixture")
                (folder / "approval.sig").write_bytes(b"signature fixture")
            api = Mock()
            api.read.return_value = {"path": safari.GITHUB_PUBLICATION_WORKFLOW, "state": "active"}
            title = safari.TITLE.format(TAG, parent["common_run_id"])
            api.pages.return_value = [{"id": run, "display_title": title, "status": "completed"} for run in rows]

            def authenticated(api, run_id, workflow, title, event):
                return {"id": run_id, "created_at": "2026-12-10T00:55:00Z",
                        "updated_at": "2026-12-10T01:01:00Z", "head_sha": SOURCE}

            with patch.object(summary, "authenticated_attempt", side_effect=authenticated), \
                    patch.object(summary, "exact_job", return_value="success"), \
                    patch.object(summary, "report_artifact", side_effect=lambda *args: args[-1]), \
                    patch.object(safari, "github_publication_review", side_effect=lambda api, run, sha: reviews[run]), \
                    patch.object(safari, "authorize", return_value="3" * 64):
                result = safari.summarize(api, parent, QUALIFIED, {"web-itch": web}, "2026-12-10T00:00:00Z", root)
            self.assertEqual({key: receipt["run"] for key, receipt in result.items()},
                             {("web-itch", "iPhone"): 71, ("web-itch", "iPad"): 73})
            rendered, complete = summary.render(parent, {}, {"web-itch": web}, QUALIFIED, safari=result)
            self.assertIn("| web-itch | iPhone 14 · OS 18.5 · Safari 18.5 | passed | passed | failed |", rendered)
            self.assertIn("| web-itch | iPad 14 · OS 18.5 · Safari 18.5 | passed | passed | passed |", rendered)
            self.assertIn("| web-firebase | iPhone | pending | pending | pending |", rendered)
            self.assertFalse(complete)
