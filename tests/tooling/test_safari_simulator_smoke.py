import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from qualification import safari_simulator_smoke as smoke


class SafariSimulatorSmokeTests(unittest.TestCase):
    def setUp(self):
        export = tempfile.TemporaryDirectory()
        self.addCleanup(export.cleanup)
        self.web = Path(export.name)
        self.identity = ("a" * 40, "b" * 40, "123", "1")
        self.manifest = dict(zip(
            ("source_commit", "source_tree", "workflow_run", "workflow_attempt"), self.identity))
        self.manifest.update(schema_version=1, packed_smoke="passed",
                             toolchain_verification="checksum-pinned-official-archives")
        self.manifest["files"] = {}
        for name in smoke.REQUIRED_EXPORT_FILES:
            data = name.encode()
            (self.web / name).write_bytes(data)
            self.manifest["files"][name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        self.manifest_path = self.web / "release-manifest.json"
        self.manifest_path.write_text(json.dumps(self.manifest))

    def test_export_binds_and_retains_the_bytes_served(self):
        files, receipt = smoke.verify_export(self.web, *self.identity)
        self.assertEqual(receipt, hashlib.sha256(self.manifest_path.read_bytes()).hexdigest())
        (self.web / "index.html").write_bytes(b"changed")
        self.assertEqual(files["/index.html"], b"index.html")
        with self.assertRaisesRegex(ValueError, "Export bytes differ"):
            smoke.verify_export(self.web, *self.identity)

    def test_export_rejects_wrong_tree_attempt_and_extra_payload(self):
        for identity in (("a" * 40, "c" * 40, "123", "1"), ("a" * 40, "b" * 40, "123", "2")):
            with self.subTest(identity=identity):
                with self.assertRaisesRegex(ValueError, "expected source, run and attempt"):
                    smoke.verify_export(self.web, *identity)
        (self.web / "unexpected.js").touch()
        with self.assertRaisesRegex(ValueError, "inventory"):
            smoke.verify_export(self.web, *self.identity)

    def test_touch_uses_the_reopen_action_and_rejects_ambiguity(self):
        action = {"text": "Reopen", "x": .75, "y": .20}
        status = {"text": "Closed", "x": .7, "y": .15}
        self.assertEqual(smoke.reopen_point([status, action], 400, 800), [300, 160])
        self.assertIsNone(smoke.reopen_point([status], 400, 800))
        self.assertIsNone(smoke.reopen_point([action, action], 400, 800))

    def test_cold_reopen_requires_safari_to_stop_before_launch(self):
        driver = Mock()
        driver.mobile.side_effect = [4, True, 1, None, 4]

        def wait(predicate, _timeout, label):
            if not predicate():
                raise RuntimeError(label)

        smoke.cold_reopen(driver.context, driver.mobile, wait, driver.attach, driver.navigate)
        self.assertEqual(driver.mock_calls, [
            call.context("NATIVE_APP"),
            call.mobile("queryAppState", bundleId=smoke.SAFARI),
            call.mobile("terminateApp", bundleId=smoke.SAFARI),
            call.mobile("queryAppState", bundleId=smoke.SAFARI),
            call.mobile("launchApp", bundleId=smoke.SAFARI, asAppUnderTest=False),
            call.mobile("queryAppState", bundleId=smoke.SAFARI),
            call.attach(),
            call.navigate("/index.html"),
        ])

        driver.reset_mock()
        driver.mobile.side_effect = [4, True, 3]
        with self.assertRaisesRegex(RuntimeError, "SIM_SAFARI_STILL_RUNNING"):
            smoke.cold_reopen(driver.context, driver.mobile, wait, driver.attach, driver.navigate)
        driver.navigate.assert_not_called()
        driver.attach.assert_not_called()

        driver.reset_mock()
        driver.mobile.side_effect = [1]
        with self.assertRaisesRegex(RuntimeError, "SIM_SAFARI_NOT_FOREGROUND_BEFORE_STOP"):
            smoke.cold_reopen(driver.context, driver.mobile, wait, driver.attach, driver.navigate)
        driver.navigate.assert_not_called()


class SafariSaveWitnessTests(unittest.TestCase):
    profile = "12345678-1234-1234-1234-123456789abc"
    other = "12345678-1234-1234-1234-123456789abd"

    def snapshot(self, events, *, profile=None, revision=7, coins=81):
        profile = profile or self.profile
        return {"ack": {"ok": True, "source": "authority", "profileId": profile,
                        "revision": revision, "payload": json.dumps({
                            "operating_open": True, "tutorial": {"step": 1}, "coins": coins,
                        })},
                "events": [dict(event, sequence=index) for index, event in enumerate(events, 1)]}

    def event(self, kind, layer, *, profile=None, revision=7):
        return {"event": kind, "layer": layer, "revision": revision,
                "profile": smoke.profile_fingerprint(profile or self.profile), "source": "authority"}

    def accepted(self, **kwargs):
        return [self.event("save_confirmed", "vault", **kwargs),
                self.event("save_accepted", "controller", **kwargs)]

    def boot(self, **kwargs):
        return [self.event("read_result", "vault", **kwargs),
                self.event("read_accepted", "controller", **kwargs)]

    def test_opened_save_needs_same_revision_confirmed_then_controller_accepted(self):
        self.assertIsNotNone(smoke.save_witness(self.snapshot(self.accepted())))
        for events in (self.accepted()[::-1], self.accepted(revision=6),
                       self.accepted(profile=self.other), self.accepted()[:1],
                       [self.event("save_confirmed", "vault"), self.event("save_accepted", "vault")]):
            with self.subTest(events=events):
                self.assertIsNone(smoke.save_witness(self.snapshot(events)))

    def test_first_boot_rejects_a_later_read_or_save_even_when_boot_json_matches(self):
        self.assertIsNotNone(smoke.save_witness(self.snapshot(self.boot()), first_read=True))
        for events in (self.boot(revision=6) + self.boot(), self.boot() + self.boot(),
                       self.boot() + self.accepted(),
                       self.boot(profile=self.other), self.boot()[::-1]):
            with self.subTest(events=events):
                self.assertIsNone(smoke.save_witness(self.snapshot(events), first_read=True))
        fresh = self.boot()
        fresh[1]["source"] = "fresh"
        self.assertIsNone(smoke.save_witness(self.snapshot(fresh), first_read=True))

    def test_reopen_cannot_accept_another_profile_or_same_revision_changed_bytes(self):
        opened = smoke.save_witness(self.snapshot(self.accepted()))
        self.assertTrue(smoke.matches_reopen(opened, smoke.save_witness(
            self.snapshot(self.boot()), first_read=True)))
        self.assertFalse(smoke.matches_reopen(opened, smoke.save_witness(
            self.snapshot(self.boot(), coins=80), first_read=True)))
        self.assertFalse(smoke.matches_reopen(opened, smoke.save_witness(
            self.snapshot(self.boot(profile=self.other), profile=self.other), first_read=True)))

    def test_later_valid_authority_proves_required_state_not_equal_payload(self):
        opened = smoke.save_witness(self.snapshot(self.accepted()))
        restored = smoke.save_witness(self.snapshot(self.boot(revision=8), revision=8, coins=82),
                                      first_read=True)
        self.assertTrue(smoke.matches_reopen(opened, restored))
        self.assertNotEqual(opened["payload_sha256"], restored["payload_sha256"])
        self.assertFalse(smoke.matches_reopen(opened, dict(restored, open=False)))


if __name__ == "__main__":
    unittest.main()
