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


if __name__ == "__main__":
    unittest.main()
