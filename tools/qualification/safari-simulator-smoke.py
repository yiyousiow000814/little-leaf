#!/usr/bin/env python3
"""Private Apple Simulator Mobile Safari diagnostic. Start pinned Appium separately."""
import argparse, base64, functools, hashlib, http.server, json, mimetypes, pathlib, re, secrets
import struct, subprocess, tempfile, threading, time, urllib.error, urllib.parse, urllib.request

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
p=argparse.ArgumentParser()
p.add_argument("--web",type=pathlib.Path,required=True)
p.add_argument("--sha",required=True)
p.add_argument("--udid",required=True)
p.add_argument("--platform",choices=["iphone","ipad"],required=True)
p.add_argument("--port",type=int,default=4723)
a=p.parse_args()
report={"evidence":"Apple Simulator Mobile Safari only","physical_device":False,"hosting_or_auth":False,"platform":a.platform}
web=a.web.resolve()
manifest=json.loads((web/"release-manifest.json").read_text())
assert re.fullmatch("[0-9a-f]{40}",a.sha) and manifest["source_commit"]==a.sha
assert re.fullmatch("[A-Fa-f0-9-]{36}",a.udid)
assert subprocess.check_output(["uname","-m"],text=True).strip()=="arm64"
inventory=json.loads(subprocess.check_output(["xcrun","simctl","list","devices","booted","--json"],text=True))
expected="iPhone 16" if a.platform=="iphone" else "iPad Pro 11-inch (M4)"
selected=[(runtime,d) for runtime, devices in inventory["devices"].items() for d in devices if d["udid"]==a.udid and d["name"]==expected]
assert len(selected)==1 and selected[0][1]["state"]=="Booted","Unexpected real/simulator device identity"
report["runtime"]=selected[0][0]
files={}
for name, record in manifest["files"].items():
    f=web/name
    assert re.fullmatch(r"[A-Za-z0-9._/-]+",name) and f.resolve().is_relative_to(web)
    assert f.is_file() and not f.is_symlink()
    assert hashlib.file_digest(f.open("rb"),"sha256").hexdigest()==record["sha256"],name
    files["/"+name]=f
assert "/index.html" in files and "/index.pck" in files and "/index.wasm" in files
html=files["/index.html"].read_text()
assert not any(s in html for s in ["little_leaf_firebase_boot.mjs","LittleLeafCloudSettings","crazygames-sdk"])
class Local(http.server.BaseHTTPRequestHandler):
    def log_message(self,*_): pass
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path)
        f=files.get(u.path)
        if u.path!="/probe" and not f: return self.send_error(404)
        if f:
            data=f.read_bytes()
            content={".wasm":"application/wasm",".js":"text/javascript",".mjs":"text/javascript"}.get(f.suffix,mimetypes.guess_type(f.name)[0] or "application/octet-stream")
        else: data, content=PROBE,"text/html"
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
    values=get("/contexts")
    webctx=[v for v in values if isinstance(v,str) and v.startswith("WEBVIEW")]
    return webctx[0] if len(webctx)==1 else None
def nav(path):
    post("/url",{"url":origin+path})
    assert get("/url")==origin+path
def boot():
    info=js("""const pending=document.getElementById('status');
      const ack=JSON.parse(window.__littleLeafVault?.bootJson||'null');
      return {notice:pending?.dataset.mode==='notice', ready:!pending && ack?.ok,
       fresh:globalThis.LittleLeafSaveLog?.snapshot().some(e=>e.event==='read_accepted'&&e.layer==='controller'&&e.source==='fresh')};""")
    if info and info["notice"]: raise RuntimeError("SIM_GAME_BOOT_NOTICE")
    return info if info and info["ready"] else None
def save():
    return js("""const a=JSON.parse(window.__littleLeafVault?.bootJson||'null');
      const p=a?.payload?JSON.parse(a.payload):null;
      return a?.ok&&p?{profile:a.profileId,rev:a.revision,open:p.operating_open,step:p.tutorial?.step}:null;""")
def text_point(temp):
    frame=base64.b64decode(get("/screenshot"),validate=True)
    assert frame[:8]==b"\x89PNG\r\n\x1a\n"
    wp,hp=struct.unpack(">II",frame[16:24])
    viewport=js("return {w:innerWidth,h:innerHeight,zoom:visualViewport.scale};")
    w,h=viewport["w"],viewport["h"]
    if not (w>0 and h>0 and viewport["zoom"]==1 and abs(wp/w-hp/h)<.035):
        raise RuntimeError("SIM_SCREENSHOT_VIEWPORT_UNPROVEN")
    f=temp/"shot.png"; f.write_bytes(frame)
    rows=json.loads(subprocess.check_output([str(temp/"ocr"),str(f)],timeout=12))
    targets=[r for r in rows if 0 <= r["x"] <= 1 and 0 <= r["y"] < .34
             and re.fullmatch(r"closed(?:\s+reopen)?|reopen",r["text"].strip(),re.I)]
    if len(targets)!=1: return None
    return [round(w*targets[0]["x"]),round(h*targets[0]["y"])]
SAFARI="com.apple.mobilesafari"
SETTINGS="com.apple.Preferences"
try:
    stage="SIM_SESSION_CREATE_FAILED"
    r=wire("POST","/session",{"capabilities":{"alwaysMatch":{"platformName":"iOS","browserName":"Safari","appium:automationName":"XCUITest","appium:udid":a.udid,"appium:safariInitialUrl":origin+"/probe","appium:newCommandTimeout":180}}})
    stage="SIM_SESSION_CAPABILITIES_INVALID"
    sid=r["sessionId"]
    assert r["capabilities"].get("browserName","").lower()=="safari"
    stage="SIM_INITIAL_CONTEXT_FAILED"
    ctx=wait(safari,25,"SIM_SAFARI_CONTEXT_UNAVAILABLE")
    post("/context",{"name":ctx})
    stage="SIM_WEBKIT_AUTOMATION_SESSION_FAILED"
    mobile("startAutomationSession")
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
    report["webgl2_read_pixels"]=True
    stage="SIM_GAME_NAVIGATION_FAILED"
    nav("/index.html")
    stage="SIM_FRESH_SOURCE_INVALID"
    assert wait(boot,75,"SIM_GAME_FIRST_FRAME_TIMEOUT")["fresh"],"Not a fresh disposable profile"
    stage="SIM_FRESH_SAVE_READ_FAILED"
    closed=wait(lambda:(s if (s:=save()) and not s["open"] and s["step"]==0 else None),60,"SIM_FRESH_AUTOSAVE_TIMEOUT")
    stage="SIM_OBSERVER_SETUP_FAILED"
    token=secrets.token_urlsafe()
    js("""const n=arguments[0], p=window.__llQaObserve={n, events:[], taps:[]};
      for(const name of ['visibilitychange','pagehide','pageshow'])
        (name==='visibilitychange'?document:window).addEventListener(name, e=>p.events.push(
          {event:name, state:document.visibilityState, trusted:e.isTrusted, at:Date.now()}),true);
      for(const name of ['pointerdown','touchstart'])
        document.addEventListener(name,e=>p.taps.push(
          {event:name, touch:e.pointerType==='touch'||name==='touchstart', trusted:e.isTrusted, canvas:e.target?.id==='canvas'}),{capture:true,passive:true});""",token)
    stage="SIM_SCREENSHOT_OR_OCR_FAILED"
    with tempfile.TemporaryDirectory(prefix="little-leaf-safari-ocr-") as td:
        temp=pathlib.Path(td);(temp/"ocr.swift").write_text(SWIFT)
        subprocess.run(["xcrun","swiftc",str(temp/"ocr.swift"),"-o",str(temp/"ocr")],check=True,timeout=45)
        x,y=wait(lambda:text_point(temp),30,"SIM_HUD_TOUCH_CUE_NOT_FOUND")
    stage="SIM_TOUCH_ACTION_COMMAND_FAILED"
    post("/actions",{"actions":[{"type":"pointer","id":"finger","parameters":{"pointerType":"touch"},"actions":[{"type":"pointerMove","duration":0,"origin":"viewport","x":x,"y":y},{"type":"pointerDown","button":0},{"type":"pause","duration":45},{"type":"pointerUp","button":0}]}]})
    stage="SIM_TRUSTED_CANVAS_TOUCH_MISSING"
    assert js("return window.__llQaObserve.taps.some(e=>e.trusted&&e.touch&&e.canvas);"),"No genuine trusted canvas touch"
    stage="SIM_OPENED_SAVE_READ_FAILED"
    opened=wait(lambda:(s if (s:=save()) and s["open"] and s["step"]==1 and s["rev"]>closed["rev"] else None),35,"SIM_TOUCH_DID_NOT_OPEN")
    report["trusted_touch_and_durable_open"]=True
    stage="SIM_NATIVE_CONTEXT_FAILED"
    post("/context",{"name":"NATIVE_APP"})
    stage="SIM_HOME_BUTTON_FAILED"
    mobile("pressButton",name="home")
    stage="SIM_SETTINGS_LAUNCH_COMMAND_FAILED"
    mobile("launchApp",bundleId=SETTINGS,asAppUnderTest=False)
    wait(lambda:(mobile("activeAppInfo") or {}).get("bundleId")==SETTINGS,15,"SIM_APP_SWITCH_NO_SETTINGS")
    wait(lambda:mobile("queryAppState",bundleId=SAFARI) in (2,3),12,"SIM_SAFARI_NOT_BACKGROUND")
    time.sleep(1)
    stage="SIM_SAFARI_ACTIVATE_COMMAND_FAILED"
    mobile("activateApp",bundleId=SAFARI)
    wait(lambda:(mobile("activeAppInfo") or {}).get("bundleId")==SAFARI,15,"SIM_SAFARI_NOT_ACTIVE")
    stage="SIM_RETURN_WEB_CONTEXT_FAILED"
    post("/context",{"name":wait(safari,20,"SIM_SAFARI_CONTEXT_LOST")})
    stage="SIM_FOREGROUND_URL_CHANGED"
    assert get("/url")==origin+"/index.html","Wrong document on foreground"
    def transitioned():
        events=js("return window.__llQaObserve || null;")
        if not events or events["n"]!=token: raise RuntimeError("SIM_DOCUMENT_WAS_REPLACED")
        trusted=[e for e in events["events"] if e["trusted"]]
        hidden=[e for e in trusted if e["state"]=="hidden"]
        if hidden and any(e["state"]=="visible" and e["at"]>=hidden[0]["at"] for e in trusted): return hidden[0]["at"]
    stage="SIM_TRANSITION_OBSERVATION_FAILED"
    hidden_at=wait(transitioned,20,"SIM_TRUSTED_HIDDEN_VISIBLE_NOT_OBSERVED")
    report["same_document_native_app_switch"]=True
    stage="SIM_POST_HIDE_SAVE_LOG_READ_FAILED"
    report["save_confirmation_observed_after_hidden"]=js("""return LittleLeafSaveLog.snapshot().some(e=>
      e.event==='save_confirmed' && e.layer==='vault' && e.revision>arguments[1] && Date.parse(e.timestamp)>=arguments[0]);""",hidden_at,opened["rev"])
    stage="SIM_RELOAD_COMMAND_FAILED"
    post("/refresh",{})
    stage="SIM_REOPEN_READ_FAILED"
    wait(boot,75,"SIM_REOPEN_TIMEOUT")
    result=wait(save,20,"SIM_REOPEN_ACK_MISSING")
    stage="SIM_REOPEN_STATE_MISMATCH"
    assert result["profile"]==opened["profile"] and result["open"] and result["step"]>=opened["step"] and result["rev"]>=opened["rev"],"Durable synthetic state did not reopen"
    report["same_synthetic_profile_reopened"]=True
    report["source"]=a.sha
    print(json.dumps(report))
except Exception as error:
    exact = str(error) if isinstance(error, RuntimeError) else ""
    if exact in ["SIM_SESSION_CREATE_FAILED","SIM_SESSION_CAPABILITIES_INVALID","SIM_INITIAL_CONTEXT_FAILED","SIM_WEBKIT_AUTOMATION_SESSION_FAILED","SIM_LOOPBACK_PROBE_FAILED","SIM_WEBGL2_PROBE_COMMAND_FAILED","SIM_GAME_NAVIGATION_FAILED","SIM_FRESH_SOURCE_INVALID","SIM_FRESH_SAVE_READ_FAILED","SIM_OBSERVER_SETUP_FAILED","SIM_SCREENSHOT_OR_OCR_FAILED","SIM_TOUCH_ACTION_COMMAND_FAILED","SIM_TRUSTED_CANVAS_TOUCH_MISSING","SIM_OPENED_SAVE_READ_FAILED","SIM_NATIVE_CONTEXT_FAILED","SIM_HOME_BUTTON_FAILED","SIM_SETTINGS_LAUNCH_COMMAND_FAILED","SIM_SAFARI_ACTIVATE_COMMAND_FAILED","SIM_RETURN_WEB_CONTEXT_FAILED","SIM_FOREGROUND_URL_CHANGED","SIM_TRANSITION_OBSERVATION_FAILED","SIM_POST_HIDE_SAVE_LOG_READ_FAILED","SIM_RELOAD_COMMAND_FAILED","SIM_REOPEN_READ_FAILED","SIM_REOPEN_STATE_MISMATCH","SIM_SAFARI_CONTEXT_UNAVAILABLE","SIM_LOOPBACK_NAVIGATION_FAILED","SIM_LOOPBACK_NOT_TRUSTWORTHY","SIM_WEBGL2_UNAVAILABLE","SIM_GAME_BOOT_NOTICE","SIM_GAME_FIRST_FRAME_TIMEOUT","SIM_FRESH_AUTOSAVE_TIMEOUT","SIM_HUD_TOUCH_CUE_NOT_FOUND","SIM_TOUCH_DID_NOT_OPEN","SIM_APP_SWITCH_NO_SETTINGS","SIM_SAFARI_NOT_BACKGROUND","SIM_SAFARI_NOT_ACTIVE","SIM_SAFARI_CONTEXT_LOST","SIM_DOCUMENT_WAS_REPLACED","SIM_TRUSTED_HIDDEN_VISIBLE_NOT_OBSERVED","SIM_REOPEN_TIMEOUT","SIM_REOPEN_ACK_MISSING","SIM_SCREENSHOT_VIEWPORT_UNPROVEN"]:
        stage=exact
    print(stage, file=__import__("sys").stderr)
    raise SystemExit(1) from None
finally:
    if sid:
        try: wire("DELETE","/session/"+sid)
        except Exception: pass
    server.shutdown()
