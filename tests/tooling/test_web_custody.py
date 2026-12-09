"""Verify byte-preserving Web recovery without a live storage or publishing credential."""

import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from zipfile import ZipFile

from release import web_custody as custody
from release import fixed_entry_evidence as fixed
from release import delivery_summary as summary
from release.firebase_release_gate import REPOSITORY
from release.release_authority import canonical

DESTINATION = "gcs.123456.5184000.example-custody"
TAG = "v0.1.11"
SOURCE = "a" * 40
COORDINATOR = "b" * 40
REVIEW = {"run_id": 42, "run_attempt": 1, "environment_id": 12, "reviewer_ids": [5]}
APPROVAL = (b"grant", b"signature")


def fixture():
    common = {"schema_version": 3, "release_tag": TAG, "common_run_id": 51,
              "source_commit": SOURCE, "source_tree": "c" * 40,
              "release_plan": {"tag_object": "d" * 40}}
    manifest = {"common_tag_reuse": {"common": common}}
    raw_manifest = canonical(manifest)
    data = io.BytesIO()
    with ZipFile(data, "w") as archive:
        archive.writestr("firebase-variant-manifest.json", raw_manifest)
        archive.writestr("public/index.html", b"original public entry")
        archive.writestr("itch-wrapper/index.html", b"original itch wrapper")
    payload = data.getvalue()
    artifact = {"id": 23, "name": f"little-leaf-firebase-{SOURCE}-1", "size_in_bytes": len(payload),
                "digest": "sha256:" + custody.sha_bytes(payload), "expired": False,
                "workflow_run": {"id": 52, "head_sha": COORDINATOR},
                "created_at": "2026-11-09T00:00:00Z", "expires_at": "2026-12-09T18:00:00Z"}
    scope = custody.selection_scope({"qualification_run": 52}, DESTINATION, TAG, 51)
    op = dict(scope, operation=custody.CAPTURE, schema=custody.SCHEMA, artifact=artifact,
              coordinator_commit=COORDINATOR, tag_object=common["release_plan"]["tag_object"],
              source_commit=SOURCE, source_tree=common["source_tree"], manifest_sha256=custody.sha_bytes(raw_manifest))
    return common, manifest, payload, scope, op


class StoreFixture:
    def __init__(self):
        self.records = {}
        self.reads = []

    def store_original(self, destination, digest, payload):
        assert destination == DESTINATION and digest == "sha256:" + custody.sha_bytes(payload)
        locator = f"gcs.{digest[7:]}.1"
        self.records[locator] = payload
        return {"id": locator, "retained_at": "2026-12-02T00:00:00Z"}

    def read_escrow(self, locator, digest, size):
        self.reads.append(locator)
        value = self.records[locator]
        assert size == len(value) and digest == "sha256:" + custody.sha_bytes(value)
        return value


class WebCustodyTests(unittest.TestCase):
    def test_archived_summary_requires_its_own_scope_and_preserves_the_qualification(self):
        common, manifest, payload, _, operation = fixture()
        pointer = {"id": f"gcs.{'1' * 64}.4", "digest": "sha256:" + "1" * 64, "bytes": 234}
        bundle = {"qualification_run": 52, "common_receipt": pointer, "web_receipt": pointer,
                  "target": "web-itch"}
        scope = custody.report_scope(bundle, DESTINATION, TAG, 51)
        retry = custody.recovery_scope(bundle, DESTINATION, TAG, 51)
        self.assertNotIn("target", scope)
        self.assertEqual(retry["target"], "web-itch")
        self.assertNotEqual(retry["operation"], scope["operation"])
        artifact = operation["artifact"]
        origin = {"run": {"id": 52, "run_attempt": 1}, "artifact": artifact}
        receipt = {"qualification_artifact": artifact["id"], "qualification_attempt": 1,
                   "manifest_sha256": operation["manifest_sha256"]}

        def restore(*args):
            selected, _, _, folder = args[2:]
            self.assertEqual(selected, scope)
            custody.extract_tree(payload, artifact["digest"], folder, firebase_packet=True)
            return manifest, origin, receipt

        with (
            tempfile.TemporaryDirectory() as scratch,
            patch.dict(custody.os.environ, {"CUSTODY_DESTINATION": DESTINATION, "CUSTODY_ACCESS_TOKEN": "test"}),
            patch("release.cloud_storage_recovery.bundle_approval", return_value=APPROVAL) as signed,
            patch.object(custody, "restore", side_effect=restore),
        ):
            packet, qualified, evidence = summary.archived_web_selection(Mock(), bundle, common, Path(scratch) / "restored")
            self.assertEqual(packet.origin, origin)
            self.assertEqual(evidence, receipt)
            self.assertEqual(qualified["qualification_digest"], artifact["digest"])
            self.assertEqual([call.args[1] for call in signed.call_args_list], ["web_summary", "common"])

    def test_itch_fixed_entry_can_validate_the_retained_variant_without_redownloading_it(self):
        common, manifest, _, _, operation = fixture()
        common.update(version=TAG[1:], common_attempt=1, web_manifest_sha256="7" * 64)
        manifest["common_tag_reuse"].update(common_origin={"artifact": {"digest": "sha256:" + "8" * 64}},
                                           same_page={"embedded_sha256": {"index.html": "5" * 64}})
        raw = canonical(manifest)
        recovered = {"run": {"id": 52, "run_attempt": 1}, "artifact": operation["artifact"],
                     "retained_web_recovery": {"status": "original-web-packet-restored",
                                               "scope": {"target": "web-itch"},
                                               "manifest_sha256": custody.sha_bytes(raw)}}
        with (
            tempfile.TemporaryDirectory() as scratch,
            patch("release.common_firebase.require_origin") as require_origin,
            patch.object(fixed, "consume_qualified") as original,
        ):
            folder = Path(scratch)
            (folder / "firebase-variant-manifest.json").write_bytes(raw)
            identity, hashes = fixed._qualified_entry(Mock(), 52, folder, retained_origin=recovered)
            require_origin.assert_called_with(folder, manifest, recovered)
            original.assert_not_called()
            self.assertEqual(identity["variant_artifact"], operation["artifact"]["id"])
            self.assertEqual(hashes, {"index.html": "5" * 64})
            with self.assertRaisesRegex(ValueError, "exact itch recovery selection"):
                fixed._qualified_entry(Mock(), 53, folder, retained_origin=recovered)

    def test_provider_cannot_use_another_targets_signed_recovery(self):
        api = Mock()
        scope = {"target": "web-itch", "qualification_run": 52}
        values = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_RUN_ATTEMPT": "1",
                  "GITHUB_WORKFLOW_REF": f"{REPOSITORY}/{custody.FIREBASE_PUBLICATION_WORKFLOW}@refs/heads/main",
                  "GITHUB_RUN_ID": "41", "GITHUB_SHA": COORDINATOR, "CUSTODY_DESTINATION": DESTINATION}
        with (
            patch.dict(custody.os.environ, values, clear=True),
            patch.object(custody, "github_publication_review", return_value=REVIEW) as review,
            patch.object(custody, "custody_inputs", return_value={}),
            patch.object(custody, "recovery_scope", return_value=scope),
            patch.object(custody, "CloudStorageCustody") as store,
        ):
            with self.assertRaisesRegex(ValueError, "another provider or qualification"):
                custody.restore_for_provider(api, "web-firebase", 52, Path("unused"))
            with self.assertRaisesRegex(ValueError, "selected provider"):
                custody.restore_for_provider(api, "web-itch", 52, Path("unused"))
            store.assert_not_called()
            review.assert_called_once_with(api, 41, COORDINATOR, workflow=custody.FIREBASE_PUBLICATION_WORKFLOW)

    def test_plan_captures_the_unchanged_exact_qualification(self):
        common, manifest, payload, scope, operation = fixture()

        def consume(api, run, path, *, original):
            self.assertEqual(run, 52)
            path.mkdir()
            (path / "firebase-variant-manifest.json").write_bytes(canonical(manifest))
            original(payload)
            return manifest, {"run": {"head_sha": COORDINATOR, "run_attempt": 1}, "artifact": operation["artifact"]}

        with tempfile.TemporaryDirectory() as scratch, patch.object(custody, "consume_qualified", side_effect=consume):
            selected, raw = custody.plan_capture(Mock(), scope, Path(scratch) / "packet")
        self.assertEqual(selected, operation)
        self.assertEqual(raw, payload)

    def test_retained_readback_restores_only_original_bytes_after_actions_expiry(self):
        common, manifest, payload, capture_scope, operation = fixture()
        old_time = custody.timestamp("2026-12-02T00:01:00Z")
        new_time = custody.timestamp("2026-12-10T00:01:00Z")
        store, api = StoreFixture(), Mock()
        approve = Mock(return_value="e" * 64)
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            with (
                patch.object(custody, "plan_capture", return_value=(operation, payload)),
                patch.object(custody, "tag_object", return_value=operation["tag_object"]),
                patch.object(custody, "datetime") as clock,
                patch.object(custody, "authorize", approve),
                patch("release.desktop_retention_evidence.authorize_signature", return_value="e" * 64),
            ):
                clock.now.return_value = old_time
                captured = custody.capture(api, store, capture_scope, root / "source", APPROVAL, REVIEW)
                original = captured["receipt"]["packet"]
                self.assertEqual(store.records[original["id"]], payload)
                self.assertEqual(len(store.reads), 2)
                with self.assertRaisesRegex(ValueError, "expired or tag changed"):
                    clock.now.return_value = new_time
                    custody.capture(api, store, capture_scope, root / "source", APPROVAL, REVIEW)
            web_receipt = {"id": captured["receipt_escrow"]["id"], "bytes": captured["receipt_bytes"],
                           "digest": captured["receipt_digest"]}
            scope = custody.recovery_scope({"qualification_run": 52, "target": "web-itch", "web_receipt": web_receipt,
                                            "common_receipt": web_receipt}, DESTINATION, TAG, 51)
            capture_run = {"id": 42, "head_sha": COORDINATOR, "status": "completed", "conclusion": "success",
                           "created_at": "2026-12-02T00:00:00Z", "updated_at": "2026-12-02T00:02:00Z"}
            supplier_run = {"id": 52, "head_sha": COORDINATOR, "run_attempt": 1}
            api.read.side_effect = {"actions/runs/42/attempts/1": capture_run,
                                    "actions/runs/52/attempts/1": supplier_run}.__getitem__
            with (
                patch.object(custody, "authorize", approve),
                patch.object(custody, "datetime") as clock,
                patch("release.desktop_retention_evidence.github_publication_review", return_value=REVIEW),
                patch("release.desktop_retention_evidence.authorize_signature", return_value="e" * 64),
                patch("release.delivery_summary.exact_job", return_value="success"),
                patch.object(custody, "read_common_selection", return_value={"common": common}),
                patch.object(custody, "authenticate_packet", return_value={"common_authenticated": True}) as auth,
            ):
                clock.now.return_value = new_time
                recovered, _, result = custody.restore(api, store, scope, APPROVAL, APPROVAL, root / "restored")
                self.assertEqual(recovered, manifest)
                self.assertEqual(result["scope"]["target"], "web-itch")
                self.assertEqual(result["packet"], original)
                self.assertEqual((result["qualification_artifact"], result["qualification_attempt"]), (23, 1))
                self.assertEqual((root / "restored/itch-wrapper/index.html").read_bytes(), b"original itch wrapper")
                self.assertEqual((root / "restored/public/index.html").read_bytes(), b"original public entry")
                self.assertEqual(auth.call_args.kwargs["retained_common"], {"common": common})
                with self.assertRaisesRegex(ValueError, "another recovery scope"):
                    custody.restore(api, store, dict(scope, tag="v0.1.12"), APPROVAL, APPROVAL, root / "wrong")
                with patch.object(store, "read_escrow", side_effect=[store.records[web_receipt["id"]],
                                                                   b"!" + payload[1:]]):
                    with self.assertRaisesRegex(ValueError, "Artifact ZIP digest mismatch"):
                        custody.restore(api, store, scope, APPROVAL, APPROVAL, root / "changed")
            self.assertEqual(set(call.args[0] for call in api.read.call_args_list),
                             {"actions/runs/42/attempts/1", "actions/runs/52/attempts/1"})
