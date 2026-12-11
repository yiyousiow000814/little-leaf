#!/usr/bin/env python3
"""Opt-in native-first Appium stage diagnosis, not game acceptance."""
import argparse
import contextlib
import http.server
import json
import os
import pathlib
import platform
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

SAFARI = "com.apple.mobilesafari"
RUNTIME = "com.apple.CoreSimulator.SimRuntime.iOS-26-2"
MODELS = {"iphone": "iPhone 16", "ipad": "iPad Pro 11-inch (M4)"}
UID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
ERRORS = {"invalid argument", "invalid session id", "no such window", "session not created",
          "timeout", "script timeout", "unknown command", "unknown error", "unsupported operation"}
PAGE = b"<!doctype html><title>Little Leaf synthetic session probe</title>"


class StageError(Exception):
    def __init__(self, stage, cause="UNVERIFIED"):
        self.stage, self.cause = stage, cause


def require(condition, stage):
    if not condition:
        raise StageError(stage)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        return None


def wire(port, method, path, body=None):
    if not re.fullmatch(r"/(?:status|session(?:/[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_/-]+)?)?)", path):
        raise StageError("WIRE", "UNEXPECTED_ENDPOINT")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with opener.open(req, timeout=120) as reply:
            response = reply.read(262145)
            if len(response) > 262144:
                raise StageError("WIRE", "W3C_REPLY_TOO_LARGE")
            result = json.loads(response)
            if not isinstance(result, dict) or "value" not in result:
                raise StageError("WIRE", "UNRECOGNIZED_W3C_REPLY")
            if isinstance(result["value"], dict) and result["value"].get("error"):
                raise StageError("WIRE", "UNEXPECTED_SUCCESS_ENVELOPE")
            return result["value"]
    except urllib.error.HTTPError as error:
        known = None
        if 400 <= error.code <= 599:
            try:
                result = json.loads(error.read(32768))
                value = result.get("value", {})
                name = value.get("error")
                known = name if isinstance(name, str) and name in ERRORS else None
            except (OSError, ValueError, TypeError, AttributeError):
                pass
        label = known.upper().replace(" ", "_") if known else "UNCLASSIFIED"
        raise StageError("WIRE", f"HTTP_{error.code}_{label}") from None
    except (TimeoutError, urllib.error.URLError):
        raise StageError("WIRE", "TRANSPORT_FAILURE") from None
    except (ValueError, UnicodeError, OSError):
        raise StageError("WIRE", "INVALID_RESPONSE") from None


def wait(predicate, timeout, stage):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(0.25)
    raise StageError(stage, "TIMED_OUT")


def run_stages(send, udid, target, *, native_wda_only=False, poll=wait):
    """No browser mode in the session request; track the earliest failed stage."""
    trace = []
    sid = None

    def step(stage, method, path, payload=None):
        try:
            return send(method, path, payload)
        except StageError as error:
            raise StageError(stage, error.cause) from None

    try:
        require(isinstance(udid, str) and UID.fullmatch(udid), "SIMULATOR_TARGET")
        if not native_wda_only:
            require(re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}/probe", target), "LOOPBACK_TARGET")
        requested = {
            "platformName": "iOS", "appium:automationName": "XCUITest", "appium:udid": udid,
            "appium:allowProvisioningDeviceRegistration": False,
        }
        if not native_wda_only:
            requested.update({"appium:includeSafariInWebviews": True, "appium:fullContextList": True})
        response = step("NATIVE_WDA_SESSION", "POST", "/session", {"capabilities": {"alwaysMatch": requested}})
        require(isinstance(response, dict), "NATIVE_WDA_CAPABILITIES")
        candidate_id = response.get("sessionId")
        require(isinstance(candidate_id, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", candidate_id),
                "NATIVE_WDA_CAPABILITIES")
        sid = candidate_id
        caps = response.get("capabilities")
        require(isinstance(caps, dict), "NATIVE_WDA_CAPABILITIES")
        target_uid = caps.get("appium:udid", caps.get("udid"))
        require(isinstance(target_uid, str) and target_uid.lower() == udid.lower()
                and not caps.get("browserName"), "NATIVE_WDA_CAPABILITIES")
        trace.append("NATIVE_WDA_SESSION")
        prefix = "/session/" + sid
        if native_wda_only:
            # A failure must not count as successful cleanup or issue a second DELETE.
            sid = None
            step("NATIVE_WDA_SESSION_DELETE", "DELETE", prefix)
            trace.append("NATIVE_WDA_SESSION_DELETE")
            return {"stage": "NATIVE_WDA_STAGE_ONLY", "passed": True,
                    "game_verified": False, "trace": trace}

        def mobile(stage, command, **kwargs):
            return step(stage, "POST", prefix + "/execute/sync",
                        {"script": "mobile: " + command, "args": [kwargs]})

        mobile("SAFARI_LAUNCH", "launchApp", bundleId=SAFARI, asAppUnderTest=False)
        trace.append("SAFARI_LAUNCH")
        poll(lambda: mobile("SAFARI_FOREGROUND", "queryAppState", bundleId=SAFARI) == 4,
             15, "SAFARI_FOREGROUND")
        trace.append("SAFARI_FOREGROUND")

        def unique_view():
            values = step("WEBVIEW_DISCOVERY", "GET", prefix + "/contexts")
            require(isinstance(values, list), "WEBVIEW_DISCOVERY")
            require(all(isinstance(view, dict) for view in values), "WEBVIEW_SCHEMA")
            found = [view["id"] for view in values if view.get("bundleId") == SAFARI
                     and isinstance(view.get("id"), str) and view["id"].startswith("WEBVIEW_")]
            require(len(found) <= 1, "WEBVIEW_AMBIGUOUS")
            return found[0] if found else None

        context = poll(unique_view, 25, "WEBVIEW_DISCOVERY")
        trace.append("WEBVIEW_DISCOVERY")
        step("WEBVIEW_SWITCH", "POST", prefix + "/context", {"name": context})
        trace.append("WEBVIEW_SWITCH")
        mobile("WEBKIT_AUTOMATION", "startAutomationSession")
        trace.append("WEBKIT_AUTOMATION")
        step("LOOPBACK_NAVIGATION", "POST", prefix + "/url", {"url": target})
        trace.append("LOOPBACK_NAVIGATION")
        require(step("LOOPBACK_READBACK", "GET", prefix + "/url") == target, "LOOPBACK_READBACK")
        require(step("LOOPBACK_READBACK", "POST", prefix + "/execute/sync",
                     {"script": "return document.title;", "args": []})
                == "Little Leaf synthetic session probe", "LOOPBACK_READBACK")
        trace.append("LOOPBACK_READBACK")
        return {"stage": "LOOPBACK_STAGE_ONLY", "passed": True, "game_verified": False, "trace": trace}
    except StageError as error:
        return {"stage": error.stage, "cause": error.cause, "passed": False,
                "game_verified": False, "trace": trace}
    finally:
        if sid is not None:
            with contextlib.suppress(StageError):
                send("DELETE", "/session/" + sid, None)


def command(stage, *parts, timeout=30, env=None):
    try:
        return subprocess.check_output(parts, text=True, stderr=subprocess.DEVNULL,
                                       timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        raise StageError(stage, "TIMED_OUT") from None
    except subprocess.CalledProcessError:
        raise StageError(stage, "NONZERO_EXIT") from None
    except OSError:
        raise StageError(stage, "LAUNCH_FAILED") from None


def admit_host(confirm, environment, os_name, machine):
    require(confirm and environment.get("GITHUB_ACTIONS") == "true"
            and environment.get("RUNNER_ENVIRONMENT") == "github-hosted"
            and os_name == "darwin" and machine == "arm64", "APPROVED_HOST_REQUIRED")


def approved_tools(path, environment):
    """Require job-private preprovisioning; version checks are not a package lock."""
    require(all(environment.get(key) for key in ("RUNNER_TEMP", "APPIUM_HOME",
                "HOME", "PATH", "TMPDIR", "DEVELOPER_DIR")), "JOB_TOOL_ENVIRONMENT")
    scratch = pathlib.Path(environment["RUNNER_TEMP"]).resolve(strict=True)
    binary = pathlib.Path(path).resolve(strict=True)
    home = pathlib.Path(environment["APPIUM_HOME"]).resolve(strict=True)
    require(scratch.is_dir() and home.is_dir() and binary.is_file()
            and home != scratch and home.is_relative_to(scratch)
            and binary.is_relative_to(scratch), "JOB_PRIVATE_TOOLS_REQUIRED")
    retained = {key: environment[key] for key in
                ("HOME", "PATH", "TMPDIR", "DEVELOPER_DIR", "LANG") if key in environment}
    return str(binary), dict(retained, APPIUM_HOME=str(home))


class LocalProbe(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        if self.path != "/probe":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Security-Policy", "default-src 'none'")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(PAGE)))
        self.end_headers()
        self.wfile.write(PAGE)


def failure(error):
    if isinstance(error, StageError):
        return {"stage": error.stage, "cause": error.cause, "passed": False,
                "game_verified": False}
    return {"stage": "HARNESS_ERROR", "cause": "UNVERIFIED", "passed": False,
            "game_verified": False}


def disposable_trial(args, *, primary_ready):
    cleanup = {"stage": "DISPOSABLE_SIMULATOR_CLEANUP_NOT_STARTED", "passed": None}
    app = None
    udid = None
    sim = ("xcrun", "simctl")
    try:
        admit_host(args.approve_disposable_simulator, os.environ, sys.platform, platform.machine())
        appium, environment = approved_tools(args.appium, os.environ)

        def host(stage, *parts, timeout=30):
            return command(stage, *parts, timeout=timeout, env=environment)

        require(host("XCODE_VERSION", "xcodebuild", "-version").splitlines()
                == ["Xcode 26.2", "Build version 17C52"], "XCODE_PIN")
        require(host("APPIUM_VERSION", appium, "--version").strip() == "3.4.0", "APPIUM_PIN")
        drivers = json.loads(host("APPIUM_DRIVER_LIST", appium, "driver", "list", "--installed", "--json"))
        require(drivers.get("xcuitest", {}).get("version") == "12.12.2", "XCUITEST_PIN")

        def booted(stage):
            return json.loads(host(stage, *sim, "list", "devices", "booted", "--json"))["devices"]

        require(not any(booted("INITIAL_BOOTED_SIMULATORS").values()), "ISOLATED_HOST_REQUIRED")
        kind = [d["identifier"] for d in json.loads(
            host("SIMULATOR_DEVICE_TYPES", *sim, "list", "devicetypes", "--json"))["devicetypes"]
            if d["name"] == MODELS[args.platform]]
        require(len(kind) == 1, "SIMULATOR_DEVICE_TYPE")
        name = "LittleLeaf-CI03-" + secrets.token_hex(12)
        created = host("SIMULATOR_CREATE", *sim, "create", name, kind[0], RUNTIME).strip()
        require(UID.fullmatch(created), "NEW_SIMULATOR_ID")
        udid = created
        host("SIMULATOR_BOOT_STATUS", *sim, "bootstatus", udid, "-b", timeout=210)
        running = [(runtime, d) for runtime, devices in booted("SIMULATOR_BOOTED_IDENTITY").items()
                   for d in devices]
        require(len(running) == 1 and running[0][0] == RUNTIME
                and running[0][1].get("name") == name and running[0][1].get("udid") == udid,
                "EXACT_FRESH_SIMULATOR")
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        app = subprocess.Popen([appium, "--address", "127.0.0.1", "--port", str(port), "--log-level", "error"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=environment)

        def status():
            require(app.poll() is None, "LOCAL_APPIUM_EXITED")
            try:
                result = wire(port, "GET", "/status")
            except StageError as error:
                if error.cause == "TRANSPORT_FAILURE":
                    return False
                raise
            return isinstance(result, dict) and result.get("ready") is True

        wait(status, 25, "LOCAL_APPIUM_STATUS")
        if args.native_wda_only:
            primary = run_stages(lambda method, route, body: wire(port, method, route, body),
                                 udid, None, native_wda_only=True)
        else:
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), LocalProbe) as server:
                threading.Thread(target=server.serve_forever, daemon=True).start()
                try:
                    target = f"http://127.0.0.1:{server.server_port}/probe"
                    primary = run_stages(lambda method, route, body: wire(port, method, route, body),
                                         udid, target)
                finally:
                    server.shutdown()
    except Exception as error:
        primary = failure(error)

    # Bound the evidence to a completed primary phase, before running teardown.
    # The final aggregate below still fails closed if teardown is interrupted.
    try:
        primary_ready(primary)
    finally:
        if udid is not None:
            cleanup = finish_trial(app, host, sim, udid)
    return primary, cleanup


def finish_trial(app, host, sim, udid):
    stages = {"appium_stop": {"passed": None}, "simulator_shutdown": {"passed": False},
              "simulator_delete": {"passed": False}}
    try:
        if app is not None:
            if app.poll() is None:
                app.terminate()
                try:
                    app.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    app.kill()
                    app.wait(timeout=5)
            stages["appium_stop"] = {"passed": True}
    except Exception:
        stages["appium_stop"] = {"passed": False, "cause": "APP_STOP_FAILED"}
    for label, verb in (("simulator_shutdown", "shutdown"), ("simulator_delete", "delete")):
        try:
            host(label.upper(), *sim, verb, udid)
            stages[label] = {"passed": True}
        except StageError as error:
            stages[label] = {"passed": False, "cause": error.cause}
        except Exception:
            stages[label] = {"passed": False, "cause": "UNVERIFIED"}
    # As in the previous probe, successful deletion subsumes a failed/no-op shutdown.
    passed = stages["appium_stop"]["passed"] is not False and stages["simulator_delete"]["passed"]
    return {"stage": "DISPOSABLE_SIMULATOR_CLEANUP_PASSED" if passed
            else "DISPOSABLE_SIMULATOR_CLEANUP_FAILED", "passed": passed, **stages}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appium", required=True, help="Path to provisioned pinned Appium")
    parser.add_argument("--platform", choices=MODELS, required=True)
    parser.add_argument("--approve-disposable-simulator", action="store_true")
    parser.add_argument("--native-wda-only", action="store_true", required=True,
                        help="Stop after the isolated native session and teardown; never launch Safari.")
    args = parser.parse_args(argv)
    def primary_ready(receipt):
        print(json.dumps({"receipt": "CI03_NATIVE_PRIMARY", **receipt}, sort_keys=True), flush=True)

    primary, cleanup = disposable_trial(args, primary_ready=primary_ready)
    passed = primary["passed"] and cleanup["passed"] is True
    print(json.dumps({"receipt": "CI03_NATIVE_FINAL", "passed": passed, "game_verified": False,
                      "primary": primary, "cleanup": cleanup}, sort_keys=True), flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
