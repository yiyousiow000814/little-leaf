import unittest

from tools.release.release_delivery_summary import delivery_summary


class DeliverySummaryTests(unittest.TestCase):
    def setUp(self):
        self.identity = dict(tag="v0.1.11-pre.12345678",
                             source_commit="12345678" + "0" * 32, source_tree="a" * 40)
        self.digest = "b" * 64
        self.targets = ("firebase", "itch")
        self.qualification = dict(self.identity, status="qualified", manifest_sha256=self.digest)

    def report(self, **updates):
        inputs = dict(self.identity, approved_scope=self.scope())
        inputs.update(updates)
        return delivery_summary(**inputs)

    def scope(self, purpose="web-only", required_targets=None, **overrides):
        plan = dict(self.identity, purpose=purpose,
                    required_targets=self.targets if required_targets is None else required_targets)
        plan.update(overrides)
        return plan

    def witness(self, target, outcome, **updates):
        return dict(dict(self.identity, status=outcome, platform=target,
                         manifest_sha256=self.digest, delivery_id=target + "-observation",
                         provider=target, publication_run_id=23, publication_run_attempt=2), **updates)

    def test_tagged_release_is_not_delivery(self):
        self.assertIn("Overall: tagged-only", self.report())
        note = self.report(receipts={"firebase": {"status": "success", "html_url": "ignored"}})
        self.assertIn("Overall: unverified", note)
        self.assertNotIn("ignored", note)

    def test_qualification_and_processing_are_not_delivery(self):
        report = self.report(qualification=self.qualification, receipts={
            "itch": self.witness("itch", "processing"),
            "firebase": self.witness("firebase", "published"),
        })
        self.assertIn("Overall: qualifying", report)
        self.assertIn("- itch: processing", report)
        self.assertIn("- firebase: awaiting-live-check", report)

    def test_independent_surfaces_only_get_partial_credit(self):
        report = self.report(qualification=self.qualification, receipts={
            "firebase": self.witness("firebase", "published"),
            "itch": self.witness("itch", "failed"),
        }, verified_live={"firebase": self.witness("firebase", "live-playable")})
        self.assertIn("Overall: partially-delivered", report)
        self.assertIn("- itch: failed", report)

    def test_exact_observations_for_every_target_are_delivered(self):
        report = self.report(qualification=self.qualification, receipts={
            target: self.witness(target, "published") for target in self.targets
        }, verified_live={target: self.witness(target, "live-playable") for target in self.targets})
        self.assertIn("Overall: delivered", report)
        self.assertEqual(report.count(": delivered"), 3)

    def test_failure_and_untrusted_proofs_never_look_delivered(self):
        report = self.report(qualification=self.qualification,
                             receipts={"itch": self.witness("itch", "failed")})
        self.assertIn("Overall: failed", report)
        for override in (dict(source_commit="f" * 40), dict(source_tree="f" * 40),
                         dict(tag="v0.1.10"), dict(delivery_id="other"),
                         dict(platform="itch"), dict(manifest_sha256="c" * 64),
                         dict(status=["live-playable"]), dict(provider="itch"),
                         dict(publication_run_id=42), dict(publication_run_attempt=1),
                         dict(publication_run_attempt=True)):
            with self.subTest(override=override):
                report = self.report(qualification=self.qualification,
                                     receipts={"firebase": self.witness("firebase", "published")},
                                     verified_live={"firebase": self.witness("firebase", "live-playable", **override)})
                self.assertIn("- firebase: unverified", report)
                self.assertNotIn("Overall: delivered", report)
        bad = dict(self.qualification, manifest_sha256="<not a digest>")
        self.assertIn("Overall: unverified", self.report(qualification=bad))

    def test_missing_publication_identity_and_extra_provider_mapping(self):
        receipt = self.witness("firebase", "published")
        live = self.witness("firebase", "live-playable")
        for field in ("provider", "publication_run_id", "publication_run_attempt"):
            with self.subTest(field=field):
                missing = dict(receipt)
                missing.pop(field)
                self.assertIn("- firebase: unverified", self.report(
                    qualification=self.qualification, receipts={"firebase": missing},
                    verified_live={"firebase": live},
                ))
        with self.assertRaises(ValueError):
            self.report(qualification=self.qualification, receipts={"not-official": receipt})

    def test_existing_itch_publication_fixture_is_not_playable_proof(self):
        # Reuse the checked-in first-party synthetic receipt. This mapping is
        # a fixture only; a production caller must authenticate receipt and
        # provider observation independently before passing normalized records.
        from tests.tooling.test_firebase_release_event import API

        fixture = API()
        raw = fixture.publication
        self.assertEqual(raw["target"], "siowyiyou/little-leaf:html5")
        self.assertEqual(raw["state"], "completed")
        self.assertEqual(raw["workflow_run"], str(fixture.release["id"]))
        self.assertEqual(raw["workflow_attempt"], str(fixture.release["run_attempt"]))
        identity = dict(tag=raw["tag"], source_commit=raw["source_commit"],
                        source_tree=raw["qualification"]["source_tree"])
        bound = dict(identity, manifest_sha256=raw["release_manifest_sha256"])
        qualification = dict(bound, status="qualified")
        receipt = dict(bound, status="published", platform="itch", provider="itch",
                       delivery_id=str(raw["itch_build_id"]),
                       publication_run_id=fixture.release["id"],
                       publication_run_attempt=fixture.release["run_attempt"])
        inputs = dict(identity, approved_scope=dict(identity, purpose="web-only", required_targets=("firebase", "itch")),
                      qualification=qualification,
                      receipts={"itch": receipt})
        self.assertEqual(delivery_summary(**inputs),
                         "## Delivery status for v0.1.10b\nOverall: qualifying\n"
                         "- firebase: awaiting-publication\n- itch: awaiting-live-check\n")
        self.assertIn("- itch: unverified", delivery_summary(**inputs, verified_live={"itch": raw}))

    def test_desktop_unavailable_and_invalid_tag_rejected(self):
        report = self.report(approved_scope=self.scope("preview-web-exe", self.targets + ("windows-x64",)),
                             qualification=self.qualification)
        self.assertIn("- windows-x64: unavailable", report)
        self.assertNotIn("Overall: delivered", report)
        with self.assertRaises(ValueError):
            self.report(tag="v0.1.11-pre.87654321")

    def test_web_evidence_cannot_omit_approved_desktop(self):
        plan = self.scope("preview-web-exe", ("macos-arm64", "itch", "windows-x64", "firebase"))
        result = self.report(approved_scope=plan, qualification=self.qualification, receipts={
            target: self.witness(target, "published") for target in self.targets
        }, verified_live={
            target: self.witness(target, "live-playable") for target in self.targets
        })
        self.assertIn("Overall: partially-delivered", result)
        self.assertIn("- windows-x64: unavailable", result)
        self.assertIn("- macos-arm64: unavailable", result)
        self.assertNotIn("Overall: delivered", result)

    def test_invalid_or_absent_approved_scope_fails_closed(self):
        for plan in (
            None, self.scope("preview-web-exe"), self.scope("preview-multi"),
            self.scope(required_targets=("itch",)),
            self.scope("web-only", self.targets + ("linux-x64",)),
            self.scope("preview-web-exe", self.targets + ("windows-x64", "windows-x64")),
            self.scope("preview-web-exe", self.targets + ("windows-x64", "not-official")),
            self.scope(source_commit="f" * 40), self.scope(source_tree="f" * 40),
            self.scope(tag="v0.1.10"), self.scope(purpose="unknown"),
            dict(self.identity, targets={"web-itch": "platform-gates-required",
                                         "web-firebase": "platform-gates-required",
                                         "windows-x64": "unavailable"}),
        ):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                self.report(approved_scope=plan, qualification=self.qualification)
        with self.assertRaises(TypeError):
            delivery_summary(**self.identity, targets=self.targets)

    def test_required_web_target_with_no_observation_is_not_dropped(self):
        report = self.report(qualification=self.qualification, receipts={
            "itch": self.witness("itch", "published"),
        }, verified_live={"itch": self.witness("itch", "live-playable")})
        self.assertIn("Overall: partially-delivered", report)
        self.assertIn("- firebase: awaiting-publication", report)

    def test_multi_web_and_macos_need_no_windows_but_cannot_omit_mac(self):
        plan = self.scope("preview-multi", self.targets + ("macos-arm64",))
        common = dict(qualification=self.qualification, receipts={
            target: self.witness(target, "published") for target in self.targets
        }, verified_live={
            target: self.witness(target, "live-playable") for target in self.targets
        })
        result = self.report(approved_scope=plan, **common)
        self.assertIn("Overall: partially-delivered", result)
        self.assertIn("- macos-arm64: unavailable", result)
        self.assertNotIn("- windows-x64:", result)
        self.assertNotIn("Overall: delivered", result)
        self.assertIn("Overall: delivered", self.report(**common))

    def test_multi_web_and_linux_need_no_windows_or_mac(self):
        plan = self.scope("preview-multi", self.targets + ("linux-x64",))
        result = self.report(approved_scope=plan)
        self.assertIn("- linux-x64: unavailable", result)
        self.assertNotIn("- windows-x64:", result)
        self.assertNotIn("- macos-arm64:", result)
        self.assertNotIn("Overall: delivered", result)
