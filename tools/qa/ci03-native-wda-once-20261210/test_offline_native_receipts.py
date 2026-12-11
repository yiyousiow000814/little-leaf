#!/usr/bin/env python3
"""Offline tests; replace only the hosted boundary operations, no Apple or Appium execution."""
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("native_stage", ROOT / "safari_session_preflight_locked_native.py")
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)
UDID = "11111111-2222-3333-4444-555555555555"
ARGS = ["--appium", "/disposable/appium", "--platform", "iphone",
        "--approve-disposable-simulator", "--native-wda-only"]


def enter_mock_host(stack, case, stream):
    host_stages = []
    wire_calls = []
    simulator_name = None
    app = Mock()
    app.poll.return_value = None
    if case == "stop":
        app.terminate.side_effect = OSError("private pid")
    sock = Mock()
    sock.__enter__ = Mock(return_value=sock)
    sock.__exit__ = Mock(return_value=False)
    sock.getsockname.return_value = ("127.0.0.1", 16161)

    def host(stage, *parts, timeout, env):
        nonlocal simulator_name
        host_stages.append(stage)
        if stage == "XCODE_VERSION":
            return "Xcode 26.2\nBuild version 17C52"
        if stage == "APPIUM_VERSION":
            return "3.4.0"
        if stage == "APPIUM_DRIVER_LIST":
            return '{"xcuitest":{"version":"12.12.2"}}'
        if stage == "INITIAL_BOOTED_SIMULATORS":
            return '{"devices":{}}'
        if stage == "SIMULATOR_DEVICE_TYPES":
            return '{"devicetypes":[{"identifier":"fixture","name":"iPhone 16"}]}'
        if stage == "SIMULATOR_CREATE":
            simulator_name = parts[3]
            return UDID
        if stage == "SIMULATOR_BOOT_STATUS":
            assert timeout == 210
            if case == "boot-and-delete":
                raise probe.StageError(stage, "TIMED_OUT")
            return ""
        if stage == "SIMULATOR_BOOTED_IDENTITY":
            return json.dumps({"devices": {probe.RUNTIME: [{"name": simulator_name, "udid": UDID}]}})
        if stage == "SIMULATOR_SHUTDOWN":
            # Confirms the first receipt is written before any delete, including dual failure.
            assert '"receipt": "CI03_NATIVE_PRIMARY"' in stream()
            assert '"receipt": "CI03_NATIVE_FINAL"' not in stream()
            if case == "shutdown":
                raise probe.StageError(stage, "NONZERO_EXIT")
            return ""
        if stage == "SIMULATOR_DELETE":
            assert parts[-1] == UDID
            if case in {"boot-and-delete", "session-and-delete", "delete"}:
                raise probe.StageError(stage, "NONZERO_EXIT")
            return ""
        raise AssertionError(stage)

    def wire(port, verb, path, payload=None):
        wire_calls.append((verb, path))
        if path == "/status":
            return {"ready": True}
        if path == "/session" and verb == "POST":
            assert payload["capabilities"]["alwaysMatch"]["appium:udid"] == UDID
            assert "browserName" not in payload["capabilities"]["alwaysMatch"]
            if case == "session-and-delete":
                raise probe.StageError("WIRE", "TRANSPORT_FAILURE")
            return {"sessionId": "fake-sid", "capabilities": {"appium:udid": UDID}}
        if path == "/session/fake-sid" and verb == "DELETE":
            if case == "session-delete":
                raise probe.StageError("WIRE", "TRANSPORT_FAILURE")
            return None
        raise AssertionError((verb, path))

    if case == "host-rejected":
        stack.enter_context(patch.object(probe, "admit_host", side_effect=probe.StageError("APPROVED_HOST_REQUIRED")))
    else:
        stack.enter_context(patch.object(probe, "admit_host"))
    stack.enter_context(patch.object(probe, "approved_tools", return_value=("/fixture/appium", {})))
    stack.enter_context(patch.object(probe, "command", side_effect=host))
    stack.enter_context(patch.object(probe, "wire", side_effect=wire))
    stack.enter_context(patch.object(probe.socket, "socket", return_value=sock))
    stack.enter_context(patch.object(probe.subprocess, "Popen", return_value=app))
    return host_stages, wire_calls


class ReceiptTests(unittest.TestCase):
    def trial(self, case):
        out = io.StringIO()
        with ExitStack() as stack, redirect_stdout(out):
            stages, wire = enter_mock_host(stack, case, out.getvalue)
            rc = probe.main(ARGS)
        lines = [json.loads(s) for s in out.getvalue().splitlines()]
        self.assertEqual(len(lines), 2)
        primary, final = lines
        self.assertEqual(primary.pop("receipt"), "CI03_NATIVE_PRIMARY")
        self.assertEqual(final["receipt"], "CI03_NATIVE_FINAL")
        self.assertEqual(primary, final["primary"])
        self.assertIs(final["game_verified"], False)
        self.assertEqual(rc, 0 if final["passed"] else 1)
        return rc, primary, final["cleanup"], stages, wire

    def test_full_pass_emits_primary_before_delete_and_no_safari(self):
        rc, primary, clean, stages, wire = self.trial("pass")
        self.assertEqual(rc, 0)
        self.assertEqual(primary["trace"], ["NATIVE_WDA_SESSION", "NATIVE_WDA_SESSION_DELETE"])
        self.assertTrue(clean["simulator_delete"]["passed"])
        self.assertEqual(stages[-2:], ["SIMULATOR_SHUTDOWN", "SIMULATOR_DELETE"])
        self.assertEqual(wire, [("GET", "/status"), ("POST", "/session"), ("DELETE", "/session/fake-sid")])

    def test_boot_and_cleanup_failures_do_not_mask_each_other(self):
        rc, p, c, _, wire = self.trial("boot-and-delete")
        self.assertEqual(rc, 1)
        self.assertEqual((p["stage"], p["cause"]), ("SIMULATOR_BOOT_STATUS", "TIMED_OUT"))
        self.assertEqual(c["simulator_delete"], {"passed": False, "cause": "NONZERO_EXIT"})
        self.assertEqual(wire, [])

    def test_native_transport_failure_and_cleanup_failure(self):
        rc, p, c, _, _ = self.trial("session-and-delete")
        self.assertEqual(rc, 1)
        self.assertEqual((p["stage"], p["cause"]), ("NATIVE_WDA_SESSION", "TRANSPORT_FAILURE"))
        self.assertFalse(c["passed"])

    def test_session_pass_does_not_waive_cleanup(self):
        rc, p, c, _, _ = self.trial("delete")
        self.assertEqual(rc, 1)
        self.assertTrue(p["passed"])
        self.assertFalse(c["passed"])

    def test_failed_app_stop_still_attempts_simulator_delete(self):
        rc, _, c, stages, _ = self.trial("stop")
        self.assertEqual(rc, 1)
        self.assertFalse(c["appium_stop"]["passed"])
        self.assertTrue(c["simulator_delete"]["passed"])
        self.assertEqual(stages[-1], "SIMULATOR_DELETE")
        self.assertNotIn("private pid", str(c))

    def test_shutdown_failure_requires_successful_deletion(self):
        rc, _, c, _, _ = self.trial("shutdown")
        self.assertEqual(rc, 0)
        self.assertFalse(c["simulator_shutdown"]["passed"])
        self.assertTrue(c["simulator_delete"]["passed"])

    def test_failed_wda_session_delete_remains_red_without_second_request(self):
        rc, p, c, _, wire = self.trial("session-delete")
        self.assertEqual(rc, 1)
        self.assertTrue(c["passed"])
        self.assertEqual(p["stage"], "NATIVE_WDA_SESSION_DELETE")
        self.assertEqual(wire.count(("DELETE", "/session/fake-sid")), 1)

    def test_unapproved_host_never_runs_host_tools(self):
        rc, p, c, stages, _ = self.trial("host-rejected")
        self.assertEqual(rc, 1)
        self.assertEqual(p["stage"], "APPROVED_HOST_REQUIRED")
        self.assertIsNone(c["passed"])
        self.assertEqual(stages, [])

    def test_host_command_classification_omits_private_input(self):
        for err, cause in ((subprocess.TimeoutExpired("secret", 2), "TIMED_OUT"),
                           (subprocess.CalledProcessError(7, "secret"), "NONZERO_EXIT"),
                           (OSError("secret"), "LAUNCH_FAILED")):
            with self.subTest(cause=cause), patch.object(probe.subprocess, "check_output", side_effect=err):
                with self.assertRaises(probe.StageError) as captured:
                    probe.command("SAFE_STAGE", "private")
                self.assertEqual((captured.exception.stage, captured.exception.cause), ("SAFE_STAGE", cause))

    def test_real_receipt_shell_entry_streams_and_preserves_red_and_green(self):
        for case, expected in (("pass", 0), ("boot-and-delete", 1), ("session-and-delete", 1)):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as root:
                receipt = Path(root) / "evidence.jsonl"
                cmd = ["bash", str(ROOT / "run-native-receipts.sh"), str(receipt),
                       sys.executable, str(Path(__file__).resolve()), "--fixture", case, str(receipt)]
                out = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=10)
                self.assertEqual(out.returncode, expected, out.stderr)
                self.assertEqual(out.stdout, receipt.read_text())
                one, two = [json.loads(s) for s in out.stdout.splitlines()]
                self.assertEqual(one["receipt"], "CI03_NATIVE_PRIMARY")
                self.assertEqual(two["receipt"], "CI03_NATIVE_FINAL")
                self.assertEqual(two["passed"], expected == 0)

    def test_real_receipt_shell_keeps_primary_if_command_exits_before_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            receipt = Path(root) / "evidence.jsonl"
            child = "import json; print(json.dumps(dict(receipt='CI03_NATIVE_PRIMARY')), flush=True); raise SystemExit(47)"
            cmd = ["bash", str(ROOT / "run-native-receipts.sh"), str(receipt),
                   sys.executable, "-c", child]
            result = subprocess.run(cmd, capture_output=True, check=False, text=True, timeout=10)
            self.assertEqual(result.returncode, 47)
            self.assertEqual(result.stdout, receipt.read_text())
            self.assertEqual(json.loads(result.stdout)["receipt"], "CI03_NATIVE_PRIMARY")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--fixture":
        case, target = sys.argv[2:]
        # The command sees its primary only once the actual shell/tee has received it.
        def receipt_text():
            import time
            for _ in range(100):
                if Path(target).exists() and (text := Path(target).read_text()):
                    return text
                time.sleep(0.005)
            return ""
        with ExitStack() as mocks:
            enter_mock_host(mocks, case, receipt_text)
            sys.exit(probe.main(ARGS))
    unittest.main()
