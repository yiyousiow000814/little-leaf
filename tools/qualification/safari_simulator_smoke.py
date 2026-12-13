#!/usr/bin/env python3
"""Exercise verified ordinary Web bytes in a disposable Apple Simulator Safari profile."""
import argparse
import base64
import hashlib
import http.server
import json
import mimetypes
import os
import pathlib
import re
import secrets
import sys
import struct
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

PROBE = b"""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>isolated WebGL2 preflight</title>"""
CSP = "default-src 'self'; connect-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; worker-src 'self' blob:; frame-src 'none'; object-src 'none'; form-action 'none'; base-uri 'none'"
SWIFT = """import Foundation
import Vision
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
let out = (request.results ?? []).compactMap { r -> [String: Any]? in
  guard let t = r.topCandidates(1).first else { return nil }
  let b = r.boundingBox
  return ["text":t.string,"x":b.midX,"y":1-b.midY]
}
print(String(data: try JSONSerialization.data(withJSONObject:out),encoding:.utf8)!)
"""
SAFARI = "com.apple.mobilesafari"
MODELS = {"iphone": "iPhone 16", "ipad": "iPad Pro 11-inch (M4)"}
RUNTIME = "com.apple.CoreSimulator.SimRuntime.iOS-26-2"
UID = re.compile(r"[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}")
REQUIRED_EXPORT_FILES = {"index.html", "index.js", "index.pck", "index.wasm"}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify_export(web, sha, tree, run, attempt):
    manifest_path = web / "release-manifest.json"
    if manifest_path.is_symlink():
        raise ValueError("Export manifest must be a regular file")
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if (manifest["source_commit"], manifest["source_tree"], manifest["workflow_run"],
            manifest["workflow_attempt"], manifest["packed_smoke"]) != (sha, tree, run, attempt, "passed"):
        raise ValueError("Ordinary Web manifest does not match the expected source, run and attempt")
    if manifest.get("schema_version") != 1:
        raise ValueError("Expected the reviewed ordinary Web manifest schema")
    if manifest.get("toolchain_verification") != "checksum-pinned-official-archives":
        raise ValueError("Expected a checksum-pinned toolchain")
    records = manifest["files"]
    if (not REQUIRED_EXPORT_FILES <= records.keys()
            or {f.name for f in web.iterdir()} != records.keys() | {"release-manifest.json"}):
        raise ValueError("Unexpected ordinary Web export inventory")
    files = {}
    for name, record in records.items():
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
            raise ValueError("Export paths must be flat filenames")
        path = web / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Export must contain regular files")
        data = path.read_bytes()
        if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError(f"Export bytes differ from manifest for {name}")
        files["/" + name] = data
    if any(marker in files["/index.html"] for marker in
           (b"little_leaf_firebase_boot.mjs", b"LittleLeafCloudSettings", b"crazygames-sdk")):
        raise ValueError("Expected the ordinary offline Web export")
    return files, hashlib.sha256(manifest_bytes).hexdigest()


def reopen_point(rows, width, height):
    targets = [row for row in rows if 0 <= row["x"] <= 1 and 0 <= row["y"] < .34
               and re.fullmatch(r"(?:closed\s+)?reopen", row["text"].strip(), re.I)]
    if len(targets) == 1:
        return [round(width * targets[0]["x"]), round(height * targets[0]["y"])]
    return None


def bound_device(capabilities, expected_udid):
    """The driver's selected udid is required; a request echo cannot replace it."""
    if not isinstance(capabilities, dict) or not isinstance(expected_udid, str) or not UID.fullmatch(expected_udid):
        return False
    return all(isinstance(value, str) and value.lower() == expected_udid.lower()
               for value in (capabilities.get("udid"), capabilities.get("appium:udid", expected_udid)))


def bound_safari_capabilities(capabilities, expected_udid):
    if not bound_device(capabilities, expected_udid):
        return False

    def equal(name, expected):
        value = capabilities.get(name)
        return isinstance(value, str) and value.lower() == expected.lower()

    return (
        equal("browserName", "safari") and equal("platformName", "ios")
        and all(name not in capabilities or capabilities[name] in ("26.2", "26.2.0")
                for name in ("platformVersion", "appium:platformVersion"))
        and (equal("automationName", "xcuitest") or equal("appium:automationName", "xcuitest"))
        and all(name not in capabilities or equal(name, "xcuitest")
                for name in ("automationName", "appium:automationName"))
    )


def safari_context(values):
    # fullContextList objects carry the app identity. Legacy ID strings do not.
    if not isinstance(values, list) or not all(isinstance(value, dict) for value in values):
        return None
    matches = [value for value in values if value.get("bundleId") == SAFARI]
    if len(matches) != 1:
        return None
    selected = matches[0].get("id")
    if (not isinstance(selected, str) or not re.fullmatch(r"WEBVIEW_[A-Za-z0-9_.-]{1,128}", selected)
            or sum(value.get("id") == selected for value in values) != 1):
        return None
    return selected


def observed_simulator(inventory, expected_udid, expected_model, *, probe_only=None):
    """Distinguish a disposable instance's name from its canonical device type."""
    if (not isinstance(inventory, dict) or expected_model not in MODELS.values()
            or not isinstance(expected_udid, str) or not UID.fullmatch(expected_udid)):
        return None
    types, groups = inventory.get("devicetypes"), inventory.get("devices")
    if (not isinstance(types, list) or not all(isinstance(device, dict) for device in types)
            or not isinstance(groups, dict) or not all(isinstance(devices, list)
                and all(isinstance(device, dict) for device in devices) for devices in groups.values())):
        return None
    type_ids = [device["identifier"] for device in types
                if device.get("name") == expected_model and isinstance(device.get("identifier"), str)]
    selected = [(runtime, device) for runtime, devices in groups.items()
                for device in devices if device.get("udid") == expected_udid]
    names = [expected_model]
    if type(probe_only) is bool:
        target = next(key for key, model in MODELS.items() if model == expected_model)
        names.append(f"LittleLeaf-CI496-{target}-{'probe' if probe_only else 'full'}")
    if (len(type_ids) != 1 or not type_ids[0] or len(selected) != 1 or selected[0][0] != RUNTIME
            or selected[0][1].get("state") != "Booted" or selected[0][1].get("name") not in names
            or selected[0][1].get("deviceTypeIdentifier") != type_ids[0]):
        return None
    return selected[0][0], type_ids[0]


def safari_session_request(udid, probe_url):
    return {
        "platformName": "iOS", "browserName": "Safari",
        "appium:automationName": "XCUITest", "appium:udid": udid,
        "appium:safariInitialUrl": probe_url, "appium:newCommandTimeout": 180,
        "appium:fullContextList": True,
    }


def cold_reopen(context, mobile, wait, attach, navigate):
    context("NATIVE_APP")
    def in_state(expected):
        # JSON true compares equal to 1 in Python but is not an app state.
        state = mobile("queryAppState", bundleId=SAFARI)
        return type(state) is int and state == expected

    require(in_state(4), "SIM_SAFARI_NOT_FOREGROUND_BEFORE_STOP")
    require(mobile("terminateApp", bundleId=SAFARI) is True, "SIM_SAFARI_STOP_NOT_CONFIRMED")
    wait(lambda: in_state(1), 15, "SIM_SAFARI_STILL_RUNNING")
    mobile("launchApp", bundleId=SAFARI, asAppUnderTest=False)
    wait(lambda: in_state(4), 15, "SIM_SAFARI_NOT_ACTIVE")
    attach()
    navigate("/index.html")


def profile_fingerprint(profile):
    value = 2166136261
    for byte in profile.encode("utf-8"):
        value = ((value ^ byte) * 16777619) & 0xffffffff
    return f"{value:08x}"


def save_witness(snapshot, *, first_read=False):
    """Match one atomic browser snapshot to the actual ordinary controller receipt."""
    if not isinstance(snapshot, dict):
        return None
    ack, events = snapshot.get("ack"), snapshot.get("events")
    if not isinstance(ack, dict) or ack.get("ok") is not True or ack.get("source") != "authority":
        return None
    profile, revision, raw = ack.get("profileId"), ack.get("revision"), ack.get("payload")
    if (not isinstance(profile, str)
            or re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", profile) is None
            or type(revision) is not int or revision < 1 or not isinstance(raw, str)
            or not isinstance(events, list) or not events
            or any(not isinstance(event, dict) or event.get("sequence") != index
                   for index, event in enumerate(events, 1))):
        return None
    profile_tag = profile_fingerprint(profile)

    def matches(event, kind, layer):
        return (event.get("event") == kind and event.get("layer") == layer
                and event.get("profile") == profile_tag and event.get("revision") == revision)

    if first_read:
        reads = [event for event in events if event.get("event") == "read_accepted"
                 and event.get("layer") == "controller"]
        first = reads[0] if len(reads) == 1 else None
        if (first is None or first.get("source") != "authority"
                or not matches(first, "read_accepted", "controller")
                or not any(matches(event, "read_result", "vault") and event.get("source") == "authority"
                           and event["sequence"] < first["sequence"] for event in events)
                or any(event.get("event") in ("save_confirmed", "save_accepted", "platform_controller_accepted")
                       for event in events)):
            return None
    else:
        accepted = next((event for event in events if matches(event, "save_accepted", "controller")), None)
        if accepted is None or not any(matches(event, "save_confirmed", "vault")
                                      and event["sequence"] < accepted["sequence"] for event in events):
            return None
    if any(event.get("event") in ("read_failure", "save_failure") for event in events):
        return None
    try:
        payload = json.loads(raw)
    except ValueError:
        return None
    tutorial = payload.get("tutorial") if isinstance(payload, dict) else None
    if not isinstance(tutorial, dict) or type(tutorial.get("step")) is not int or type(payload.get("operating_open")) is not bool:
        return None
    return {"profile": hashlib.sha256(profile.encode()).hexdigest(), "rev": revision,
            "open": payload["operating_open"], "step": tutorial["step"],
            "payload_sha256": hashlib.sha256(raw.encode()).hexdigest()}


def matches_reopen(opened, restored):
    if (restored is None or restored["profile"] != opened["profile"]
            or not restored["open"] or restored["step"] < opened["step"]
            or restored["rev"] < opened["rev"]):
        return False
    # A legitimate late lifecycle save may advance revision and play-state.
    # Prove byte equality only when the restored revision is the same.
    return restored["rev"] > opened["rev"] or restored["payload_sha256"] == opened["payload_sha256"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--web", type=pathlib.Path, required=True)
    for name in ("sha", "tree", "run", "attempt", "udid"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--platform", choices=MODELS, required=True)
    p.add_argument("--port", type=int, default=4723)
    p.add_argument("--probe-only", action="store_true")
    a = p.parse_args()
    if not (re.fullmatch(r"[0-9a-f]{40}", a.sha) and re.fullmatch(r"[0-9a-f]{40}", a.tree)
            and re.fullmatch(r"[0-9]+", a.run) and re.fullmatch(r"[0-9]+", a.attempt)
            and UID.fullmatch(a.udid)):
        p.error("Expected exact source, run, attempt and simulator UDID")
    if (os.getenv("GITHUB_ACTIONS") != "true" or os.getenv("RUNNER_ENVIRONMENT") != "github-hosted"
            or sys.platform != "darwin"
            or subprocess.check_output(["uname", "-m"], text=True).strip() != "arm64"):
        p.error("Use the approved hosted macOS ARM64 runner")
    inventory = json.loads(subprocess.check_output(
        ["xcrun", "simctl", "list", "--json"], text=True))
    expected = MODELS[a.platform]
    device = observed_simulator(inventory, a.udid, expected, probe_only=a.probe_only)
    if device is None:
        p.error("Expected the matching booted iOS 26.2 simulator type")
    runtime, device_type = device
    files, manifest_sha = verify_export(a.web.resolve(), a.sha, a.tree, a.run, a.attempt)
    report = {
        "evidence": "Apple Simulator Mobile Safari only", "physical_device": False,
        "hosting_or_auth": False, "platform": a.platform, "model": expected,
        "runtime": runtime, "device_type_identifier": device_type, "source": a.sha, "tree": a.tree,
        "workflow_run": a.run, "workflow_attempt": a.attempt,
        "export_manifest_sha256": manifest_sha,
    }

    class Local(http.server.BaseHTTPRequestHandler):
        def log_message(self,*_): pass
        def do_GET(self):
            u=urllib.parse.urlsplit(self.path)
            data = files.get(u.path)
            if u.path != "/probe" and data is None:
                return self.send_error(404)
            if data is not None:
                suffix = pathlib.PurePosixPath(u.path).suffix
                content = {".wasm": "application/wasm", ".js": "text/javascript",
                           ".mjs": "text/javascript"}.get(
                               suffix, mimetypes.guess_type(u.path)[0] or "application/octet-stream")
            else:
                data, content = PROBE, "text/html"
            self.send_response(200)
            self.send_header("Content-Type",content)
            self.send_header("Content-Length",str(len(data)))
            self.send_header("Content-Security-Policy",CSP)
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(data)
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Local)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin=f"http://127.0.0.1:{server.server_port}"
    wd=f"http://127.0.0.1:{a.port}"
    sid=None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def wire(method,path,body=None):
        req=urllib.request.Request(wd+path,method=method,data=None if body is None else json.dumps(body).encode(),headers={"Content-Type":"application/json"})
        try:
            with opener.open(req,timeout=120) as response: result=json.load(response)
        except urllib.error.HTTPError as e:
            data=json.loads(e.read()).get("value",{})
            raise RuntimeError("WebDriver "+str(e.code)+" "+str(data.get("error","unknown"))) from None
        return result.get("value")
    def post(path,body): return wire("POST","/session/"+sid+path,body)
    def get(path): return wire("GET","/session/"+sid+path)
    def js(script,*args): return post("/execute/sync",{"script":script,"args":args})
    def mobile(command,**args): return js("mobile: "+command,args)
    def wait(fn,timeout,label):
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            result=fn()
            if result: return result
            time.sleep(.3)
        raise RuntimeError(label)
    def safari():
        return safari_context(get("/contexts"))
    def context(name):
        post("/context", {"name": name})

    def attach():
        context(wait(safari, 25, "SIM_SAFARI_CONTEXT_UNAVAILABLE"))
        mobile("startAutomationSession")

    def nav(path):
        post("/url",{"url":origin+path})
        require(get("/url") == origin + path, "SIM_WRONG_NAVIGATION_URL")
    def boot():
        info=js("""const pending=document.getElementById('status');
          const ack=JSON.parse(window.__littleLeafVault?.bootJson||'null');
          const canvas=document.getElementById('canvas');
          const firstRead=globalThis.LittleLeafSaveLog?.snapshot().find(
             e=>e.event==='read_accepted'&&e.layer==='controller');
          return {notice:pending?.dataset.mode==='notice',
           ready:!pending && ack?.ok && canvas?.width>0 && canvas?.height>0
             && typeof firstRead?.source==='string' && firstRead.source.length>0,
           source:firstRead?.source};""")
        if info and info["notice"]: raise RuntimeError("SIM_GAME_BOOT_NOTICE")
        return info if info and info["ready"] else None
    def save(first_read=False):
        if first_read:
            # The production opening Promise retains the first authority result.
            # bootJson is mutable and can instead report a later autosave.
            snapshot = post("/execute/async", {"script": """
              const done=arguments[arguments.length-1], vault=window.__littleLeafVault;
              if (!vault || typeof vault.boot!=='function') { done(null); return; }
              vault.boot().then(ack=>done({ack,events:globalThis.LittleLeafSaveLog?.snapshot()||[]}),
                                ()=>done(null));
            """, "args": []})
        else:
            snapshot = js("""const vault=JSON.parse(window.__littleLeafVault?.bootJson||'null');
              return {ack:vault,events:globalThis.LittleLeafSaveLog?.snapshot()||[]};""")
        return save_witness(snapshot, first_read=first_read)
    def text_point(temp):
        frame=base64.b64decode(get("/screenshot"),validate=True)
        require(frame[:8] == b"\x89PNG\r\n\x1a\n" and len(frame) >= 24, "SIM_INVALID_SCREENSHOT")
        wp,hp=struct.unpack(">II",frame[16:24])
        viewport=js("return {w:innerWidth,h:innerHeight,zoom:visualViewport.scale};")
        w,h=viewport["w"],viewport["h"]
        if not (w>0 and h>0 and viewport["zoom"]==1 and abs(wp/w-hp/h)<.035):
            raise RuntimeError("SIM_SCREENSHOT_VIEWPORT_UNPROVEN")
        f=temp/"shot.png"; f.write_bytes(frame)
        rows=json.loads(subprocess.check_output([str(temp/"ocr"),str(f)],timeout=12))
        return reopen_point(rows, w, h)
    try:
        stage="SIM_SESSION_CREATE_FAILED"
        request = safari_session_request(a.udid, origin + "/probe")
        r = wire("POST", "/session", {"capabilities": {"alwaysMatch": request}})
        stage="SIM_SESSION_CAPABILITIES_INVALID"
        candidate_sid = r.get("sessionId") if isinstance(r, dict) else None
        require(isinstance(candidate_sid, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", candidate_sid), stage)
        sid = candidate_sid
        require(bound_safari_capabilities(r.get("capabilities"), a.udid), stage)
        stage = "SIM_INITIAL_CONTEXT_FAILED"
        attach()
        report["session_target_and_safari_bundle_verified"] = True
        stage="SIM_LOOPBACK_PROBE_FAILED"
        try: nav("/probe")
        except (RuntimeError, AssertionError) as error: raise RuntimeError("SIM_LOOPBACK_NAVIGATION_FAILED") from error
        if not js("return location.origin===arguments[0] && document.title==='isolated WebGL2 preflight' && isSecureContext;",origin):
            raise RuntimeError("SIM_LOOPBACK_NOT_TRUSTWORTHY")
        stage="SIM_WEBGL2_PROBE_COMMAND_FAILED"
        gl=js("""const c=document.createElement('canvas'); c.width=c.height=2;
          const g=c.getContext('webgl2'); if(!g)return false;
          g.clearColor(1,0,0,1);g.clear(g.COLOR_BUFFER_BIT);const b=new Uint8Array(4);
          g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);
          return b[0]===255&&b[1]===0&&b[2]===0&&b[3]===255;""")
        if not gl: raise RuntimeError("SIM_WEBGL2_UNAVAILABLE")
        report["webgl2_read_pixels"] = True
        if a.probe_only:
            print(json.dumps(report))
            return
        stage="SIM_GAME_NAVIGATION_FAILED"
        nav("/index.html")
        stage="SIM_FRESH_SOURCE_INVALID"
        require(wait(boot, 75, "SIM_GAME_FIRST_FRAME_TIMEOUT").get("source") == "fresh", stage)
        stage="SIM_FRESH_SAVE_READ_FAILED"
        closed=wait(lambda:(s if (s:=save()) and not s["open"] and s["step"]==0 else None),60,"SIM_FRESH_AUTOSAVE_TIMEOUT")
        stage="SIM_OBSERVER_SETUP_FAILED"
        token=secrets.token_urlsafe()
        js("""const p=window.__llQaObserve={n:arguments[0], taps:[]};
          for(const name of ['pointerdown','touchstart'])
            document.addEventListener(name,e=>p.taps.push(
              {touch:e.pointerType==='touch'||name==='touchstart',
               trusted:e.isTrusted, canvas:e.target?.id==='canvas'}),{capture:true,passive:true});""",token)
        stage="SIM_SCREENSHOT_OR_OCR_FAILED"
        with tempfile.TemporaryDirectory(prefix="little-leaf-safari-ocr-") as td:
            temp=pathlib.Path(td);(temp/"ocr.swift").write_text(SWIFT)
            subprocess.run(["xcrun","swiftc",str(temp/"ocr.swift"),"-o",str(temp/"ocr")],check=True,timeout=45)
            x,y=wait(lambda:text_point(temp),30,"SIM_HUD_TOUCH_CUE_NOT_FOUND")
        stage="SIM_TOUCH_ACTION_COMMAND_FAILED"
        post("/actions",{"actions":[{"type":"pointer","id":"finger","parameters":{"pointerType":"touch"},"actions":[{"type":"pointerMove","duration":0,"origin":"viewport","x":x,"y":y},{"type":"pointerDown","button":0},{"type":"pause","duration":45},{"type":"pointerUp","button":0}]}]})
        stage="SIM_TRUSTED_CANVAS_TOUCH_MISSING"
        require(js("return window.__llQaObserve.taps.some(e=>e.trusted&&e.touch&&e.canvas);"), stage)
        stage="SIM_OPENED_SAVE_READ_FAILED"
        opened=wait(lambda:(s if (s:=save()) and s["profile"]==closed["profile"]
                              and s["open"] and s["step"]==1 and s["rev"]>closed["rev"] else None),
                    35,"SIM_TOUCH_DID_NOT_OPEN_WITH_ACCEPTED_SAVE")
        report["trusted_touch_and_durable_open"]=True
        stage = "SIM_COLD_REOPEN_FAILED"
        cold_reopen(context, mobile, wait, attach, nav)
        reopened = wait(boot, 75, "SIM_REOPEN_TIMEOUT")
        stage = "SIM_FIRST_AUTHORITY_READ_UNPROVEN"
        result = save(first_read=True)
        require(result is not None and reopened.get("source") == "authority", stage)
        stage = "SIM_REOPEN_STATE_MISMATCH"
        require(js("return window.__llQaObserve?.n !== arguments[0];", token), stage)
        require(matches_reopen(opened, result), stage)
        report["same_synthetic_profile_cold_reopened"] = True
        report["restored_witness"] = {
            "opened_revision": opened["rev"], "restored_revision": result["rev"],
            "opened_payload_sha256": opened["payload_sha256"], "restored_payload_sha256": result["payload_sha256"],
            "comparison": "exact-revision-payload" if result["rev"] == opened["rev"] else "later-authority-open-and-tutorial-state",
        }
        print(json.dumps(report))
    except Exception as error:
        exact = str(error) if isinstance(error, RuntimeError) else ""
        if re.fullmatch(r"SIM_[A-Z0-9_]+", exact):
            stage = exact
        print(stage, file=sys.stderr)
        raise SystemExit(1) from None
    finally:
        if sid:
            try: wire("DELETE","/session/"+sid)
            except Exception: pass
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    main()
