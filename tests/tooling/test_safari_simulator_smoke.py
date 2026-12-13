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

        for invalid in (3, True, 1.0, "1", None):
            with self.subTest(state=invalid):
                driver.reset_mock()
                driver.mobile.side_effect = [4, True, invalid]
                with self.assertRaisesRegex(RuntimeError, "SIM_SAFARI_STILL_RUNNING"):
                    smoke.cold_reopen(driver.context, driver.mobile, wait, driver.attach, driver.navigate)
                self.assertEqual(driver.mobile.call_count, 3)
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


class SafariIdentityTests(unittest.TestCase):
    uid = "12345678-1111-2222-3333-123456789012"
    other = "87654321-1111-2222-3333-123456789012"

    def test_pinned_driver_requires_actual_unnamespaced_uid(self):
        actual = {"udid": self.uid, "platformName": "iOS", "browserName": "Safari", "automationName": "XCUITest"}
        self.assertTrue(smoke.bound_safari_capabilities(actual, self.uid))
        self.assertTrue(smoke.bound_safari_capabilities(
            dict(actual, **{"appium:udid": self.uid, "platformVersion": "26.2.0"}), self.uid))
        parsed = [
            {k: v for k, v in actual.items() if k != "udid"},
            {**{k: v for k, v in actual.items() if k != "udid"}, "appium:udid": self.uid},
            dict(actual, udid=self.other, **{"appium:udid": self.uid}),
            dict(actual, **{"appium:udid": self.other}),
            dict(actual, platformName="Android"),
            dict(actual, platformVersion="26.1"),
            dict(actual, platformVersion="26.2", **{"appium:platformVersion": "26.1"}),
            dict(actual, browserName="Chrome"),
            dict(actual, automationName="WebDriver"),
            dict(actual, **{"appium:automationName": "Other"}),
        ]
        for response in parsed:
            with self.subTest(response=response):
                self.assertFalse(smoke.bound_safari_capabilities(response, self.uid))

    def test_full_context_list_binds_unique_safari_bundle_and_unambiguous_id(self):
        safari = {"id": "WEBVIEW_200.1", "bundleId": smoke.SAFARI, "title": "Safari", "url": "about:blank"}
        other = {"id": "WEBVIEW_314.1", "bundleId": "com.example.not-safari", "title": "", "url": ""}
        required = smoke.safari_session_request(self.uid, "http://127.0.0.1:80/probe")
        self.assertIs(required["appium:fullContextList"], True)
        self.assertEqual(required["appium:udid"], self.uid)
        self.assertEqual(required["appium:automationName"], "XCUITest")
        self.assertEqual(smoke.safari_context([other, safari]), safari["id"])
        for replies in (
            ["NATIVE_APP", safari["id"]],
            [other],
            [safari, safari],
            [safari, dict(other, id=safari["id"])],
            [safari, {"bundleId": smoke.SAFARI}],
            [dict(safari, id="WEBVIEW")],
            [dict(safari, id="WEBVIEW_")],
            [dict(safari, id="WEBVIEW_200.1\\bad")],
            [{"id": safari["id"]}],
        ):
            with self.subTest(replies=replies):
                self.assertIsNone(smoke.safari_context(replies))

    def test_disposable_name_is_not_the_model_or_a_substitute_for_device_identity(self):
        types = {"iphone": "iPhone 16", "ipad": "iPad Pro 11-inch (M4)"}
        for target, model in types.items():
            for mode in ("probe", "full"):
                with self.subTest(target=target, mode=mode):
                    kind = "com.apple.CoreSimulator.SimDeviceType." + target
                    label = f"LittleLeaf-CI496-{target}-{mode}"
                    device = {"name": label, "udid": self.uid, "state": "Booted", "deviceTypeIdentifier": kind}

                    def check(*devices, probe=mode == "probe", runtime=smoke.RUNTIME):
                        inventory = {"devices": {runtime: list(devices)},
                                     "devicetypes": [{"identifier": kind, "name": model}]}
                        return smoke.observed_simulator(inventory, self.uid, model, probe_only=probe)

                    self.assertEqual(check(device), (smoke.RUNTIME, kind))
                    self.assertIsNone(check(device, probe=mode != "probe"))
                    self.assertIsNone(check(device, runtime="other-runtime"))
                    self.assertIsNone(check(device, device))
                    for mismatch in ({"name": label + "-other"}, {"name": []}, {"state": "Shutdown"},
                                     {"deviceTypeIdentifier": "other-type"}, {"udid": self.other}):
                        self.assertIsNone(check(dict(device, **mismatch)))

    def test_simctl_requires_pinned_runtime_and_actual_model_type(self):
        iphone = {"identifier": "com.apple.CoreSimulator.SimDeviceType.iPhone-16", "name": "iPhone 16"}
        ipad = {"identifier": "com.apple.CoreSimulator.SimDeviceType.iPad-Pro-11-inch-M4-8GB",
                "name": "iPad Pro 11-inch (M4)"}

        def check(device_type, row_type, *, runtime=smoke.RUNTIME, types=None):
            inventory = {"devices": {runtime: [{"name": device_type["name"], "udid": self.uid, "state": "Booted",
                                               "deviceTypeIdentifier": row_type}]},
                         "devicetypes": [iphone, ipad] if types is None else types}
            return smoke.observed_simulator(inventory, self.uid, device_type["name"])

        for device, wrong in ((iphone, ipad), (ipad, iphone)):
            with self.subTest(device=device):
                self.assertEqual(check(device, device["identifier"]), (smoke.RUNTIME, device["identifier"]))
                self.assertIsNone(check(device, wrong["identifier"]))
                self.assertIsNone(check(device, None))
                self.assertIsNone(check(device, device["identifier"],
                                        runtime="com.apple.CoreSimulator.SimRuntime.iOS-26-1"))
                self.assertIsNone(check(device, device["identifier"], types=[]))
                self.assertIsNone(check(device, device["identifier"], types=[device, device]))


if __name__ == "__main__":
    unittest.main()
