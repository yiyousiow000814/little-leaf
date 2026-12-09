"""Retained receipt fixtures never contact GitHub, custody, or delivery providers."""

import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

from release import delivery_evidence_custody as custody
from release import delivery_summary as summary
from release.firebase_release_gate import REPOSITORY
from release.release_authority import canonical
from tests.tooling.test_web_custody import DESTINATION, REVIEW, StoreFixture, TAG

APPROVAL = (b"grant", b"signature")
COMMON = {"tag": TAG, "common_run": 51, "tag_object": "d" * 40, "source_commit": "a" * 40, "source_tree": "c" * 40}
NAME = "little-leaf-safari-acceptance-61-1"


def fixture():
    run = {"id": 61, "run_attempt": 1, "path": custody.GITHUB_PUBLICATION_WORKFLOW, "workflow_id": 9,
           "head_sha": "a" * 40, "event": "workflow_dispatch", "display_title": "Safari receipt fixture",
           "created_at": "2026-12-01T05:00:00Z", "status": "completed",
           "repository": {"full_name": REPOSITORY}, "head_repository": {"full_name": REPOSITORY},
           "head_branch": "main"}
    report = {"status": "fixture-only"}
    raw = io.BytesIO()
    with ZipFile(raw, "w") as archive:
        archive.writestr("safari-acceptance.json", canonical(report))
    payload = raw.getvalue()
    artifact = {"id": 62, "name": NAME, "digest": "sha256:" + hashlib.sha256(payload).hexdigest(),
                "size_in_bytes": len(payload), "created_at": "2026-12-01T06:00:00Z",
                "expires_at": "2026-12-09T07:00:00Z", "workflow_run": {"id": 61, "head_sha": run["head_sha"]},
                "expired": False}
    entries = [{"run": {key: run[key] for key in custody.RUN_FIELDS},
                "artifact": {key: artifact[key] for key in custody.ARTIFACT_FIELDS}}]
    scope = {"schema": custody.SCHEMA, "operation": custody.CAPTURE, "custody_destination": DESTINATION,
             "release": COMMON, "entries": entries}
    return run, artifact, payload, scope, report


class DeliveryEvidenceCustodyTests(unittest.TestCase):
    def test_reading_a_retained_itch_receipt_requires_its_own_protected_workflow(self):
        env = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_RUN_ATTEMPT": "1",
               "GITHUB_WORKFLOW_REF": f"{REPOSITORY}/{custody.GITHUB_PUBLICATION_WORKFLOW}@refs/heads/main"}
        with patch.dict(custody.os.environ, env, clear=True), patch.object(custody, "CloudStorageCustody") as store:
            with self.assertRaisesRegex(ValueError, "protected reconciliation workflow on main"):
                custody.archived_reconciliation_api(Mock(), COMMON, "web-itch", 52, 63)
        store.assert_not_called()

    def test_reconciliation_scope_reads_only_the_original_itch_receipt_from_a_mixed_catalog(self):
        safari, saf_artifact, safari_zip, base_scope, _ = fixture()
        itch = dict(safari, id=63, path=custody.ITCH_PUBLICATION_WORKFLOW,
                    display_title="Unified itch write for qualification 52")
        body = canonical({"state": "completed", "itch_build_id": 17})
        wrapped = io.BytesIO()
        with ZipFile(wrapped, "w") as archive:
            archive.writestr("receipt.json", body)
        itch_zip = wrapped.getvalue()
        artifact = dict(saf_artifact, id=64, name="little-leaf-itch-unified-63-1",
                        workflow_run={"id": 63, "head_sha": itch["head_sha"]},
                        digest="sha256:" + hashlib.sha256(itch_zip).hexdigest(), size_in_bytes=len(itch_zip))
        entries = base_scope["entries"] + [{"run": {key: itch[key] for key in custody.RUN_FIELDS},
                                           "artifact": {key: artifact[key] for key in custody.ARTIFACT_FIELDS}}]
        api, store = Mock(), StoreFixture()
        responses = {"actions/artifacts/62/zip": safari_zip, "actions/artifacts/64/zip": itch_zip,
                     "actions/runs/42/attempts/1": {"id": 42, "head_sha": "b" * 40, "conclusion": "success",
                      "created_at": "2026-12-02T00:00:00Z", "updated_at": "2026-12-02T00:02:00Z"}}
        api.read.side_effect = lambda path, **kwargs: responses[path]
        api.pages.return_value = []
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.object(custody, "datetime") as clock,
            patch.object(custody, "authorize", return_value="e" * 64),
            patch.object(custody, "tag_object", return_value=COMMON["tag_object"]),
            patch("release.desktop_retention_evidence.authorize_signature", return_value="e" * 64),
            patch.object(summary, "exact_job", return_value="success"),
            patch.object(custody, "github_publication_review", return_value=REVIEW),
        ):
            clock.now.return_value = custody.timestamp("2026-12-02T00:01:00Z")
            captured = custody.capture(api, store, dict(base_scope, entries=entries), APPROVAL, REVIEW)
            pointer = {"id": captured["receipt_escrow"]["id"], "digest": captured["receipt_digest"],
                       "bytes": captured["receipt_bytes"]}
            scope = custody.reconciliation_scope({"evidence_receipt": pointer}, DESTINATION, COMMON, "web-itch", 52, 63)
            clock.now.return_value = custody.timestamp("2026-12-10T00:01:00Z")
            reader = custody.open_catalog(api, store, scope, APPROVAL)
            folder = Path(scratch)
            self.assertIsNone(reader.retained_report(safari, NAME, folder / "safari"))
            restored = summary.report_artifact(reader, itch, artifact["name"], folder / "itch")
            self.assertEqual((restored / "receipt.json").read_bytes(), body)
            for changed in ({"original_publication_run": 61}, {"qualification_run": 53}):
                with self.subTest(change=changed), self.assertRaisesRegex(ValueError, "selected original itch"):
                    custody.open_catalog(api, store, scope | changed, APPROVAL)

    def test_plan_accepts_only_original_receipts_from_approved_workflows(self):
        run, artifact, _, scope, _ = fixture()
        api = Mock()
        paths = {"actions/runs/61/attempts/1": run, "actions/workflows/github-release.yml": {
            "path": run["path"], "id": run["workflow_id"],
        }}
        api.read.side_effect = paths.__getitem__
        api.pages.return_value = [artifact]
        with patch.object(custody, "release_identity", return_value=(COMMON, custody.timestamp(run["created_at"]))):
            self.assertEqual(custody.capture_scope(api, {"evidence": [{"run_id": 61, "name": NAME}]},
                                                   DESTINATION, TAG, 51), scope)
            with self.assertRaisesRegex(ValueError, "workflow receipt name|Untrusted delivery receipt"):
                custody.capture_scope(api, {"evidence": [{"run_id": 61, "name": "little-leaf-public-desktop-input-61-1"}]},
                                      DESTINATION, TAG, 51)
            with self.assertRaisesRegex(ValueError, "Duplicate delivery receipt"):
                custody.capture_scope(api, {"evidence": [{"run_id": 61, "name": NAME}] * 2},
                                      DESTINATION, TAG, 51)

    def test_archived_receipt_reaches_existing_reader_after_expiry_without_substituting_an_older_attempt(self):
        run, artifact, payload, scope, report = fixture()
        api, store = Mock(), StoreFixture()
        api.read.return_value = payload
        old_time = custody.timestamp("2026-12-02T00:01:00Z")
        new_time = custody.timestamp("2026-12-10T00:01:00Z")
        with (
            patch.object(custody, "datetime") as clock,
            patch.object(custody, "authorize", return_value="e" * 64) as authorize,
            patch.object(custody, "tag_object", return_value=COMMON["tag_object"]),
            patch("release.desktop_retention_evidence.authorize_signature", return_value="e" * 64),
        ):
            clock.now.return_value = old_time
            captured = custody.capture(api, store, scope, APPROVAL, REVIEW)
            packet = captured["receipt"]["retained"][0]["pointer"]
            self.assertEqual(store.records[packet["id"]], payload)
            api.read.assert_called_once_with("actions/artifacts/62/zip", binary=True, artifact_bytes=len(payload))
            selected = {"id": captured["receipt_escrow"]["id"], "digest": captured["receipt_digest"],
                        "bytes": captured["receipt_bytes"]}
            clock.now.return_value = new_time
            with self.assertRaisesRegex(ValueError, "expired before custody copy"):
                custody.capture(api, store, scope, APPROVAL, REVIEW)
            api.read.assert_called_once()
            api.read.reset_mock()
            api.read.side_effect = {"actions/runs/42/attempts/1": {"id": 42, "head_sha": "b" * 40,
                                    "status": "completed", "conclusion": "success",
                                    "created_at": "2026-12-02T00:00:00Z", "updated_at": "2026-12-02T00:02:00Z"}}.__getitem__
            api.pages.return_value = []
            read_scope = custody.summary_scope({"evidence_receipt": selected}, DESTINATION, COMMON)
            with (
                tempfile.TemporaryDirectory() as scratch,
                patch.object(summary, "exact_job", return_value="success"),
                patch.object(custody, "github_publication_review", return_value=REVIEW),
            ):
                folder = Path(scratch)
                with self.assertRaisesRegex(ValueError, "another approved release"):
                    custody.open_catalog(api, store, read_scope | {"release": COMMON | {"tag": "v0.1.12"}}, APPROVAL)
                reader = custody.open_catalog(api, store, read_scope, APPROVAL)
                restored = summary.report_artifact(reader, run, NAME, folder / "archived")
                self.assertEqual(summary.load_json(restored / "safari-acceptance.json"), report)
                self.assertIsNone(summary.report_artifact(reader, dict(run, id=63),
                                                          "little-leaf-safari-acceptance-63-1", folder / "missing"))
                api.pages.return_value = [dict(artifact, id=99)]
                with self.assertRaisesRegex(ValueError, "conflicting receipt archive"):
                    summary.report_artifact(reader, run, NAME, folder / "conflict")
            self.assertEqual(api.read.call_args.args[0], "actions/runs/42/attempts/1")
            self.assertTrue(any(call.kwargs.get("expected_scope") == read_scope for call in authorize.call_args_list))
