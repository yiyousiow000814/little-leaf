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
