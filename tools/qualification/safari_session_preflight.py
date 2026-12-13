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
import tempfile
import threading
import time
import urllib.error
import urllib.request

if __package__:
    from .safari_simulator_smoke import MODELS, RUNTIME, SAFARI, UID, bound_device, safari_context
else:
    from safari_simulator_smoke import MODELS, RUNTIME, SAFARI, UID, bound_device, safari_context

ERRORS = {"invalid argument", "invalid session id", "no such window", "session not created",
          "timeout", "script timeout", "unknown command", "unknown error", "unsupported operation"}
PAGE = b"<!doctype html><title>Little Leaf synthetic session probe</title>"


class StageError(Exception):
    def __init__(self, stage, cause="UNVERIFIED", *, transport=None):
        self.stage, self.cause = stage, cause
        self.transport = transport


def require(condition, stage):
    if not condition:
        raise StageError(stage)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):
        return None


def wire(port, method, path, body=None, *, timeout=120):
    if not re.fullmatch(r"/(?:status|session(?:/[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_/-]+)?)?)", path):
        raise StageError("WIRE", "UNEXPECTED_ENDPOINT")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with opener.open(req, timeout=timeout) as reply:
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
    except (TimeoutError, urllib.error.URLError) as error:
        underlying = error.reason if isinstance(error, urllib.error.URLError) else error
        transport = "TRANSPORT_FAILURE"
        if isinstance(underlying, ConnectionRefusedError):
            transport = "CONNECTION_REFUSED"
        elif isinstance(underlying, TimeoutError):
            transport = "CONNECTION_TIMEOUT"
        raise StageError("WIRE", "TRANSPORT_FAILURE", transport=transport) from None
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


def run_stages(send, udid, target, *, poll=wait):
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
        require(re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}/probe", target), "LOOPBACK_TARGET")
        response = step("NATIVE_WDA_SESSION", "POST", "/session", {"capabilities": {"alwaysMatch": {
            "platformName": "iOS", "appium:automationName": "XCUITest", "appium:udid": udid,
            "appium:allowProvisioningDeviceRegistration": False,
            "appium:includeSafariInWebviews": True,
            "appium:fullContextList": True,
        }}})
        require(isinstance(response, dict), "NATIVE_WDA_CAPABILITIES")
        candidate_id = response.get("sessionId")
        require(isinstance(candidate_id, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", candidate_id),
                "NATIVE_WDA_CAPABILITIES")
        sid = candidate_id
        caps = response.get("capabilities")
        require(bound_device(caps, udid) and not caps.get("browserName"), "NATIVE_WDA_CAPABILITIES")
        trace.append("NATIVE_WDA_SESSION")
        prefix = "/session/" + sid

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
            matches = sum(view.get("bundleId") == SAFARI for view in values)
            require(matches <= 1, "WEBVIEW_AMBIGUOUS")
            if not matches:
                return None
            selected = safari_context(values)
            require(selected is not None, "WEBVIEW_SCHEMA")
            return selected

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


def command(*parts, timeout=30, env=None):
    try:
        return subprocess.check_output(parts, text=True, stderr=subprocess.DEVNULL,
                                       timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        raise StageError("HOST_COMMAND_FAILED", "TIMED_OUT") from None
    except subprocess.CalledProcessError:
        raise StageError("HOST_COMMAND_FAILED", "NONZERO_EXIT") from None
    except (OSError, subprocess.SubprocessError):
        raise StageError("HOST_COMMAND_FAILED") from None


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


def write_startup_log(path, log, status, exit_code):
    """Retain fixed startup observations before the first WebDriver session."""
    data = log.read(65537).decode("utf-8", errors="replace")
    observations = []
    for line in data[:65536].splitlines():
        if "Attempting to load driver xcuitest" in line:
            observations.append("Appium began loading XCUITest")
        elif "XCUITestDriver has been successfully loaded" in line:
            observations.append("Appium loaded XCUITest")
        elif "Appium REST http interface listener started" in line:
            observations.append("Appium opened the HTTP listener")
        elif "Could not configure Appium server" in line:
            observations.append("Appium could not configure the HTTP listener")
    errors = sorted(set(re.findall(r"\b(?:EADDRINUSE|EACCES|ENOENT|MODULE_NOT_FOUND|ERR_MODULE_NOT_FOUND)\b", data[:65536])))
    output = {"observations": observations, "error_codes": errors, "last_status": status,
              "exit_code": exit_code, "truncated": len(data) > 65536}
    with path.open("x", encoding="utf-8") as retained:
        retained.write(json.dumps(output, sort_keys=True) + "\n")


def disposable_trial(args):
    admit_host(args.approve_disposable_simulator, os.environ, sys.platform, platform.machine())
    appium, environment = approved_tools(args.appium, os.environ)
    startup_log = getattr(args, "startup_log", None)
    if startup_log is not None:
        scratch = pathlib.Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
        require(startup_log.parent.resolve(strict=True) == scratch, "JOB_PRIVATE_STARTUP_LOG_REQUIRED")
    def host(*parts, timeout=30):
        return command(*parts, timeout=timeout, env=environment)
    require(host("xcodebuild", "-version").splitlines() == ["Xcode 26.2", "Build version 17C52"],
            "XCODE_PIN")
    require(host(appium, "--version").strip() == "3.4.0", "APPIUM_PIN")
    drivers = json.loads(host(appium, "driver", "list", "--installed", "--json"))
    require(drivers.get("xcuitest", {}).get("version") == "12.12.2", "XCUITEST_PIN")
    sim = ("xcrun", "simctl")
    booted = lambda: json.loads(host(*sim, "list", "devices", "booted", "--json"))["devices"]
    require(not any(booted().values()), "ISOLATED_HOST_REQUIRED")
    kind = [d["identifier"] for d in json.loads(host(*sim, "list", "devicetypes", "--json"))["devicetypes"]
            if d["name"] == MODELS[args.platform]]
    require(len(kind) == 1, "SIMULATOR_DEVICE_TYPE")
    name = "LittleLeaf-CI03-" + secrets.token_hex(12)
    udid = host(*sim, "create", name, kind[0], RUNTIME).strip()
    require(UID.fullmatch(udid), "NEW_SIMULATOR_ID")
    app = None
    log = None
    cleanup_error = None
    try:
        try:
            host(*sim, "bootstatus", udid, "-b", timeout=210)
        except StageError as error:
            raise StageError("SIMULATOR_BOOT", error.cause) from None
        try:
            running = [(runtime, d) for runtime, devices in booted().items() for d in devices]
        except StageError as error:
            raise StageError("POST_BOOT_INVENTORY", error.cause) from None
        require(len(running) == 1 and running[0][0] == RUNTIME
                and running[0][1].get("state") == "Booted"
                and running[0][1].get("deviceTypeIdentifier") == kind[0]
                and running[0][1].get("name") == name and running[0][1].get("udid") == udid,
                "EXACT_FRESH_SIMULATOR")
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        log = tempfile.TemporaryFile()
        app = subprocess.Popen([appium, "--address", "127.0.0.1", "--port", str(port), "--log-level", "info"],
                               stdout=log, stderr=subprocess.STDOUT, env=environment)
        last_status = "NOT_CHECKED"
        def status():
            nonlocal last_status
            require(app.poll() is None, "LOCAL_APPIUM_EXITED")
            try:
                result = wire(port, "GET", "/status", timeout=1)
            except StageError as error:
                last_status = error.transport or error.cause
                if error.cause == "TRANSPORT_FAILURE":
                    return False
                raise
            ready = isinstance(result, dict) and result.get("ready") is True
            last_status = "READY" if ready else "NOT_READY"
            return ready
        try:
            wait(status, 25, "LOCAL_APPIUM_STATUS")
        finally:
            if startup_log is not None:
                log.seek(0)
                write_startup_log(startup_log, log, last_status, app.poll())
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), LocalProbe) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                target = f"http://127.0.0.1:{server.server_port}/probe"
                output = run_stages(lambda method, route, body: wire(port, method, route, body),
                                    udid, target)
            finally:
                server.shutdown()
    except StageError as error:
        output = {"stage": error.stage, "cause": error.cause, "passed": False, "game_verified": False}
    finally:
        try:
            if app is not None and app.poll() is None:
                app.terminate()
                try:
                    app.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    app.kill()
                    app.wait(timeout=5)
        finally:
            if log is not None:
                log.close()
            with contextlib.suppress(StageError):
                host(*sim, "shutdown", udid)
            try:
                host(*sim, "delete", udid)
            except StageError as error:
                cleanup_error = {"stage": "DISPOSABLE_SIMULATOR_CLEANUP_FAILED", "cause": error.cause}
    if cleanup_error is not None:
        if output["passed"]:
            output.update(cleanup_error, passed=False)
        else:
            output["cleanup"] = cleanup_error
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--appium", required=True, help="Path to provisioned pinned Appium")
    parser.add_argument("--platform", choices=MODELS, required=True)
    parser.add_argument("--startup-log", type=pathlib.Path, help="Sanitized startup log in runner scratch")
    parser.add_argument("--approve-disposable-simulator", action="store_true")
    args = parser.parse_args(argv)
    try:
        output = disposable_trial(args)
    except StageError as error:
        output = {"stage": error.stage, "cause": error.cause, "passed": False, "game_verified": False}
    except (OSError, ValueError, KeyError, TypeError):
        output = {"stage": "HARNESS_SETUP_ERROR", "passed": False, "game_verified": False}
    print(json.dumps(output, sort_keys=True))
    return 0 if output["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
