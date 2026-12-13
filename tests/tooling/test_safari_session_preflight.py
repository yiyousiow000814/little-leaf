"""Stage-only tests. All Apple and HTTP interfaces are mocked."""
import io
import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from qualification import safari_session_preflight as pre


class SafariSessionPreflightTests(unittest.TestCase):
    udid = "a1b2c3d4-a1b2-c3d4-e5f6-a1b2c3d4e5f6"
    origin = "http://127.0.0.1:48098/probe"
    sid = "synthetic_session"

    def setup_wire(self, entries):
        opener = Mock()
        responses = []
        for entry in entries:
            if isinstance(entry, Exception):
                responses.append(entry)
            else:
                stream = Mock()
                stream.read.return_value = json.dumps({"value": entry}).encode()
                stream.__enter__ = Mock(return_value=stream)
                stream.__exit__ = Mock(return_value=False)
                responses.append(stream)
        opener.open.side_effect = responses
        return opener

    def values(self):
        return [
            {"sessionId": self.sid, "capabilities": {"udid": self.udid}},
            None, 4, [{"id": "NATIVE_APP"}, {"id": "WEBVIEW_test", "bundleId": pre.SAFARI}],
            None, None, None, self.origin,
            "Little Leaf synthetic session probe", None,
        ]

    def scenario(self, entries, target=None):
        opener = self.setup_wire(entries)
        def poll(check, _timeout, stage):
            result = check()
            if not result:
                raise pre.StageError(stage, "TIMED_OUT")
            return result
        def send(method, path, body):
            return pre.wire(48541, method, path, body)
        with patch.object(pre.urllib.request, "build_opener", return_value=opener) as build:
            result = pre.run_stages(send, self.udid, target or self.origin, poll=poll)
        reqs = [x.args[0] for x in opener.open.call_args_list]
        self.assertTrue(all(x.full_url.startswith("http://127.0.0.1:48541/") for x in reqs))
        for call in build.call_args_list:
            self.assertEqual(call.args[0].proxies, {})
            self.assertIsInstance(call.args[1], pre.NoRedirect)
        return result, reqs

    def test_native_then_safari_then_webkit_and_loopback_wire(self):
        result, reqs = self.scenario(self.values())
        self.assertTrue(result["passed"])
        self.assertFalse(result["game_verified"])
        self.assertEqual([r.method for r in reqs], ["POST","POST","POST","GET","POST","POST","POST","GET","POST","DELETE"])
        caps = json.loads(reqs[0].data)["capabilities"]["alwaysMatch"]
        self.assertNotIn("browserName", caps)
        self.assertNotIn("app", caps)
        self.assertNotIn("bundleId", caps)
        self.assertTrue(caps["appium:includeSafariInWebviews"])
        self.assertTrue(caps["appium:fullContextList"])
        self.assertEqual(caps["appium:udid"], self.udid)
        self.assertIs(caps["appium:allowProvisioningDeviceRegistration"], False)
        self.assertEqual(json.loads(reqs[1].data)["script"], "mobile: launchApp")
        self.assertEqual(json.loads(reqs[4].data)["name"], "WEBVIEW_test")
        self.assertEqual(json.loads(reqs[5].data)["script"], "mobile: startAutomationSession")
        self.assertEqual(json.loads(reqs[6].data)["url"], self.origin)
        self.assertTrue(reqs[-1].full_url.endswith("/" + self.sid))

    def test_http_error_retains_only_known_code(self):
        raw = b'{"value":{"error":"session not created","message":"SECRET","stacktrace":"SECRET"}}'
        err = urllib.error.HTTPError("https://test.invalid",500,"SECRET",{},io.BytesIO(raw))
        result, reqs = self.scenario([err])
        self.assertEqual(result["stage"], "NATIVE_WDA_SESSION")
        self.assertEqual(result["cause"], "HTTP_500_SESSION_NOT_CREATED")
        self.assertNotIn("SECRET", json.dumps(result))
        self.assertEqual(len(reqs), 1)

    def test_redirect_and_nonlocal_target_are_rejected(self):
        redirect = pre.NoRedirect()
        self.assertIsNone(redirect.redirect_request(None,None,302,None,{},"https://test.invalid"))
        err = urllib.error.HTTPError("https://test.invalid",302,"Redirect",{},io.BytesIO(b""))
        result, reqs = self.scenario([err])
        self.assertEqual(result["cause"], "HTTP_302_UNCLASSIFIED")
        self.assertEqual(len(reqs), 1)
        result, reqs = self.scenario([], "https://test.invalid/probe")
        self.assertEqual(result["stage"], "LOOPBACK_TARGET")
        self.assertEqual(reqs, [])

    def test_transport_failure_labeled_only_at_failed_stage(self):
        result, reqs = self.scenario([TimeoutError()])
        self.assertEqual(result["stage"], "NATIVE_WDA_SESSION")
        self.assertEqual(result["cause"], "TRANSPORT_FAILURE")
        self.assertEqual(len(reqs), 1)

    def test_startup_status_timeout_is_independent_from_session_timeout(self):
        opener = self.setup_wire([{"ready": True}])
        with patch.object(pre.urllib.request, "build_opener", return_value=opener):
            self.assertTrue(pre.wire(48541, "GET", "/status", timeout=1)["ready"])
        self.assertEqual(opener.open.call_args.kwargs, {"timeout": 1})

    def test_retained_startup_log_has_fixed_observations_and_error_codes(self):
        raw = io.BytesIO(b"[Appium] Attempting to load driver xcuitest...\n"
                         b"[Appium] XCUITestDriver has been successfully loaded in 0.8s\n"
                         b"[Error] Could not configure Appium server: EADDRINUSE PRIVATE_PATH\n"
                         b"Private document or reply should never be copied\n")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "startup.json"
            pre.write_startup_log(path, raw, "TRANSPORT_FAILURE", 1)
            output = json.loads(path.read_text())
        self.assertEqual(output, {
            "observations": ["Appium began loading XCUITest", "Appium loaded XCUITest",
                             "Appium could not configure the HTTP listener"],
            "error_codes": ["EADDRINUSE"],
            "last_status": "TRANSPORT_FAILURE",
            "exit_code": 1,
            "truncated": False,
        })

    def test_wrong_device_reply_stops_before_launch(self):
        for caps in ({"udid": "another"}, {"appium:udid": self.udid},
                     {"appium:udid": self.udid, "udid": "another"},
                     {"appium:udid": "another", "udid": self.udid}):
            with self.subTest(caps=caps):
                result, reqs = self.scenario([{"sessionId": self.sid, "capabilities": caps}, None])
                self.assertEqual(result["stage"], "NATIVE_WDA_CAPABILITIES")
                self.assertEqual([x.method for x in reqs], ["POST", "DELETE"])

    def test_ambiguous_context_stops_before_switch_and_webkit(self):
        values = self.values()
        result, reqs = self.scenario(values[:3]+[[{"id":"NATIVE_APP"}, {"id":"WEBVIEW_1","bundleId":pre.SAFARI},
                                                 {"id":"WEBVIEW_2","bundleId":pre.SAFARI}],None])
        self.assertEqual(result["stage"], "WEBVIEW_AMBIGUOUS")
        self.assertEqual([r.method for r in reqs], ["POST","POST","POST","GET","DELETE"])

    def test_duplicate_context_id_never_switches_even_when_one_bundle_matches(self):
        values = self.values()
        values[3].append({"id": "WEBVIEW_test", "bundleId": "another-app"})
        result, reqs = self.scenario(values[:4] + [None])
        self.assertEqual(result["stage"], "WEBVIEW_SCHEMA")
        self.assertEqual([r.method for r in reqs], ["POST", "POST", "POST", "GET", "DELETE"])

    def test_unknown_webview_bundle_is_never_switched(self):
        values = self.values()
        for view in ("WEBVIEW_1", {"id":"WEBVIEW_1"}, {"id":"WEBVIEW_1","bundleId":"another-app"}):
            result, reqs = self.scenario(values[:3]+[[view],None])
            self.assertIn(result["stage"], ("WEBVIEW_SCHEMA", "WEBVIEW_DISCOVERY"))
            self.assertEqual([r.method for r in reqs], ["POST","POST","POST","GET","DELETE"])

    def test_driver_env_excludes_credentials_and_blocks_unscoped_tools(self):
        scratch, appium, home = Path("/job/tmp"), Path("/job/tmp/tool/bin/appium"), Path("/job/tmp/driver")
        environment = {"RUNNER_TEMP":str(scratch), "APPIUM_HOME":str(home), "HOME":"/runner/home",
                       "PATH":"/bin", "TMPDIR":"/job/tmp", "DEVELOPER_DIR":"/Applications/Xcode",
                       "GH_TOKEN":"sensitive", "NODE_OPTIONS":"outside-job-hook"}
        def expected(obj, strict=True):
            return obj
        with patch.object(Path,"resolve",expected), patch.object(Path,"is_file",return_value=True), patch.object(Path,"is_dir",return_value=True):
            path, child = pre.approved_tools(str(appium), environment)
            self.assertEqual(path,str(appium))
            self.assertEqual(child["APPIUM_HOME"],str(home))
            self.assertNotIn("GH_TOKEN",child)
            self.assertNotIn("NODE_OPTIONS",child)
            with self.assertRaises(pre.StageError) as checked:
                pre.approved_tools("/outside/appium",environment)
            self.assertEqual(checked.exception.stage,"JOB_PRIVATE_TOOLS_REQUIRED")

    def test_later_automation_failure_does_not_claim_native_failure(self):
        values = self.values()
        err = urllib.error.HTTPError("http://127.0.0.1",400,"secret",{},
                                    io.BytesIO(b'{"value":{"error":"unsupported operation"}}'))
        result, reqs = self.scenario(values[:5]+[err,None])
        self.assertEqual(result["stage"], "WEBKIT_AUTOMATION")
        self.assertIn("NATIVE_WDA_SESSION", result["trace"])
        self.assertEqual(reqs[-1].method, "DELETE")

    def test_unapproved_host_does_not_start_any_process(self):
        with patch.object(pre, "command") as command, patch.object(pre.subprocess, "Popen") as popen, patch.dict(pre.os.environ, {}, clear=True):
            args = Mock(approve_disposable_simulator=True, platform="ipad")
            with self.assertRaises(pre.StageError) as checked:
                pre.disposable_trial(args)
        self.assertEqual(checked.exception.stage, "APPROVED_HOST_REQUIRED")
        command.assert_not_called()
        popen.assert_not_called()

    def test_unqualified_driver_rejected_before_simulator_work(self):
        versions = ["Xcode 26.2\nBuild version 17C52\n", "3.4.0\n", '{"xcuitest":{"version":"12.22.8"}}']
        args = Mock(platform="iphone", appium="/mock-appium", startup_log=None)
        with patch.object(pre, "admit_host"), \
                patch.object(pre, "approved_tools", return_value=("/mock-appium", {})), \
                patch.object(pre, "command", side_effect=versions) as command, \
                patch.object(pre.subprocess, "Popen") as launch:
            with self.assertRaises(pre.StageError) as checked:
                pre.disposable_trial(args)
        self.assertEqual(checked.exception.stage, "XCUITEST_PIN")
        self.assertEqual(command.call_count, 3)
        launch.assert_not_called()

    def test_already_booted_simulator_stops_before_create(self):
        inventory = json.dumps({"devices": {pre.RUNTIME: [{"udid": self.udid, "name":"existing"}]}})
        cmds = ["Xcode 26.2\nBuild version 17C52\n","3.4.0\n",'{"xcuitest":{"version":"12.12.2"}}',inventory]
        host = {"GITHUB_ACTIONS":"true","RUNNER_ENVIRONMENT":"github-hosted"}
        args = Mock(approve_disposable_simulator=True, platform="ipad", appium="/mock-appium", startup_log=None)
        with patch.object(pre, "command",side_effect=cmds) as command, patch.object(pre.subprocess,"Popen") as popen, patch.object(pre.sys,"platform","darwin"), patch.object(pre.platform,"machine",return_value="arm64"), patch.object(pre,"approved_tools",return_value=("/mock-appium", {})), patch.dict(pre.os.environ,host,clear=True):
            with self.assertRaises(pre.StageError) as checked:
                pre.disposable_trial(args)
        self.assertEqual(checked.exception.stage,"ISOLATED_HOST_REQUIRED")
        self.assertEqual(len(command.mock_calls),4)
        popen.assert_not_called()

    def test_boot_inventory_and_delete_failures_are_preserved_independently(self):
        initial = [
            "Xcode 26.2\nBuild version 17C52\n",
            "3.4.0\n",
            '{"xcuitest":{"version":"12.12.2"}}',
            '{"devices":{}}',
            '{"devicetypes":[{"name":"iPhone 16","identifier":"test-device"}]}',
            self.udid,
        ]
        for stage, booted in (("SIMULATOR_BOOT", []), ("POST_BOOT_INVENTORY", [""])):
            setup = initial + booted + [
                pre.StageError("HOST_COMMAND_FAILED", "TIMED_OUT"),
                pre.StageError("HOST_COMMAND_FAILED", "NONZERO_EXIT"),
                pre.StageError("HOST_COMMAND_FAILED", "NONZERO_EXIT"),
            ]
            args = Mock(platform="iphone", appium="/mock-appium", startup_log=None)
            with self.subTest(stage=stage), patch.object(pre, "admit_host"), \
                    patch.object(pre, "approved_tools", return_value=("/mock-appium", {})), \
                    patch.object(pre, "command", side_effect=setup) as command, \
                    patch.object(pre.subprocess, "Popen") as launch:
                result = pre.disposable_trial(args)
                launch.assert_not_called()
                self.assertFalse(result["passed"])
                self.assertFalse(result["game_verified"])
                self.assertEqual((result["stage"], result["cause"]), (stage, "TIMED_OUT"))
                self.assertEqual(result["cleanup"], {
                    "stage": "DISPOSABLE_SIMULATOR_CLEANUP_FAILED", "cause": "NONZERO_EXIT"
                })
                self.assertEqual(command.call_args.args, ("xcrun", "simctl", "delete", self.udid))


if __name__ == "__main__":
    unittest.main()
