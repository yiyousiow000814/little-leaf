"""Offline delivery-summary adapter tests; never call a writer or live provider."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from release import delivery_summary as summary
from release.unified_plan import REQUIRED, TARGETS
from release.verify_web_destination import FIREBASE, ITCH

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


class DeliverySummaryEvidenceTests(unittest.TestCase):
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

            with patch.object(summary, "exact_run", return_value={"id": 62}), \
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
        row, _ = self.evidence("web-itch", itch={"state": "completed"}, publisher="cancelled")
        self.assertEqual(row["status"], "public-readback-observed-publication-unconfirmed")


class HistoricalReconciliationTests(unittest.TestCase):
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
