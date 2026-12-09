"""Offline delivery-summary adapter tests; never call a writer or live provider."""

import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from release import common_tag
from release import delivery_summary as summary
from release.deploy_firebase_hosting import record_digest
from release.desktop_archive import MACOS_DEVELOPER_ID
from release.unified_plan import REQUIRED, TARGETS
from release.verify_web_destination import (FIREBASE, ITCH, firebase_reconciliation_status, itch_reconciliation,
                                            provider_revision, reconcile_firebase, reconcile_itch)

SOURCE = "a" * 40
TREE = "b" * 40
TAG = "v0.1.11"
MANIFEST = "c" * 64


def common():
    return {
        "release_tag": TAG, "source_commit": SOURCE, "source_tree": TREE, "common_run_id": 30,
        "release_plan": {"release_tag": TAG, "tag_object": "f" * 40, "source_commit": SOURCE,
                         "source_tree": TREE, "required_targets": list(REQUIRED), "channel": "stable",
                         "toolchain_sha256": "b" * 64, "desktop": {
                             "run_id": 106, "attempt": 1, "archives": {
                                 target: {"artifact_id": number, "artifact_digest": "sha256:" + "d" * 64}
                                 for number, target in enumerate(TARGETS, 101)}}},
    }


QUALIFIED = {"qualification_run": 19, "qualification_attempt": 1,
             "qualification_artifact": 20, "qualification_digest": "sha256:" + "d" * 64,
             "manifest_sha256": MANIFEST}


class DeliverySummaryCliTests(unittest.TestCase):
    def test_readback_selects_the_original_firebase_packet_even_when_the_public_baseline_is_unknown(self):
        from release import common_firebase

        release = dict(common(), schema_version=3)
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            output = root / "packet"
            github_output = root / "github-output"
            argv = ["common_firebase", "--run", "19", "--output", str(output), "--packet-for-readback"]
            env = {"GH_TOKEN": "fixture", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_OUTPUT": str(github_output)}

            def consume(api, run_id, variant):
                self.assertEqual(run_id, 19)
                (variant / "evidence").mkdir(parents=True)
                (variant / "public").mkdir()
                (variant / "evidence/common-tag-reuse.json").write_text(json.dumps({"common": release}))
                (variant / "public/hosting-release.json").write_text(json.dumps({"tag": TAG}))
                manifest = {"source_commit": SOURCE}
                (variant / "firebase-variant-manifest.json").write_text(json.dumps(manifest))
                return manifest, {"run": {"run_attempt": 1}, "artifact": {"id": 20}}

            with (
                patch.object(sys, "argv", argv),
                patch.dict(os.environ, env, clear=True),
                patch.object(common_firebase, "GitHub", return_value=Mock()),
                patch.object(common_firebase, "consume_qualified", side_effect=consume),
                patch.object(common_firebase, "current_marker", side_effect=AssertionError("live marker has drifted")),
            ):
                common_firebase.main()
            self.assertIn("unified=true", github_output.read_text())
            self.assertEqual(json.loads((output / "status.json").read_text())["status"], "firebase-readback-selected")
            self.assertNotIn("live_baseline", json.loads((output / "origin.json").read_text()))

    def test_archived_summary_prepares_retained_web_once_and_preserves_partial_evidence(self):
        from tests.tooling.test_safari_acceptance import common as release_fixture

        release = release_fixture()
        selection = {"common": release, "common_origin": {"run": {"created_at": "2026-12-09T00:00:00Z"}}}
        packet = object()
        proof = {"status": "original-web-packet-restored"}

        def provider(_api, target, *_):
            if target == "web-firebase":
                return ({"status": "failed-or-unconfirmed", "workflow_conclusion": "failure",
                         "publication_run": 81, "publication_attempt": 1}, True)
            return ({"status": "accepted-processing", "publication_status": "accepted-processing",
                     "scoped_approval_verified": True, "publication_run": 82, "publication_attempt": 1}, True)

        with tempfile.TemporaryDirectory() as scratch:
            report, evidence = Path(scratch) / "summary.md", Path(scratch) / "evidence.json"
            command = ["delivery_summary.py", "--run", "30", "--refresh", "--archived-tag", TAG,
                       "--current-evidence", str(evidence)]
            with (
                patch.dict(os.environ, {"GH_TOKEN": "test", "GITHUB_STEP_SUMMARY": str(report)}, clear=True),
                patch.object(sys, "argv", command),
                patch("qualification.reuse_main_ci.GitHub", return_value=Mock()),
                patch("release.cloud_storage_recovery.custody_inputs", return_value={"web_receipt": "approved fixture"}),
                patch("release.safari_acceptance.summarize", return_value={}),
                patch.object(summary, "archived_selection", return_value=selection),
                patch.object(summary, "archived_web_selection", return_value=(packet, QUALIFIED, proof)) as archived,
                patch.object(summary, "qualification", side_effect=AssertionError("Actions qualification expired")),
                patch.object(summary, "protected_desktop_receipts", return_value={}),
                patch.object(summary, "observe_current_desktop", return_value={}),
                patch.object(summary, "provider_evidence", side_effect=provider) as history,
                patch.object(summary, "observe_current_web", return_value={}) as live,
            ):
                with self.assertRaisesRegex(ValueError, "release plan is incomplete"):
                    summary.main()
            archived.assert_called_once()
            self.assertEqual({call.args[1] for call in history.call_args_list}, {"web-firebase", "web-itch"})
            self.assertIs(live.call_args.kwargs["retained_packet"], packet)
            self.assertIn("Delivery incomplete", report.read_text())
            raw = json.loads(evidence.read_text())
            self.assertEqual(raw["web_packet_custody"], proof)
            self.assertEqual(set(raw["targets"]), set(REQUIRED))
            firebase = raw["targets"]["web-firebase"]
            self.assertTrue(firebase["workflow_failed"])
            self.assertFalse(firebase["scoped_approval_verified"])
            self.assertFalse(firebase["upload_confirmed"])
            self.assertFalse(firebase["public_readback_verified"])
            self.assertTrue(firebase["workflow_url"].endswith("/81/attempts/1"))
            itch = raw["targets"]["web-itch"]
            self.assertTrue(itch["scoped_approval_verified"])
            self.assertTrue(itch["upload_confirmed"])
            self.assertTrue(itch["processing"])
            self.assertFalse(itch["runtime_accepted"])
            self.assertIn("Latest workflow ended with `failure`", report.read_text())

            with (
                patch.dict(os.environ, {"GH_TOKEN": "test", "GITHUB_STEP_SUMMARY": str(report)}, clear=True),
                patch.object(sys, "argv", command),
                patch("qualification.reuse_main_ci.GitHub"),
                patch("release.cloud_storage_recovery.custody_inputs", return_value={}),
                patch("release.safari_acceptance.summarize", return_value={}),
                patch.object(summary, "archived_selection", return_value=selection),
                patch.object(summary, "qualification", return_value=None),
                patch.object(summary, "protected_desktop_receipts", return_value={}),
                patch.object(summary, "observe_current_desktop", return_value={}),
                patch.object(summary, "render", return_value=("All delivery gates passed.\n", True)),
                self.assertRaisesRegex(ValueError, "release plan is incomplete"),
            ):
                summary.main()
            raw = json.loads(evidence.read_text())
            self.assertFalse(raw["complete"])
            self.assertFalse(raw["original_package_custody_verified"])
            self.assertIn("Original package custody still requires readback", report.read_text())

    def invoke_summary(self, receipt, *, unified_receipt=False):
        run = receipt["common_run_id"]
        selection = {"common": receipt, "common_origin": {"run": {"created_at": "2026-12-09T00:00:00Z"}}}

        def reject_operation(*_args, **_kwargs):
            self.fail("This report must not access a provider or desktop artifact")

        def historical_provider(_api, target, *_args):
            provider = summary.PROVIDERS[target]
            return ({
                **summary.identity(receipt), **QUALIFIED, "target": target, "status": "verified",
                "url": provider.url, "publication_run": 62, "publication_attempt": 1,
                "publication_status": "completed" if target == "web-itch" else "deployed",
            }, True)

        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "summary.md"
            env = {"GH_TOKEN": "synthetic-unused", "COMMON_CONCLUSION": "success",
                   "GITHUB_RUN_ID": "81", "GITHUB_RUN_ATTEMPT": "1",
                   "GITHUB_STEP_SUMMARY": str(report)}
            with (
                patch.dict(os.environ, env, clear=True),
                patch.object(sys, "argv", ["delivery_summary.py", "--run", str(run)]),
                patch("qualification.reuse_main_ci.GitHub", return_value=object()),
                patch.object(summary, "consume", return_value=selection) as consume,
                patch.object(summary, "desktop_proof",
                             side_effect=(lambda *_args: {}) if unified_receipt else reject_operation),
                patch.object(summary, "observe_current_desktop",
                             side_effect=(lambda *_args, **_kwargs: {}) if unified_receipt else reject_operation),
                patch.object(summary, "qualification",
                             side_effect=(lambda *_args: QUALIFIED) if unified_receipt else reject_operation),
                patch.object(summary, "provider_evidence",
                             side_effect=historical_provider if unified_receipt else reject_operation),
                patch.object(summary.time, "monotonic", return_value=0),
                patch.object(summary.time, "sleep", side_effect=reject_operation),
            ):
                with self.assertRaisesRegex(ValueError, "release plan is incomplete"):
                    summary.main()
                self.assertEqual(consume.call_args.args[1], run)
            return report.read_text(encoding="utf-8") if report.is_file() else ""

    def test_legacy_receipt_never_succeeds_as_a_unified_report(self):
        for schema, tag in ((1, TAG), (2, TAG), (2, "v0.1.11-pre.aaaaaaaa")):
            with self.subTest(schema=schema, tag=tag):
                receipt = {
                    "schema_version": schema, "status": common_tag.STATUS,
                    "repository": common_tag.REPOSITORY, "workflow": common_tag.WORKFLOW,
                    "release_tag": tag, "version": tag[1:], "source_commit": SOURCE,
                    "source_tree": TREE, "common_run_id": 30, "common_attempt": 1,
                    "tag_creation_event": True, "platform_publication_required": False,
                    "release_order": {"kind": "main-first-parent", "repository": common_tag.REPOSITORY,
                                      "anchor": "e" * 40, "sequence": 7, "chain_sha256": "f" * 64},
                    "qualification": {
                        "schema_version": 1, "repository": common_tag.REPOSITORY,
                        "workflow": common_tag.WORKFLOW, "qualification_run_id": 10,
                        "qualification_attempt": 1, "artifact_id": 20, "artifact_digest": "sha256:" + "d" * 64,
                        "qualified_manifest_sha256": "f" * 64, "source_commit": SOURCE, "source_tree": TREE,
                        "version": tag[1:], "tag": tag, "mandatory_gate_success": True,
                        "packed_startup": "passed", "qualified_payload_unchanged": True,
                    },
                    "web_manifest_sha256": "1" * 64, "packed_startup_log_sha256": "2" * 64,
                }
                if schema == 2:
                    receipt["release_plan"] = common_tag.release_plan(receipt)
                rendered = self.invoke_summary(receipt)
                self.assertIn(f"Delivery for {tag}", rendered)
                self.assertIn("legacy Web-only", rendered)
                self.assertIn("Release readiness and current delivery are unverified", rendered)
                self.assertIn("Latest was not assessed", rendered)
                self.assertNotIn("https://", rendered)

    def test_invalid_schema_cannot_be_reported_as_legacy_or_unified(self):
        for schema in (True, "2", 3.0, 4, None):
            with self.subTest(schema=schema):
                self.assertEqual(self.invoke_summary(dict(common(), schema_version=schema)), "")

    def test_exact_v3_receipts_still_render_historical_only(self):
        rendered = self.invoke_summary(dict(common(), schema_version=3), unified_receipt=True)
        self.assertEqual(rendered.count("[Historical endpoint]"), 2)
        self.assertEqual(rendered.count("| unverified |"), 5)
        self.assertIn("public qualification pending", rendered)

    def test_archived_summary_requires_exact_read_grant_before_fetching_custody(self):
        received = {"common": common()}
        pointer = {"id": f"gcs.{'3' * 64}.45", "digest": f"sha256:{'3' * 64}", "bytes": 160}
        bundle = {"common_receipt": pointer}
        env = {"CUSTODY_DESTINATION": "gcs.123.2678400.approved-custody", "CUSTODY_ACCESS_TOKEN": "test"}
        approvals = {"summary": (b"summary", b"signature"), "common": (b"common", b"signature"),
                     "acceptance": (b"acceptance", b"signature")}
        api = Mock()
        with patch.dict(os.environ, env), \
                patch("release.cloud_storage_custody.protected_custody_review", return_value={"run_id": 81}), \
                patch("release.cloud_storage_recovery.custody_inputs", return_value=bundle), \
                patch("release.cloud_storage_recovery.bundle_approval", side_effect=lambda _, stage: approvals[stage]), \
                patch("release.cloud_storage_custody.CloudStorageCustody") as store, \
                patch("release.cloud_storage_recovery.read_common_selection", return_value=received) as read, \
                patch("release.release_authority.authorize") as authorize:
            authorize.side_effect = ValueError("Unauthorized archive report")
            with self.assertRaisesRegex(ValueError, "Unauthorized archive report"):
                summary.archived_selection(api, 30, TAG)
            store.assert_not_called()
            read.assert_not_called()
            authorize.side_effect = None
            self.assertIs(summary.archived_selection(api, 30, TAG), received)
            scope = authorize.call_args.kwargs["expected_scope"]
            self.assertEqual(scope["operation"], "read-archived-desktop-delivery-summary")
            self.assertEqual(scope["common_receipt"], pointer)
            self.assertEqual(read.call_args.args, (api, store.return_value, scope, approvals["common"]))
            self.assertIs(summary.archived_selection(api, 30, TAG, desktop_target="linux-x64"), received)
            download_scope = authorize.call_args.kwargs["expected_scope"]
            self.assertEqual(download_scope["operation"], "read-archived-desktop-download-acceptance")
            self.assertEqual(download_scope["target"], "linux-x64")
            self.assertEqual(authorize.call_args.args, approvals["acceptance"])
            read.return_value = {"common": dict(common(), common_run_id=31)}
            with self.assertRaisesRegex(ValueError, "differs from the approved report"):
                summary.archived_selection(api, 30, TAG)


class DeliverySummaryEvidenceTests(unittest.TestCase):
    def firebase_pending(self):
        site = "sites/little-leaf-41e5d/"
        config = {"headers": []}
        files = {"/index.html": "a" * 64}
        receipt = dict(summary.identity(common()), **{key: value for key, value in QUALIFIED.items()
                                                      if key != "manifest_sha256"},
                       variant_manifest_sha256=QUALIFIED["manifest_sha256"], hosting_url=FIREBASE,
                       status="release-outcome-pending", publication_approval_sha256="e" * 64,
                       previous_hosting_release=site + "releases/previous",
                       previous_hosting_version=site + "versions/previous",
                       hosting_version=site + "versions/candidate",
                       candidate_hosting_config_sha256=record_digest(config), candidate_files_sha256=record_digest(files))
        return receipt, {"release": site + "releases/current", "version": receipt["hosting_version"]}, config, files

    def test_firebase_reconciliation_distinguishes_exact_candidate_conflicts_and_rollback(self):
        receipt, head, _, _ = self.firebase_pending()
        previous = {"release": receipt["previous_hosting_release"], "version": receipt["previous_hosting_version"]}
        self.assertEqual(firebase_reconciliation_status(receipt, head), "awaiting-public-bytes")
        self.assertEqual(firebase_reconciliation_status(receipt, previous), "original-hosting-baseline-current")
        changed = dict(head, release=receipt["previous_hosting_release"])
        self.assertEqual(firebase_reconciliation_status(dict(receipt, hosting_release=head["release"]), changed),
                         "hosting-release-changed-or-conflicting")
        self.assertEqual(firebase_reconciliation_status(dict(receipt, status="finalized-not-released"), head),
                         "original-hosting-write-unconfirmed")
        self.assertEqual(firebase_reconciliation_status(dict(receipt, rollback_status="restore-response-unconfirmed"), head),
                         "hosting-restore-outcome-unconfirmed")
        restored = dict(previous, release=head["release"])
        confirmed = dict(receipt, status="restored-after-smoke-failure", rollback_status="previous-version-restored",
                         rollback_release=restored["release"])
        self.assertEqual(firebase_reconciliation_status(confirmed, restored), "original-hosting-baseline-restored")
        unconfirmed = dict(receipt, rollback_status="restore-response-unconfirmed")
        self.assertEqual(firebase_reconciliation_status(unconfirmed, restored), "original-hosting-baseline-reselected")
        prepared = dict(receipt, rollback_status="restore-outcome-pending", rollback_release=restored["release"])
        self.assertEqual(firebase_reconciliation_status(prepared, restored), "original-hosting-baseline-restored")

    def test_firebase_rechecks_reselected_baseline_after_a_lost_restore_response(self):
        from release.deploy_firebase_hosting import record_digest

        receipt, head, config, files = self.firebase_pending()
        marker = {"source_commit": "a" * 40}
        restored = dict(head, version=receipt["previous_hosting_version"])
        receipt.update(rollback_status="restore-response-unconfirmed",
                       preserved_hosting_config_sha256=record_digest(config), previous_files_sha256=record_digest(files),
                       previous_live_marker_sha256=record_digest(marker))
        hosting, still_latest, candidate = Mock(), Mock(), Mock()
        hosting.request.return_value = {"name": restored["version"], "status": "FINALIZED", "config": config}
        report = dict(summary.identity(common()), **QUALIFIED)
        with (
            patch("release.verify_web_destination.original_publication_receipt", return_value=(receipt, still_latest)),
            patch("release.deploy_firebase_hosting.release_head", return_value=restored),
            patch("release.deploy_firebase_hosting.active_files", return_value=files),
            patch("release.common_firebase.current_marker", return_value=marker) as read_marker,
        ):
            reconcile_firebase(Mock(), 62, report, common(), Path("fixture"), hosting=hosting, observe_public=candidate)
            self.assertEqual(report["status"], "original-hosting-baseline-reselected")
            self.assertEqual(report["baseline_provider_revision"], restored)
            self.assertNotIn("provider_revision", report)
            targets = {}
            summary.render(common(), {}, {"web-firebase": report}, QUALIFIED, target_report=targets)
            self.assertEqual(targets["web-firebase"]["baseline_provider_revision"], restored)
            self.assertFalse(targets["web-firebase"]["public_readback_verified"])
            self.assertTrue(all(args.args[0] == "GET" for args in hosting.request.call_args_list))
            candidate.assert_not_called()
            still_latest.assert_called_once()
            read_marker.return_value = {"source_commit": "b" * 40}
            changed = dict(summary.identity(common()), **QUALIFIED)
            with self.assertRaisesRegex(ValueError, "baseline marker differs"):
                reconcile_firebase(Mock(), 62, changed, common(), Path("fixture"), hosting=hosting, observe_public=candidate)
            self.assertNotIn("baseline_provider_revision", changed)
            read_marker.return_value = marker
            still_latest.side_effect = ValueError("A newer request superseded the rollback receipt")
            with self.assertRaisesRegex(ValueError, "superseded"):
                reconcile_firebase(Mock(), 62, changed, common(), Path("fixture"), hosting=hosting, observe_public=candidate)
            self.assertNotIn("baseline_provider_revision", changed)

    def test_firebase_readback_verifies_the_prepared_version_without_claiming_the_lost_response(self):
        receipt, head, config, files = self.firebase_pending()
        report = dict(summary.identity(common()), **QUALIFIED)
        api, hosting, still_latest, public = Mock(), Mock(), Mock(), Mock(return_value={"served_assets_sha256": "a" * 64})
        hosting.request.return_value = {"name": head["version"], "status": "FINALIZED", "config": config}
        with (
            patch("release.verify_web_destination.original_publication_receipt", return_value=(receipt, still_latest)),
            patch("release.deploy_firebase_hosting.release_head", return_value=head) as read_head,
            patch("release.deploy_firebase_hosting.active_files", return_value=files) as read_files,
        ):
            reconcile_firebase(api, 62, report, common(), Path("fixture"), hosting=hosting, observe_public=public)
            self.assertEqual(report["status"], "verified")
            self.assertFalse(report["original_release_id_confirmed"])
            self.assertEqual(report["provider_revision"], head)
            still_latest.assert_called_once()
            self.assertTrue(all(args.args[0] == "GET" for args in hosting.request.call_args_list))
            read_files.return_value = {}
            with self.assertRaisesRegex(ValueError, "inventory or configuration differs"):
                reconcile_firebase(api, 62, dict(summary.identity(common()), **QUALIFIED), common(),
                                   Path("fixture"), hosting=hosting, observe_public=public)
            public.assert_called_once()
            read_files.return_value = files
            read_head.side_effect = [head, head, dict(head, release=receipt["previous_hosting_release"])]
            changed = dict(summary.identity(common()), **QUALIFIED)
            with self.assertRaisesRegex(ValueError, "Current Firebase release differs"):
                reconcile_firebase(api, 62, changed, common(), Path("fixture"), hosting=hosting, observe_public=public)
            self.assertNotIn("url", changed)

    def test_firebase_reads_the_original_prepared_version_when_the_live_baseline_did_not_switch(self):
        from release.deploy_firebase_hosting import HostingHTTPError

        receipt, _, config, files = self.firebase_pending()
        head = {"release": receipt["previous_hosting_release"], "version": receipt["previous_hosting_version"]}
        marker = {"source_commit": "a" * 40}
        receipt.update(status="staging", preserved_hosting_config_sha256=record_digest(config),
                       previous_files_sha256=record_digest(files), previous_live_marker_sha256=record_digest(marker))
        candidate_id = receipt["hosting_version"]
        hosting, current, public = Mock(), Mock(), Mock()
        with (
            patch("release.verify_web_destination.original_publication_receipt", return_value=(receipt, current)),
            patch("release.deploy_firebase_hosting.release_head", return_value=head),
            patch("release.deploy_firebase_hosting.active_files") as read_files,
            patch("release.common_firebase.current_marker", return_value=marker),
        ):
            def check(provider_status, expected, *, candidate_files=files, error=None):
                def version(method, path):
                    self.assertEqual(method, "GET")
                    if path == head["version"]:
                        return {"name": path, "status": "FINALIZED", "config": config}
                    self.assertEqual(path, candidate_id)
                    if error is not None:
                        raise error
                    return {"name": path, "status": provider_status, "config": config}

                hosting.request.side_effect = version
                read_files.side_effect = lambda api, name: files if name == head["version"] else candidate_files
                report = dict(summary.identity(common()), **QUALIFIED)
                reconcile_firebase(Mock(), 62, report, common(), Path("fixture"), hosting=hosting, observe_public=public)
                self.assertEqual(report["status"], "original-hosting-baseline-current")
                self.assertEqual(report["prepared_hosting_status"], expected)
                self.assertNotIn("provider_revision", report)
                targets = {}
                summary.render(common(), {}, {"web-firebase": report}, QUALIFIED, target_report=targets)
                self.assertEqual(targets["web-firebase"]["prepared_hosting_status"], expected)
                self.assertFalse(targets["web-firebase"]["public_readback_verified"])

            check("FINALIZED", "finalized-exact")
            check("FINALIZED", "finalized-conflict", candidate_files={"/index.html": "b" * 64})
            check("CREATED", "incomplete")
            check(None, "unavailable", error=HostingHTTPError(404))
            with self.assertRaises(HostingHTTPError):
                check(None, "unavailable", error=HostingHTTPError(403))
            receipt.pop("hosting_version")
            receipt["status"] = "version-create-outcome-pending"
            hosting.request.reset_mock()
            check(None, "creation-unconfirmed")
            hosting.request.assert_called_once_with("GET", head["version"])
            self.assertEqual(current.call_count, 5)
            public.assert_not_called()

    def test_summary_uses_only_a_reconciled_firebase_revision_bound_to_the_exact_original_receipt(self):
        receipt, revision, _, _ = self.firebase_pending()
        review = {"run_id": 63}
        run = {"id": 63, "status": "completed", "head_sha": SOURCE, "path": ".github/workflows/deploy-firebase.yml"}
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            original = root / "deployment.json"
            original.write_text(json.dumps(receipt))
            evidence = dict(summary.identity(common()), **QUALIFIED, target="web-firebase", status="verified", url=FIREBASE,
                            publication_run=63, publication_attempt=1, original_publication_run=62,
                            original_receipt_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                            mutation_performed=False, reconciliation_review=review,
                            original_release_id_confirmed=False, provider_revision=revision)
            proof = root / "verification.json"
            proof.write_text(json.dumps(evidence))
            with (
                patch.object(summary, "exact_run", return_value=run),
                patch.object(summary, "exact_job", return_value="success"),
                patch.object(summary, "report_artifact", return_value=root),
                patch.object(summary, "github_publication_review", return_value=review),
            ):
                result = summary.reconciled_firebase_evidence(Mock(), common(), QUALIFIED, 62, original, receipt,
                                                            "cutoff", root)
                self.assertEqual(result["publication_status"], "reconciled-current")
                self.assertEqual(result["current_readback_basis"]["candidate_files_sha256"],
                                 receipt["candidate_files_sha256"])
                proof.write_text(json.dumps(dict(evidence, original_receipt_sha256="f" * 64)))
                with self.assertRaisesRegex(ValueError, "different attempt or receipt"):
                    summary.reconciled_firebase_evidence(Mock(), common(), QUALIFIED, 62, original, receipt, "cutoff", root)
                baseline = {"release": receipt["previous_hosting_release"], "version": receipt["previous_hosting_version"]}
                staged = {"version": receipt["hosting_version"], "provider_status": "FINALIZED",
                          "config_sha256": receipt["candidate_hosting_config_sha256"],
                          "files_sha256": receipt["candidate_files_sha256"]}
                reconciled = dict(evidence, status="original-hosting-baseline-current", baseline_provider_revision=baseline,
                                  baseline_marker_sha256=None, prepared_hosting_version=staged,
                                  prepared_hosting_status="finalized-exact")
                proof.write_text(json.dumps(reconciled))
                self.assertEqual(summary.reconciled_firebase_evidence(
                    Mock(), common(), QUALIFIED, 62, original, receipt, "cutoff", root
                )["publication_status"], "unconfirmed")
                staged["files_sha256"] = "f" * 64
                proof.write_text(json.dumps(reconciled))
                with self.assertRaisesRegex(ValueError, "differs from the original Hosting attempt"):
                    summary.reconciled_firebase_evidence(Mock(), common(), QUALIFIED, 62, original, receipt, "cutoff", root)

    def test_reconciliation_cli_passes_the_scoped_archive_reader_to_existing_verifier(self):
        from release import verify_web_destination as verification

        release = dict(common(), schema_version=3, version=TAG[1:])
        reader, pointer = object(), {"id": "catalog-fixture"}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "variant" / "evidence"
            evidence.mkdir(parents=True)
            (evidence / "common-tag-reuse.json").write_text(json.dumps({"common": release}))
            (root / "variant" / "firebase-variant-manifest.json").write_text("{}")
            origin = {"common_authenticated": True, "run": {"id": 19, "run_attempt": 1},
                      "artifact": {"id": 20, "digest": QUALIFIED["qualification_digest"]}}
            (root / "origin.json").write_text(json.dumps(origin))
            output = root / "result.json"
            argv = ["verify_web_destination", "--target", "web-itch", "--packet", str(root),
                    "--reconcile-itch-run", "62", "--output", str(output)]
            env = {"GH_TOKEN": "fixture", "GITHUB_RUN_ID": "63", "GITHUB_RUN_ATTEMPT": "1",
                   "GITHUB_SHA": SOURCE, "EVIDENCE_CUSTODY_INPUTS": "approved fixture"}
            review = {"run_id": 63}
            with (
                patch.object(sys, "argv", argv),
                patch.dict(os.environ, env, clear=True),
                patch("qualification.reuse_main_ci.GitHub", return_value=Mock()) as github,
                patch("release.release_authority.github_publication_review", return_value=review) as reviewed,
                patch("release.delivery_evidence_custody.archived_reconciliation_api",
                      return_value=(reader, pointer)) as archived,
                patch.object(verification, "reconcile_itch") as reconcile,
            ):
                verification.main()
            archived.assert_called_once_with(github.return_value, summary.identity(release), "web-itch", 19, 62)
            reviewed.assert_called_once_with(github.return_value, 63, SOURCE, workflow=".github/workflows/release-itch.yml")
            self.assertIs(reconcile.call_args.args[0], reader)
            report = json.loads(output.read_text())
            self.assertEqual(report["archived_original_receipt_catalog"], pointer)
            self.assertEqual(report["reconciliation_review"], review)

    def test_live_itch_readback_refuses_a_new_build_or_changed_public_assets(self):
        from release.verify_web_destination import revisit_public

        revision = {"build_id": 125, "upload_id": 89, "version": TAG[1:]}
        public = {"selected_entry": "selected-fixture", "fixed_entry": "fixed-fixture", "served_assets_sha256": "a" * 64}
        previous = dict(public, current_readback_basis={}, provider_revision=revision)

        def status(build):
            return {"target": "siowyiyou/little-leaf", "channels": [{"name": "html5", "uploadId": 89,
                    "head": {"id": build, "userVersion": TAG[1:], "state": "completed"}}]}

        entries = Mock(return_value=public)
        read_channel = Mock(side_effect=[status(125), status(125)])
        observed = revisit_public("web-itch", previous, Path("fixture"), common(), itch_status=read_channel,
                                  entries=entries)
        self.assertEqual(observed["provider_revision"], revision)
        with self.assertRaisesRegex(ValueError, "not the completed current selection"):
            revisit_public("web-itch", previous, Path("fixture"), common(), entries=entries,
                           itch_status=Mock(side_effect=[status(125), status(126)]))
        with self.assertRaisesRegex(ValueError, "effective headers differ"):
            revisit_public("web-itch", previous, Path("fixture"), common(), itch_status=lambda: status(125),
                           entries=Mock(return_value=dict(public, served_assets_sha256="c" * 64)))

    def test_live_web_refresh_reuses_one_packet_and_invalidates_only_the_drifting_target(self):
        from tests.tooling.test_safari_acceptance import common as release_fixture, publication

        release = release_fixture()
        raw = b'{"fixture":true}\n'
        qualified = dict(QUALIFIED, manifest_sha256=hashlib.sha256(raw).hexdigest())
        web = {target: dict(publication(target), **qualified, current_readback_basis={}) for target in summary.PROVIDERS}

        def consume(api, run_id, root):
            self.assertEqual(run_id, QUALIFIED["qualification_run"])
            root.mkdir(parents=True)
            (root / "firebase-variant-manifest.json").write_bytes(raw)
            return ({"common_tag_reuse": {"common": release}},
                    {"run": {"id": 19, "run_attempt": 1}, "artifact": {"id": 20, "digest": qualified["qualification_digest"]}})

        def readback(target, previous, *_args, **_kwargs):
            return {key: previous[key] for key in ("selected_entry", "fixed_entry", "served_assets_sha256",
                                                    "served_assets", "provider_revision")}

        def final(target, previous, **_kwargs):
            if target == "web-itch":
                raise ValueError("fixture: the itch build moved")
            return previous["provider_revision"]

        with (
            tempfile.TemporaryDirectory() as folder,
            patch("release.common_firebase.consume_qualified", side_effect=consume) as packet,
            patch("release.verify_web_destination.revisit_public", side_effect=readback),
            patch("release.verify_web_destination.revisit_provider", side_effect=final),
        ):
            live = summary.observe_current_web(Mock(), release, qualified, web, Path(folder), hosting=Mock(),
                                               itch_status=Mock())
        packet.assert_called_once()
        self.assertEqual(set(live), {"web-firebase"})
        self.assertEqual(live["web-firebase"]["status"], "current-verified")

    def test_current_web_refresh_uses_verified_custody_without_an_actions_artifact(self):
        from tests.tooling.test_safari_acceptance import common as release_fixture, publication

        release = release_fixture()
        raw = b'{"fixture":true}\n'
        qualified = dict(QUALIFIED, manifest_sha256=hashlib.sha256(raw).hexdigest())
        history = dict(publication("web-itch"), **qualified, current_readback_basis={})
        public = {key: history[key] for key in ("selected_entry", "fixed_entry", "served_assets",
                                                "served_assets_sha256", "provider_revision")}
        api = Mock()
        with (
            tempfile.TemporaryDirectory() as folder,
            patch("release.common_firebase.consume_qualified", side_effect=AssertionError("Actions ZIP expired")),
            patch("release.verify_web_destination.revisit_public", return_value=public) as reread,
            patch("release.verify_web_destination.revisit_provider", return_value=history["provider_revision"]),
        ):
            path = Path(folder)
            (path / "firebase-variant-manifest.json").write_bytes(raw)
            manifest = {"common_tag_reuse": {"common": release}}
            origin = {"run": {"id": 19, "run_attempt": 1}, "artifact": {"id": 20, "digest": qualified["qualification_digest"]}}
            packet = summary.WebPacket(path, manifest, origin)
            observed = summary.observe_current_web(api, release, qualified, {"web-itch": history},
                                                   path / "fresh", itch_status=Mock(), retained_packet=packet)
            self.assertEqual(observed["web-itch"]["status"], "current-verified")
            self.assertEqual(reread.call_args.args[2], packet.path)
            wrong = dict(qualified, manifest_sha256="0" * 64)
            with self.assertRaisesRegex(ValueError, "original qualified packet"):
                summary.observe_current_web(api, release, wrong, {"web-itch": history | wrong}, path / "fresh",
                                            itch_status=Mock(), retained_packet=packet)

    def test_final_readback_withholds_current_status_when_newer_write_is_queued(self):
        api = Mock()
        web = {
            "web-firebase": {"publication_run": 74, "original_publication_run": 70},
            "web-itch": {"publication_run": 71},
        }
        current = {target: {"publication_run": item["publication_run"], "publication_attempt": 1}
                   for target, item in web.items()}
        cutoff = "2026-12-01T00:00:00Z"
        completed = [{"id": 70, "run_attempt": 1, "status": "completed"},
                     {"id": 71, "run_attempt": 1, "status": "completed"}]
        with patch.object(summary, "exact_run", side_effect=completed) as lookup:
            verified = summary.recheck_web_publications(api, QUALIFIED, web, current, cutoff)
            self.assertEqual(verified["web-firebase"], dict(current["web-firebase"], original_publication_run=70))
            self.assertEqual(verified["web-itch"], dict(current["web-itch"], original_publication_run=71))
            self.assertEqual(lookup.call_args_list[0].args,
                             (api, "deploy-firebase.yml", "Firebase unified-firebase-write from selection 19", cutoff))
            self.assertEqual(lookup.call_args_list[1].args,
                             (api, "release-itch.yml", "Unified itch write for qualification 19", cutoff))
            self.assertTrue(all(call.kwargs == {"event": "workflow_dispatch", "latest": True}
                                for call in lookup.call_args_list))
            lookup.side_effect = [dict(completed[0], id=75, status="queued"), completed[1]]
            self.assertEqual(summary.recheck_web_publications(api, QUALIFIED, web, current, cutoff),
                             {"web-itch": verified["web-itch"]})
            self.assertEqual(web["web-firebase"]["publication_run"], 74)
            self.assertEqual(set(current), {"web-firebase", "web-itch"})

    def test_public_readback_requires_active_provider_identity(self):
        host = Mock()
        release = "sites/little-leaf-41e5d/releases/matching"
        version = "sites/little-leaf-41e5d/versions/matching"
        config = {"headers": []}
        files = {"/index.html": "a" * 64}
        receipt = {"hosting_release": release, "hosting_version": version,
                   "candidate_hosting_config_sha256": record_digest(config),
                   "candidate_files_sha256": record_digest(files)}
        host.request.return_value = {"name": version, "status": "FINALIZED", "config": config}
        with patch("release.deploy_firebase_hosting.release_head", return_value={"release": release, "version": version}), \
                patch("release.deploy_firebase_hosting.active_files", return_value=files) as active:
            self.assertEqual(provider_revision("web-firebase", receipt, hosting=host),
                             {"release": release, "version": version})
            active.return_value = {}
            with self.assertRaisesRegex(ValueError, "inventory or configuration differs"):
                provider_revision("web-firebase", receipt, hosting=host)
        status = {"target": "siowyiyou/little-leaf", "channels": [{"name": "html5", "uploadId": 89,
                   "head": {"id": 125, "userVersion": TAG[1:], "state": "completed"}}]}
        itch = {"state": "accepted-processing", "itch_build_id": 125, "version": TAG[1:],
                "expected_itch": {"upload_id": 89}}
        self.assertEqual(provider_revision("web-itch", itch, itch_status=lambda: status),
                         {"build_id": 125, "upload_id": 89, "version": TAG[1:]})
        status["channels"][0]["head"]["id"] = 126
        with self.assertRaisesRegex(ValueError, "not the completed current selection"):
            provider_revision("web-itch", itch, itch_status=lambda: status)

    def evidence(self, target, *, publisher="success", deployment=None, selection=None,
                 itch=None, observation=None, include_readback=True):
        release = common()
        expected = FIREBASE if target == "web-firebase" else ITCH
        row = dict(summary.identity(release), **QUALIFIED, target=target, publication_run=62,
                   publication_attempt=1, status="verified", url=expected)
        row.update(observation or {})
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def put(path, value):
                if value is not None:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(json.dumps(value))

            def artifact(api, run, name, output):
                if name == "little-leaf-firebase-publication-62-1":
                    if include_readback:
                        put(output / "firebase-receipt/verification.json", row)
                    put(output / "firebase-receipt/deployment.json", deployment)
                    put(output / "common-firebase/status.json", selection)
                elif name == "little-leaf-itch-verification-62-1":
                    if include_readback:
                        put(output / "verification.json", row)
                elif name == f"little-leaf-itch-publication-{SOURCE}-1":
                    if itch is not None:
                        put(output / "receipt.json", dict(
                            tag=TAG, source_commit=SOURCE, common_qualification=release,
                            target="siowyiyou/little-leaf:html5", workflow_run="62", workflow_attempt="1",
                            firebase_variant_manifest_sha256=MANIFEST,
                            same_page_staging_origin={"run_id": 19, "attempt": 1, "artifact_id": 20,
                                                      "artifact_digest": QUALIFIED["qualification_digest"]},
                            **itch))
                else:
                    self.fail("Unexpected synthetic artifact: " + name)
                return output if output.is_dir() else None

            with patch.object(summary, "protected_web_evidence", return_value=None), \
                    patch.object(summary, "exact_run", return_value={"id": 62}), \
                    patch.object(summary, "exact_job", return_value=publisher), \
                    patch.object(summary, "report_artifact", side_effect=artifact):
                return summary.provider_evidence(None, target, release, QUALIFIED, "fixture", root)

    def real_deployment(self, **overrides):
        return dict({"source_commit": SOURCE, "source_tree": TREE, "variant_manifest_sha256": MANIFEST,
                     "hosting_url": FIREBASE,
                     "live_marker": {"tag": TAG, "source_commit": SOURCE, "source_tree": TREE},
                     "status": "published-pending-hosted-acceptance",
                     "hosting_release": "sites/little-leaf-41e5d/releases/test"}, **overrides)

    def real_selection(self, **overrides):
        return dict({"status": "already-current", "source_commit": SOURCE,
                     "variant_manifest_sha256": MANIFEST, "mutation_performed": False,
                     "hosted_acceptance": False}, **overrides)

    def test_firebase_matching_readback_without_publication_is_observation_only(self):
        for baseline in (None, self.real_selection(status="forward-qualified"),
                         self.real_selection(mutation_performed=True)):
            with self.subTest(baseline=baseline):
                row, done = self.evidence("web-firebase", selection=baseline)
                self.assertTrue(done)
                self.assertEqual(row["status"], "public-readback-observed-publication-unconfirmed")
                self.assertEqual(row["publication_status"], "unconfirmed")

    def test_firebase_good_deployment_requires_verified_readback(self):
        row, _ = self.evidence("web-firebase", deployment=self.real_deployment(), include_readback=False)
        self.assertEqual(row["status"], "uploaded-awaiting-verification")
        row, _ = self.evidence("web-firebase", deployment=self.real_deployment())
        self.assertEqual((row["status"], row["publication_status"]), ("verified", "deployed"))

    def test_firebase_attested_noop_is_verified_but_not_deployed(self):
        row, _ = self.evidence("web-firebase", selection=self.real_selection())
        self.assertEqual((row["status"], row["publication_status"]), ("verified", "already-current"))
        rendered, complete = summary.render(common(), {}, {"web-firebase": row}, QUALIFIED)
        self.assertFalse(complete)
        self.assertIn("already current (no write)", rendered)

    def test_firebase_smoke_failure_and_failed_or_cancelled_jobs_cannot_be_green(self):
        for kwargs in (
            {"deployment": self.real_deployment(status="published-pending-smoke")},
            {"deployment": self.real_deployment(status="smoke-failed-inspection-required")},
            {"deployment": self.real_deployment(hosting_release="unexpected-site/release")},
            {"deployment": self.real_deployment(), "publisher": "failure"},
            {"selection": self.real_selection(), "publisher": "cancelled"},
        ):
            with self.subTest(**kwargs):
                row, _ = self.evidence("web-firebase", **kwargs)
                self.assertEqual(row["status"], "public-readback-observed-publication-unconfirmed")

    def test_wrong_publication_and_readback_identity_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "Firebase deployment"):
            self.evidence("web-firebase", deployment=self.real_deployment(variant_manifest_sha256="5" * 64))
        for field, wrong in (("publication_attempt", 2), ("qualification_artifact", 999),
                             ("qualification_digest", "sha256:" + "f" * 64),
                             ("source_tree", "d" * 40), ("target", "web-itch")):
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, "Public readback"):
                    self.evidence("web-firebase", deployment=self.real_deployment(), observation={field: wrong})

    def test_itch_acceptance_processing_never_means_completed(self):
        row, _ = self.evidence("web-itch", itch={"state": "accepted-processing"}, include_readback=False)
        self.assertEqual(row["status"], "accepted-processing")
        row, _ = self.evidence("web-itch", itch={"state": "accepted-processing"})
        self.assertEqual(row["status"], "accepted-processing-public-readback-observed")
        self.assertEqual(row["publication_status"], "accepted-processing")
        rendered, complete = summary.render(common(), {}, {"web-itch": row}, QUALIFIED)
        self.assertFalse(complete)
        self.assertIn("do not upload again", rendered)
        self.assertNotIn("verify_only=false", rendered)
        row, _ = self.evidence("web-itch", itch={"state": "completed"})
        self.assertEqual((row["status"], row["publication_status"]), ("verified", "completed"))

    def test_itch_cannot_be_verified_without_exact_publisher(self):
        row, _ = self.evidence("web-itch")
        self.assertEqual(row["status"], "public-readback-observed-publication-unconfirmed")

    def test_protected_provider_acceptance_is_bound_and_remains_historical(self):
        release = common()
        source_identity = summary.identity(release)
        review = {"run_id": 62, "run_attempt": 1, "environment_id": 8, "reviewer_ids": [10]}
        ref = {"publication_run": 62, "publication_attempt": 1}
        firebase = dict(self.real_deployment(), **{
            **{key: val for key, val in QUALIFIED.items() if key != "manifest_sha256"},
            **{key: val for key, val in source_identity.items() if key not in ("source_commit", "source_tree")},
            "hosting_version": "sites/little-leaf-41e5d/versions/test",
        })
        itch = {"target": "siowyiyou/little-leaf:html5", "tag": TAG, "source_commit": SOURCE,
                "state": "accepted-processing", "itch_build_id": 125, "expected_itch": {"upload_id": 89},
                "fixed_entry_observation": dict(source_identity, variant_run=19, variant_attempt=1,
                    variant_artifact=20, variant_artifact_digest=QUALIFIED["qualification_digest"],
                    variant_manifest_sha256=MANIFEST)}
        for target, publication in (("web-firebase", firebase), ("web-itch", itch)):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                prefix = root if target == "web-itch" else root / "firebase-receipt"
                prefix.mkdir(exist_ok=True)
                receipt = prefix / ("receipt.json" if target == "web-itch" else "deployment.json")
                evidence = prefix / "verification.json"
                provider = summary.PROVIDERS[target]
                workflow = ".github/workflows/" + provider.workflow
                run = {"id": 62, "head_sha": SOURCE, "path": workflow, "status": "completed"}
                receipt.write_text(json.dumps(dict(publication, protected_review=review,
                                                   publication_approval_sha256="a" * 64)))
                revision = ({"build_id": 125, "upload_id": 89, "version": TAG[1:]} if target == "web-itch" else
                            {"release": firebase["hosting_release"], "version": firebase["hosting_version"]})
                verified = dict(source_identity, **QUALIFIED, **ref, status="verified", target=target, url=provider.url,
                                provider_revision=revision)
                evidence.write_text(json.dumps(verified))
                with patch.object(summary, "exact_run", return_value=run) as lookup, \
                        patch.object(summary, "exact_job", return_value="success"), \
                        patch.object(summary, "report_artifact", return_value=root), \
                        patch.object(summary, "reconciled_itch_evidence", return_value=None), \
                        patch.object(summary, "github_publication_review", return_value=review):
                    row, _ = summary.provider_evidence(None, target, release, QUALIFIED, "fixture", root)
                    self.assertEqual(lookup.call_args.kwargs, {"event": "workflow_dispatch", "latest": True})
                    self.assertEqual(row["status"], "accepted-processing" if target == "web-itch" else "verified")
                    rendered, complete = summary.render(release, {}, {target: row}, QUALIFIED)
                    self.assertFalse(complete)
                    self.assertIn("| unverified |", rendered)
                    self.assertIn("/actions/runs/62/attempts/1", rendered)
                    evidence.write_text(json.dumps(dict(verified, publication_run=61)))
                    with self.assertRaisesRegex(ValueError, "another qualification or request"):
                        summary.provider_evidence(None, target, release, QUALIFIED, "fixture", root)
                    receipt.write_text(json.dumps(dict(publication, protected_review=dict(review, reviewer_ids=[11]))))
                    with self.assertRaisesRegex(ValueError, "matching protected review"):
                        summary.provider_evidence(None, target, release, QUALIFIED, "fixture", root)

    def test_itch_reconciliation_distinguishes_pending_unknown_and_replaced_upload(self):
        baseline = {"id": 101, "userVersion": "0.1.10d", "state": "completed"}
        original = {"expected_itch": {"upload_id": 89, "head": baseline}, "itch_build_id": 125}
        selected = {"id": 125, "userVersion": TAG[1:], "state": "completed"}
        channel = {"name": "html5", "uploadId": 89, "head": baseline}
        status = {"target": "siowyiyou/little-leaf", "channels": [channel]}

        def observe(receipt=original):
            return itch_reconciliation(status, receipt, TAG[1:])

        self.assertEqual(observe()["status"], "original-baseline-still-current")
        channel["pending"] = dict(selected, state="processing")
        self.assertEqual(observe()["status"], "accepted-processing")
        channel.update(pending=None, head=selected)
        self.assertEqual(observe()["status"], "awaiting-public-bytes")
        self.assertTrue(observe()["original_build_id_confirmed"])
        self.assertFalse(observe({"expected_itch": original["expected_itch"]})["original_build_id_confirmed"])
        receipt = {"state": "upload-outcome-unconfirmed", "expected_itch": original["expected_itch"]}
        latest_request = Mock()
        public = {"selected_entry": "fixture-public-entry", "served_assets_sha256": "c" * 64}
        report = {}
        with (
            patch("release.verify_web_destination.original_publication_receipt", return_value=(receipt, latest_request)),
            patch.object(summary, "require_itch_receipt"),
        ):
            reconcile_itch(Mock(), 62, report, dict(common(), version=TAG[1:]), Path("fixture"),
                           itch_status=lambda: status, observe_public=Mock(return_value=public))
        self.assertEqual(report["status"], "verified")
        self.assertFalse(report["original_build_id_confirmed"])
        self.assertEqual(report["provider_revision"]["build_id"], 125)
        latest_request.assert_called_once()
        channel["head"] = dict(selected, id=126)
        self.assertEqual(observe()["status"], "channel-changed-or-conflicting")
        channel["uploadId"] = 90
        self.assertEqual(observe()["status"], "upload-slot-changed")

    def test_reconciliation_links_exact_original_receipt_and_cannot_attribute_unknown_build(self):
        release = dict(common(), schema_version=3, version=TAG[1:])
        revision = {"build_id": 125, "upload_id": 89, "version": TAG[1:]}
        publication = {"itch_build_id": 125, "expected_itch": {"upload_id": 89}}
        review = {"run_id": 77}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            receipt = root / "original.json"
            receipt.write_text(json.dumps(publication))
            proof = dict(summary.identity(release), **QUALIFIED, target="web-itch", publication_run=77,
                         publication_attempt=1, original_publication_run=62, mutation_performed=False,
                         original_receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
                         provider_revision=revision, status="verified", url=ITCH, original_build_id_confirmed=True,
                         reconciliation_review=review)
            run = {"id": 77, "status": "completed", "head_sha": SOURCE, "path": ".github/workflows/release-itch.yml"}
            with patch.object(summary, "exact_run", return_value=run), \
                    patch.object(summary, "exact_job", return_value="success"), \
                    patch.object(summary, "report_artifact", return_value=root), \
                    patch.object(summary, "github_publication_review", return_value=review):
                report_path = root / "verification.json"
                report_path.write_text(json.dumps(proof))
                row = summary.reconciled_itch_evidence(None, release, QUALIFIED, 62, receipt, publication, "fixture", root)
                self.assertEqual(row["publication_status"], "completed")
                rendered, complete = summary.render(release, {}, {"web-itch": row}, QUALIFIED)
                self.assertIn("historical readback only", rendered)
                self.assertFalse(complete)
                with self.assertRaisesRegex(ValueError, "approved itch slot"):
                    summary.reconciled_itch_evidence(None, release, QUALIFIED, 62, receipt, {}, "fixture", root)
                with self.assertRaisesRegex(ValueError, "different attempt or receipt"):
                    summary.reconciled_itch_evidence(None, release, QUALIFIED, 63, receipt, publication, "fixture", root)
                unknown = {"state": "upload-outcome-unconfirmed", "expected_itch": {"upload_id": 89, "head": {"id": 124}}}
                receipt.write_text(json.dumps(unknown))
                fixed = FIREBASE + "itch/releases/" + TAG + "/" + SOURCE + "/"
                selected = "https://html-classic.itch.zone/html/123/index.html"
                assets = {fixed: {"fixture": True}, selected: {"fixture": True}}
                from release.release_authority import canonical
                proof.update(original_receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
                             original_build_id_confirmed=False, selected_entry=selected, fixed_entry=fixed,
                             served_assets=assets, served_assets_sha256=hashlib.sha256(canonical(assets)).hexdigest())
                report_path.write_text(json.dumps(proof))
                row = summary.reconciled_itch_evidence(None, release, QUALIFIED, 62, receipt, unknown, "fixture", root)
                self.assertTrue(summary.historical_web(release, QUALIFIED, "web-itch", row))
                self.assertEqual(row["publication_status"], "reconciled-unattributed")
                self.assertIs(row["original_build_id_confirmed"], False)
                states = {}
                summary.render(release, {}, {"web-itch": row}, QUALIFIED, target_report=states)
                self.assertFalse(states["web-itch"]["upload_confirmed"])
                self.assertFalse(states["web-itch"]["public_readback_verified"])
                from release.verify_web_destination import revisit_provider
                channel = {"name": "html5", "uploadId": 89,
                           "head": {"id": 125, "userVersion": TAG[1:], "state": "completed"}}
                provider = {"target": "siowyiyou/little-leaf", "channels": [channel]}
                self.assertEqual(revisit_provider("web-itch", row, itch_status=lambda: provider), revision)
                channel["head"]["id"] = 126
                with self.assertRaisesRegex(ValueError, "not the completed current selection"):
                    revisit_provider("web-itch", row, itch_status=lambda: provider)
                with self.assertRaisesRegex(ValueError, "unattributed"):
                    summary.reconciled_itch_evidence(None, release, QUALIFIED, 62, receipt,
                                                     dict(unknown, itch_build_id=126), "fixture", root)
                report_path.write_text(json.dumps(dict(proof, reconciliation_review={"run_id": 78})))
                with self.assertRaisesRegex(ValueError, "different attempt or receipt"):
                    summary.reconciled_itch_evidence(None, release, QUALIFIED, 62, receipt, unknown, "fixture", root)

    def test_reconciliation_does_not_record_bytes_after_the_channel_moves(self):
        release = dict(common(), version=TAG[1:])
        report = dict(summary.identity(release), **QUALIFIED)
        review = {"run_id": 62, "run_attempt": 1, "environment_id": 8, "reviewer_ids": [10]}
        workflow = ".github/workflows/release-itch.yml"
        api = Mock()
        api.read.return_value = {"path": workflow}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "receipt.json").write_text(json.dumps({"protected_review": review}))
            expected = {"status": "awaiting-public-bytes", "original_build_id_confirmed": True}
            run = {"id": 62, "head_sha": SOURCE, "path": workflow, "created_at": "2026-12-01T00:00:00Z"}
            with patch.object(summary, "authenticated_attempt", return_value=run), \
                    patch.object(summary, "exact_job", return_value="failure"), \
                    patch.object(summary, "exact_run", return_value=run), \
                    patch.object(summary, "report_artifact", return_value=root), \
                    patch.object(summary, "require_itch_receipt"), \
                    patch("release.release_authority.github_publication_review", return_value=review), \
                    patch("release.verify_web_destination.itch_reconciliation",
                          side_effect=[expected, {"status": "channel-changed-or-conflicting"}]):
                with self.assertRaisesRegex(ValueError, "selection changed"):
                    reconcile_itch(api, 62, report, release, root, itch_status=lambda: {},
                                   observe_public=lambda *args, **kwargs: {})
                self.assertFalse(report["mutation_performed"])
                self.assertNotIn("url", report)
                self.assertNotIn("provider_revision", report)

    def test_reconciliation_refuses_a_superseded_upload_before_contacting_the_provider(self):
        release = dict(common(), version=TAG[1:])
        run = {"id": 62, "head_sha": SOURCE, "path": ".github/workflows/release-itch.yml",
               "created_at": "2026-12-01T00:00:00Z"}
        api, itch = Mock(), Mock()
        api.read.return_value = {"path": run["path"]}
        with (
            patch.object(summary, "authenticated_attempt", return_value=run),
            patch.object(summary, "exact_job", return_value="success"),
            patch.object(summary, "exact_run", return_value=dict(run, id=63, status="in_progress")),
            patch.object(summary, "report_artifact") as receipt,
        ):
            with self.assertRaisesRegex(ValueError, "superseded this receipt"):
                reconcile_itch(api, 62, dict(summary.identity(release), **QUALIFIED), release, Path("unused"), itch_status=itch)
        receipt.assert_not_called()
        itch.assert_not_called()

    def test_reconciliation_withholds_verification_if_a_newer_write_starts_during_readback(self):
        release = dict(common(), version=TAG[1:])
        report = dict(summary.identity(release), **QUALIFIED)
        run = {"id": 62, "head_sha": SOURCE, "path": ".github/workflows/release-itch.yml",
               "created_at": "2026-12-01T00:00:00Z"}
        api = Mock()
        api.read.return_value = {"path": run["path"]}
        review = {"run_id": 62}
        outcome = {"status": "awaiting-public-bytes", "original_build_id_confirmed": True}
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "receipt.json").write_text(json.dumps({"protected_review": review}))
            with (
                patch.object(summary, "authenticated_attempt", return_value=run),
                patch.object(summary, "exact_job", return_value="success"),
                patch.object(summary, "exact_run", side_effect=[run, dict(run, id=63)]),
                patch.object(summary, "report_artifact", return_value=root),
                patch.object(summary, "require_itch_receipt"),
                patch("release.release_authority.github_publication_review", return_value=review),
                patch("release.verify_web_destination.itch_reconciliation", return_value=outcome),
            ):
                with self.assertRaisesRegex(ValueError, "superseded this receipt"):
                    reconcile_itch(api, 62, report, release, root, itch_status=Mock(), observe_public=Mock(return_value={}))
            self.assertFalse(report["mutation_performed"])
            self.assertNotIn("url", report)

    def test_latest_dispatch_does_not_fall_back_to_an_older_completed_attempt(self):
        api = Mock()
        key = "Unified itch write for qualification 19"
        path = ".github/workflows/release-itch.yml"
        workflow = {"state": "active", "path": path, "id": 4}
        older = {"id": 62, "display_title": key, "created_at": "2026-12-01T00:00:00Z", "status": "completed"}
        newer = dict(older, id=63, created_at="2026-12-01T00:01:00Z", status="in_progress")
        run = dict(newer, run_attempt=1, workflow_id=4, event="workflow_dispatch", path=path, head_branch="main",
                   repository={"full_name": summary.REPOSITORY}, head_repository={"full_name": summary.REPOSITORY})
        api.read.side_effect = [workflow, run]
        api.pages.return_value = [newer, older]
        self.assertEqual(summary.exact_run(api, "release-itch.yml", key, "2026-12-01T00:00:00Z",
                                           event="workflow_dispatch", latest=True), run)
        self.assertEqual(api.read.call_args.args, ("actions/runs/63/attempts/1",))
        with patch.object(summary, "exact_run", return_value=run), patch.object(summary, "exact_job") as job:
            outcome, done = summary.provider_evidence(api, "web-itch", common(), QUALIFIED, "fixture", Path("."))
            self.assertEqual(outcome["status"], "publication-in-progress")
            self.assertFalse(done)
            job.assert_not_called()
        row, _ = self.evidence("web-itch", itch={"state": "completed"}, publisher="cancelled")
        self.assertEqual(row["status"], "public-readback-observed-publication-unconfirmed")

    def test_prepared_hosting_retry_binds_the_newest_dispatch_and_its_immediate_predecessor(self):
        from release.verify_web_destination import original_publication_receipt

        api = Mock()
        path = ".github/workflows/deploy-firebase.yml"
        cutoff = "2026-12-01T00:00:00Z"
        older = {"id": 62, "path": path, "head_sha": SOURCE, "created_at": cutoff}
        running = dict(older, id=63, status="in_progress")
        review = {"run_id": 62}
        api.read.return_value = {"path": path}
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "firebase-receipt").mkdir()
            original = root / "firebase-receipt" / "deployment.json"
            original.write_text(json.dumps({"protected_review": review}))
            with (
                patch.object(summary, "authenticated_attempt", return_value=older),
                patch.object(summary, "exact_job", return_value="failure"),
                patch.object(summary, "exact_run", side_effect=[running, older, dict(running, id=64)]) as latest,
                patch.object(summary, "report_artifact", return_value=root),
                patch("release.release_authority.github_publication_review", return_value=review),
            ):
                report = dict(QUALIFIED)
                _, still_latest = original_publication_receipt(api, "web-firebase", 62, report, following_run=63)
                self.assertEqual(latest.call_args.kwargs["exclude_run"], 63)
                self.assertEqual(report["original_receipt_sha256"], hashlib.sha256(original.read_bytes()).hexdigest())
                with self.assertRaisesRegex(ValueError, "no longer the newest"):
                    still_latest()
                latest.side_effect = [running, dict(older, id=61)]
                with self.assertRaisesRegex(ValueError, "superseded this receipt"):
                    still_latest()


class HistoricalReconciliationTests(unittest.TestCase):
    def test_receipt_matching_requires_an_explicit_null_when_expected(self):
        self.assertFalse(summary.matches({}, {"provider_revision": None}))
        self.assertTrue(summary.matches({"provider_revision": None}, {"provider_revision": None}))
        self.assertFalse(summary.matches({"publication_attempt": True}, {"publication_attempt": 1}))

    def web_row(self, target, /, **overrides):
        return dict(dict(summary.identity(common()), **QUALIFIED, target=target, publication_run=62,
                         publication_attempt=1, status="verified", url=summary.PROVIDERS[target].url,
                         publication_status="completed" if target == "web-itch" else "deployed"), **overrides)

    def desktop_rows(self):
        release = common()
        base = f"https://github.com/{summary.REPOSITORY}/releases/download/{TAG}/"
        rows = {}
        for index, target in enumerate(TARGETS, 401):
            name = summary.asset_name(TAG, target)
            rows[target] = {"target": target, "name": name, "asset_id": index, "release_id": 11,
                            "status": "verified", "url": base + name, "sha256": "e" * 64, "bytes": 100,
                            "qualification": release["release_plan"]["desktop"]["archives"][target]}
        for index, name in enumerate((summary.MANIFEST, summary.CHECKSUMS), 500):
            rows[name] = {"name": name, "asset_id": index, "release_id": 11, "status": "verified",
                          "url": base + name, "sha256": "f" * 64, "bytes": 40}
        return rows

    def target_row(self, rendered, target):
        return next(row for row in rendered.splitlines() if row.startswith(f"| {target} |"))

    def test_current_desktop_observation_fences_latest_and_independent_target_drift(self):
        rows = self.desktop_rows()
        latest = {"tag_name": TAG, "id": 11, "draft": False, "prerelease": False}
        api = Mock()
        api.read.return_value = latest

        def inspect(_api, _selection, mode, targets, tag, _folder):
            target, = targets
            self.assertEqual((mode, tag), ("target-retry", TAG))
            if target == "linux-x64":
                raise ValueError("fixture: missing original")
            row = rows[target]
            return {"release_id": 11, "archives": [dict(row, action="verified-present", existing_asset_id=row["asset_id"])]}

        with patch.object(summary, "inspect_delivery", side_effect=inspect), \
                patch.object(summary, "locate", side_effect=lambda _, release, row, url: row["asset_id"] if row["target"] == "windows-x64" else None):
            current = summary.observe_current_desktop(api, {"common": common()}, Path("fixture"))
            self.assertEqual(list(current), ["windows-x64"])
            rendered, complete = summary.render(common(), rows, {}, QUALIFIED, current_desktop=current)
            self.assertFalse(complete)
            self.assertIn("Current bytes verified", self.target_row(rendered, "windows-x64"))
            self.assertIn("runtime pending", self.target_row(rendered, "windows-x64"))
            self.assertTrue(self.target_row(rendered, "linux-x64").endswith("| unverified |"))
            api.read.side_effect = [latest, dict(latest, tag_name="v0.1.12", id=12)]
            with self.assertRaisesRegex(ValueError, "not the requested tag"):
                summary.observe_current_desktop(api, {"common": common()}, Path("fixture"))

    def test_candidate_desktop_verification_does_not_require_latest(self):
        rows = self.desktop_rows()
        target = "windows-x64"
        row = rows[target]
        api = Mock()

        def inspect(_api, _selected, _mode, targets, _tag, _folder):
            if targets != (target,):
                raise ValueError("fixture: missing target")
            return {"release_id": 11, "archives": [dict(row, action="verified-present",
                                                       existing_asset_id=row["asset_id"])]}

        with (
            patch.object(summary, "destination", return_value=11),
            patch.object(summary, "current_github_release", side_effect=AssertionError("Latest is a different release")),
            patch.object(summary, "locate", return_value=row["asset_id"]),
            patch.object(summary, "inspect_delivery", side_effect=inspect),
        ):
            observed = summary.observe_current_desktop(api, {"common": common()}, Path("fixture"), candidate=True)
        self.assertEqual(set(observed), {target})
        states = {}
        report, complete = summary.render(common(), {}, {}, None, current_desktop=observed, pre_latest=True,
                                          target_report=states)
        self.assertIn("read back on candidate Release", self.target_row(report, target))
        self.assertEqual(states[target]["public_readback_scope"], "candidate")
        self.assertFalse(states[target]["runtime_accepted"])
        self.assertFalse(complete)

    def test_protected_desktop_receipt_supports_fresh_readback_without_the_supplier(self):
        target = "linux-x64"
        release = common()
        latest = {"tag_name": TAG, "id": 11, "draft": False, "prerelease": False}
        selected = {"common": release, "common_origin": {"run": {"id": 30, "run_attempt": 1},
                    "artifact": {"id": 99, "digest": "sha256:" + "c" * 64}}}
        review = {"run_id": 66, "run_attempt": 1, "environment_id": 9, "reviewer_ids": [13]}
        row = dict(self.desktop_rows()[target], action="uploaded", publication_approval_sha256="d" * 64,
                   tag=TAG, tag_object="f" * 40, source_commit=SOURCE, source_tree=TREE, protected_review=review,
                   common={"run": 30, "attempt": 1, "artifact_id": 99, "artifact_digest": "sha256:" + "c" * 64})
        api = Mock()
        api.read.return_value = {"path": ".github/workflows/github-release.yml", "state": "active"}
        attempt = {"id": 66, "status": "completed", "created_at": "2026-12-10T00:00:00Z",
                   "display_title": f"Desktop custody-publish {TAG} run 30 target {target} file none",
                   "head_sha": SOURCE, "path": ".github/workflows/github-release.yml"}
        api.pages.return_value = [attempt]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            receipt = folder / "capture.json"
            receipt.write_text(json.dumps(row))
            with patch.object(summary, "authenticated_attempt", return_value=attempt), \
                    patch.object(summary, "exact_job", return_value="success") as job, \
                    patch.object(summary, "report_artifact", return_value=folder) as artifact, \
                    patch.object(summary, "github_publication_review", return_value=review):
                reported = summary.protected_desktop_receipts(api, selected, "fixture", folder)
                self.assertEqual(reported[target]["publication_run"], 66)
                self.assertEqual(job.call_args.args[2], "desktop-custody-publish")
                self.assertEqual(artifact.call_args.args[2], "little-leaf-desktop-custody-publish-66-1")
                api.pages.return_value = [attempt, dict(attempt, id=67, status="in_progress",
                                                        created_at="2026-12-10T00:05:00Z")]
                self.assertEqual(summary.protected_desktop_receipts(api, selected, "fixture", folder), {})
                attempts = {}
                with patch.object(summary, "authenticated_attempt", return_value=api.pages.return_value[1]):
                    self.assertEqual(summary.protected_desktop_receipts(api, selected, "fixture", folder,
                                                                         attempts=attempts), {})
                self.assertEqual(attempts[target]["publication_run"], 67)
                self.assertEqual(attempts[target]["workflow_conclusion"], "in-progress")
                api.pages.return_value = [attempt]
                receipt.write_text(json.dumps(dict(row, source_tree="5" * 40)))
                self.assertEqual(summary.protected_desktop_receipts(api, selected, "fixture", folder), {})

                job.return_value = "failure"
                archive = self.desktop_rows()[target]
                journal = {
                    "status": "authorized-outcome-unconfirmed", "protected_review": review,
                    "publication_approval_sha256": "d" * 64,
                    "scope": summary.publication_scope(release["release_plan"], 11, archive, row["common"]),
                }
                (folder / "attachment-attempt.json").write_text(json.dumps(journal))
                observed = Mock(return_value=archive["sha256"])
                with patch.object(summary, "destination", return_value=11), patch.object(summary, "locate") as locate:
                    locate.return_value = archive["asset_id"]
                    uncertain = summary.protected_desktop_receipts(api, selected, "fixture", folder, readback=observed)
                    self.assertEqual(uncertain[target]["publication_run"], 66)
                    self.assertEqual(uncertain[target]["action"], "observed-after-uncertain-upload")
                    observed.assert_called_once_with(archive["url"], archive["bytes"])
                    locate.return_value = None
                    absent = summary.protected_desktop_receipts(api, selected, "fixture", folder, readback=observed)
                    self.assertEqual(absent[target]["status"], "authorized-outcome-unconfirmed")
                    self.assertIsNone(absent[target]["asset_id"])
                    locate.return_value = archive["asset_id"]
                    observed.return_value = "0" * 64
                    self.assertEqual(summary.protected_desktop_receipts(api, selected, "fixture", folder,
                                                                         readback=observed), {})
                    journal.update(status="uploaded-awaiting-verification", accepted_asset_id=archive["asset_id"])
                    (folder / "attachment-attempt.json").write_text(json.dumps(journal))
                    observed.side_effect = TimeoutError("public bytes unavailable")
                    waiting = summary.protected_desktop_receipts(api, selected, "fixture", folder, readback=observed)
                    self.assertEqual(waiting[target]["status"], "uploaded-awaiting-verification")
                    self.assertEqual(waiting[target]["accepted_asset_id"], archive["asset_id"])
                    states = {}
                    summary.render(release, waiting, {}, QUALIFIED, target_report=states)
                    self.assertTrue(states[target]["upload_confirmed"])
                    self.assertFalse(states[target]["public_readback_verified"])
                    locate.return_value = archive["asset_id"] + 1
                    self.assertEqual(summary.protected_desktop_receipts(api, selected, "fixture", folder,
                                                                         readback=observed), {})

            api.read.return_value = latest
            read = Mock(return_value=row["sha256"])
            with patch.object(summary, "inspect_delivery", side_effect=ValueError("original Actions artifact expired")) as inspect, \
                    patch.object(summary, "destination", return_value=11), \
                    patch.object(summary, "locate", return_value=row["asset_id"]):
                current = summary.observe_current_desktop(api, selected, folder, reported=reported, readback=read)
                self.assertEqual(list(current), [target])
                report, complete = summary.render(release, reported, {}, QUALIFIED, current_desktop=current)
                self.assertIn(f"Current SHA-256 `{row['sha256']}`", report)
                self.assertFalse(complete)
                read.assert_called_once_with(row["url"], row["bytes"])
                self.assertNotIn((target,), [call.args[3] for call in inspect.call_args_list])
                read.return_value = "0" * 64
                self.assertEqual(summary.observe_current_desktop(
                    api, selected, folder, reported=reported, readback=read), {})
                api.read.return_value = dict(latest, tag_name="v0.1.12")
                with self.assertRaisesRegex(ValueError, "not the requested tag"):
                    summary.observe_current_desktop(api, selected, folder, reported=reported, readback=read)

    def test_current_desktop_aggregates_are_checked_against_the_current_exact_downloads(self):
        release = common()
        plan = release["release_plan"]
        rows = {target: row for target, row in self.desktop_rows().items() if target in TARGETS}
        rows[summary.MACOS_TARGET].update(signing=MACOS_DEVELOPER_ID, notarization="accepted and stapled",
                                          local_gatekeeper="passed", developer_team_id="fixture",
                                          notary_submission_id="fixture", notary_submission_sha256="a" * 64,
                                          notary_log_sha256="b" * 64)
        expected = summary.manifest_files(plan, rows)
        current = {target: dict(row, action="verified-present", existing_asset_id=row["asset_id"],
                                publication_run=17) for target, row in rows.items()}

        def readback(url, size):
            name = url.rsplit("/", 1)[-1]
            self.assertEqual(size, len(expected[name]))
            return hashlib.sha256(expected[name]).hexdigest() if name == summary.MANIFEST else "0" * 64

        with patch.object(summary, "locate", return_value=501), patch.object(summary, "destination", return_value=11):
            aggregates = summary.observe_desktop_aggregates(Mock(), plan, 11, current, readback=readback)
        self.assertEqual(set(aggregates), {summary.MANIFEST})
        text, complete = summary.render(release, {}, {}, QUALIFIED, current_desktop={**current, **aggregates})
        self.assertIn("Current little-leaf-downloads.json download verified", text)
        self.assertNotIn("Current SHA256SUMS.txt download verified", text)
        self.assertFalse(complete)

    def test_only_distribution_qualified_macos_receipt_can_be_historical(self):
        mac = summary.MACOS_TARGET
        row = self.desktop_rows()[mac]
        row.update(signing=MACOS_DEVELOPER_ID, notarization="accepted and stapled",
                   local_gatekeeper="passed", developer_team_id="TEAM42", notary_submission_id="fixture-submission",
                   notary_submission_sha256="a" * 64, notary_log_sha256="b" * 64)
        rendered, complete = summary.render(common(), {mac: row}, {}, QUALIFIED)
        self.assertIn("[Historical endpoint]", self.target_row(rendered, mac))
        self.assertFalse(complete)
        row["local_gatekeeper"] = "not run"
        self.assertNotIn("[Historical endpoint]", self.target_row(summary.render(common(), {mac: row}, {}, QUALIFIED)[0], mac))

    def test_native_runtime_receipt_is_exact_and_does_not_complete_the_release(self):
        target = "linux-x64"
        release = common()
        asset = self.desktop_rows()[target]
        current = dict(asset, existing_asset_id=asset["asset_id"], action="verified-present")
        receipt = dict(summary.identity(release), schema="little-leaf-desktop-download-acceptance-v1",
                       status="runtime-accepted", profile="synthetic", startup="passed", cold_reopen=True,
                       rendered_frames=[2, 3], downloaded_gatekeeper="not-applicable",
                       runtime_attempt=1, runtime_run=88, asset=asset)
        review = {"run_id": 88, "run_attempt": 1, "environment_id": 8, "reviewer_ids": [13]}
        receipt["protected_review"] = review
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "runtime-acceptance.json").write_text(json.dumps(receipt))
            run = {"id": 88, "status": "completed", "head_sha": SOURCE, "path": ".github/workflows/github-release.yml"}
            with patch.object(summary, "exact_run", return_value=run), \
                    patch.object(summary, "exact_job", return_value="success"), \
                    patch.object(summary, "report_artifact", return_value=folder), \
                    patch.object(summary, "github_publication_review", return_value=review):
                observed = summary.protected_native_acceptance(None, release, {target: current}, "fixture", folder)
                self.assertEqual(observed, {target: receipt})
                changed = dict(current, existing_asset_id=asset["asset_id"] + 1)
                self.assertEqual(summary.protected_native_acceptance(None, release, {target: changed}, "fixture", folder), {})
        report, complete = summary.render(release, {target: asset}, {}, QUALIFIED,
                                          current_desktop={target: current}, desktop_runtime=observed)
        self.assertFalse(complete)
        self.assertIn("runtime accepted", self.target_row(report, target))
        self.assertIn("/actions/runs/88/attempts/1", report)
        self.assertIn("iPhone and iPad Safari acceptance", report)

    def test_even_all_exact_attempts_cannot_claim_current_delivery(self):
        web = {target: self.web_row(target, observed_generation=42, current_verified=True)
               for target in summary.PROVIDERS}
        rendered, complete = summary.render(common(), self.desktop_rows(), web, QUALIFIED)
        self.assertFalse(complete)
        self.assertIn("Delivery incomplete", rendered)
        self.assertNotIn("Historical little-leaf-downloads.json endpoint", rendered)
        self.assertNotIn("All required destinations verified", rendered)
        for target in REQUIRED:
            row = self.target_row(rendered, target)
            if target == summary.MACOS_TARGET:
                self.assertIn("| pending | yes |", row)
                self.assertNotIn("[Historical endpoint]", row)
                self.assertIn("Native QA only", rendered)
            else:
                self.assertIn("[Historical endpoint]", row)
            self.assertTrue(row.endswith("| unverified |"))

    def test_all_five_destinations_require_current_readback_and_accepted_runtime(self):
        from release import unified_latest as promotion
        from tests.tooling.test_safari_acceptance import common as release_fixture, physical, publication, safari

        release = release_fixture()
        web = {target: publication(target) for target in summary.PROVIDERS}
        live_web = {target: dict(row, status="current-verified", original_publication_run=row["publication_run"],
                                 current_readback_basis={})
                    for target, row in web.items()}
        sessions = {(target, device): {"scope": safari.expected_scope(release, QUALIFIED, web[target],
                                                                     physical(device, target=target)), "run": 71}
                    for target in web for device in safari.DEVICES}
        desktop = self.desktop_rows()
        desktop[summary.MACOS_TARGET].update(signing=MACOS_DEVELOPER_ID, notarization="accepted and stapled",
                                             local_gatekeeper="passed", developer_team_id="fixture",
                                             notary_submission_id="fixture", notary_submission_sha256="a" * 64,
                                             notary_log_sha256="b" * 64)
        current = {name: dict(row, existing_asset_id=row["asset_id"], action="verified-present")
                   for name, row in desktop.items()}
        native = {target: dict(summary.identity(release), schema="little-leaf-desktop-download-acceptance-v1",
                               status="runtime-accepted", profile="synthetic", startup="passed", cold_reopen=True,
                               rendered_frames=[2, 3], runtime_attempt=1, runtime_run=88, asset=desktop[target],
                               downloaded_gatekeeper="passed" if target == summary.MACOS_TARGET else "not-applicable")
                  for target in TARGETS}
        report, complete = summary.render(release, desktop, web, QUALIFIED, current_desktop=current,
                                          current_web=live_web, desktop_runtime=native, safari=sessions)
        self.assertTrue(complete)
        self.assertIn("All five destinations verified.", report)
        snapshot = {"destination": "example", "receipt": {"id": "common.1"}}
        retained = {target: {"archive": current[target]} for target in TARGETS}
        selection = {"common": release, "snapshot_custody": snapshot, "desktop_custody": retained}
        web_packet = {"status": "original-web-packet-restored", **summary.identity(release), **QUALIFIED,
                      "scope": {"custody_destination": snapshot["destination"], "common_receipt": snapshot["receipt"],
                                "web_receipt": {"id": "web.1"}, "tag": TAG, "common_run_id": release["common_run_id"],
                                "qualification_run": QUALIFIED["qualification_run"]},
                      "packet": {"digest": QUALIFIED["qualification_digest"]}}
        custody = summary.verified_custody(selection, web_packet, current, live_web)
        self.assertTrue(summary.complete_custody(custody))
        wrong = {**current, "linux-x64": {**current["linux-x64"], "sha256": "0" * 64}}
        self.assertFalse(summary.complete_custody(summary.verified_custody(selection, web_packet, wrong, live_web)))
        self.assertFalse(summary.complete_custody(summary.verified_custody(selection, None, current, live_web)))
        api = Mock()
        api.read.return_value = {"status": "ahead"}
        with (
            patch.object(promotion, "candidate_release", return_value={"id": 11}),
            patch.object(promotion, "latest_baseline", return_value={"id": 10, "tag": "v0.1.10d", "source_commit": TREE}),
        ):
            scope = promotion.plan_promotion(api, release, current, live_web, native, sessions, custody)
            self.assertEqual(scope["expected_latest"]["id"], 10)
            self.assertEqual(scope["custody"], custody)
            self.assertEqual(set(scope["desktop"]), {*TARGETS, summary.MANIFEST, summary.CHECKSUMS})
            self.assertEqual(set(scope["web"]), {"web-firebase", "web-itch"})
            for target, observed in live_web.items():
                self.assertEqual(scope["web"][target]["entry_observations"], observed["served_assets"])
            self.assertEqual(len(scope["safari_acceptance"]), 4)
            with self.assertRaisesRegex(ValueError, "all five destinations"):
                promotion.plan_promotion(api, release, current, live_web, {}, sessions, custody)
            with self.assertRaisesRegex(ValueError, "Original custody evidence"):
                promotion.plan_promotion(api, release, current, live_web, native, sessions, {})
        cases = [
            {"current_web": {"web-firebase": live_web["web-firebase"]}},
            {"current_web": dict(live_web, **{"web-itch": dict(live_web["web-itch"], provider_revision={"build_id": 13})})},
            {"safari": {key: row for key, row in sessions.items() if key != ("web-itch", "iPad")}},
            {"desktop_runtime": {}},
            {"current_desktop": {name: row for name, row in current.items() if name != summary.CHECKSUMS}},
        ]
        for changes in cases:
            with self.subTest(changes=changes.keys()):
                defaults = {"current_desktop": current, "current_web": live_web, "desktop_runtime": native, "safari": sessions}
                report, complete = summary.render(release, desktop, web, QUALIFIED, **(defaults | changes))
                self.assertFalse(complete)
                self.assertIn("Delivery incomplete.", report)

    def test_old_mac_and_aggregate_records_cannot_expose_download_links_or_claim_publish(self):
        desktop = self.desktop_rows()
        mac = summary.MACOS_TARGET
        for status in ("verified", "uploaded-awaiting-verification"):
            with self.subTest(status=status):
                desktop[mac].update(status=status, publication_status="accepted-processing")
                rendered, complete = summary.render(common(), desktop, {}, QUALIFIED)
                self.assertFalse(complete)
                self.assertIn("| public qualification pending | unavailable | unverified |",
                              self.target_row(rendered, mac))
                self.assertNotIn("accepted, processing", self.target_row(rendered, mac))
                self.assertNotIn(desktop[mac]["url"], rendered)
                for name in (summary.MANIFEST, summary.CHECKSUMS):
                    self.assertNotIn(desktop[name]["url"], rendered)
                for target in ("windows-x64", "linux-x64"):
                    self.assertIn("[Historical endpoint]", self.target_row(rendered, target))

    def test_stale_conflicting_or_missing_web_receipt_is_unavailable_as_history(self):
        for overrides in ({"publication_attempt": 2}, {"qualification_digest": "sha256:" + "9" * 64},
                          {"qualification_attempt": True}, {"manifest_sha256": "f" * 64},
                          {"tag_object": "b" * 40}, {"target": "web-itch"}, {"publication_run": False}):
            with self.subTest(overrides=overrides):
                web = {"web-firebase": self.web_row("web-firebase", **overrides),
                       "web-itch": self.web_row("web-itch")}
                rendered, complete = summary.render(common(), {}, web, QUALIFIED)
                self.assertFalse(complete)
                self.assertNotIn("[Historical endpoint]", self.target_row(rendered, "web-firebase"))
                self.assertIn("[Historical endpoint]", self.target_row(rendered, "web-itch"))
                self.assertIn("web-firebase, unverified-evidence", rendered)
        for web, qualification in (({}, QUALIFIED), ({"web-firebase": self.web_row("web-firebase")}, None)):
            rendered, _ = summary.render(common(), {}, web, qualification)
            self.assertIn("| unavailable | unverified |", self.target_row(rendered, "web-firebase"))

    def test_processing_cannot_be_promoted_by_verified_label_or_attached_generation(self):
        web = {"web-itch": self.web_row("web-itch", publication_status="accepted-processing",
                                       observed_generation=42, current_verified=True)}
        rendered, complete = summary.render(common(), {}, web, QUALIFIED)
        self.assertFalse(complete)
        row = self.target_row(rendered, "web-itch")
        self.assertIn("accepted, processing", row)
        self.assertNotIn("[Historical endpoint]", row)
        self.assertIn("do not upload again", rendered)
        self.assertNotIn("verify_only=false", rendered)

    def test_desktop_manifest_stays_unavailable_on_generation_conflict(self):
        desktop = self.desktop_rows()
        desktop[next(iter(TARGETS))]["release_id"] = 12
        rendered, complete = summary.render(common(), desktop, {}, QUALIFIED)
        self.assertFalse(complete)
        self.assertIn("conflicting GitHub Release IDs", rendered)
        self.assertNotIn("Historical little-leaf-downloads.json endpoint", rendered)
        self.assertIn("little-leaf-downloads.json unavailable", rendered)

    def test_readonly_retry_describes_exact_scope_without_suggesting_writes(self):
        rendered, _ = summary.render(common(), {}, {}, QUALIFIED)
        self.assertIn("qualification `19:1`, artifact `20`", rendered)
        self.assertIn(QUALIFIED["qualification_digest"], rendered)
        self.assertIn("supplier `106:1`", rendered)
        self.assertIn("Do not upload, rebuild or substitute", rendered)
        self.assertNotIn("Create GitHub Release", rendered)
        self.assertNotIn("qualified-firebase-live", rendered)

    def test_partial_or_malformed_qualification_cannot_expose_retry_guidance(self):
        web = {"web-firebase": self.web_row("web-firebase")}
        for incomplete in ({}, {"qualification_run": 19, "qualification_artifact": 20},
                           dict(QUALIFIED, qualification_attempt=True),
                           dict(QUALIFIED, qualification_digest="invalid"), ["untrusted"]):
            with self.subTest(incomplete=incomplete):
                rendered, complete = summary.render(common(), {}, web, incomplete)
                self.assertFalse(complete)
                self.assertIn("| pending | pending | unconfirmed | unavailable | unverified |",
                              self.target_row(rendered, "web-firebase"))
                self.assertNotIn("qualification `19:1`, artifact `20`", rendered)
