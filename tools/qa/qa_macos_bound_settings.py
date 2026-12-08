#!/usr/bin/env python3
"""Diagnostic macos-15 hosted smoke. Do not upload outputs; synthetic HOME only."""
import argparse, hashlib, json, os, platform, plistlib, re, shutil, struct
import subprocess as sp
import signal
import tempfile, time, urllib.request, zipfile
from pathlib import Path

SHA = "f8d11df88c110dc8f2c8f3f0006d0cc5f0032dd5"
TREE = "df471bea583e5369d37c90c31fafa9e4c30cc26e"
ASSET = "https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/"
EDITOR_SHA = "30630f3e9b11e10b35c1f90ba8814185dcec43fae1a48345159be7552c64bfe8"
# GitHub release asset SHA256 and project toolchain lock, respectively.
TEMPLATE_SHA = "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8"
SAVE = "little_leaf_cafe_layout_motion_v15.json"
PREF = "little_leaf_settings.cfg"
NORMAL, PREVIEW = "studio.littleleaf.cafe", "studio.littleleaf.cafe.preview"
ENGINE = "4.6.3-stable (official)"
INCLUDE = "data/*.json,data/**/*.json,assets/fonts/*.txt,assets/ui/wood_hud/icons/LICENSE,assets/audio/NEW_RELEASE_MUSIC_NOTICE.txt,assets/audio/TIMGM6MB_PACKAGE_NOTICE.txt,assets/audio/GeneralUser-GS-LICENSE.txt,assets/audio/MUSIC_PROVENANCE_ADDENDUM.json"
EXCLUDE = "export_templates/*,NATIVE_PINNED_SOURCE.json,qa/*,qa-evidence/*,evidence/*,tests/*,docs/*,play_current.gd,release_probe.gd,NATIVE_ACCEPTANCE.json,wip/*,*.zip,assets/audio/provenance.json,assets/audio/RECOVERY_PROVENANCE_20261001.json,assets/ui/wood_hud/PROVENANCE.json"

def require(test, message):
    if not test:
        raise RuntimeError(message)

def digest(path, alg="sha256"):
    with path.open("rb") as f:
        return hashlib.file_digest(f, alg).hexdigest()

def capture(cmd, **kwargs):
    return sp.check_output(cmd, text=True, **kwargs).strip()

def private_run(cmd, log, **kwargs):
    with log.open("wb") as stream:
        sp.run(list(map(str,cmd)), stdout=stream, stderr=sp.STDOUT, check=True, **kwargs)

def download(name, digest_expected, alg, dest):
    require(bool(re.fullmatch("[a-f0-9]{" + str(hashlib.new(alg).digest_size*2) + "}", digest_expected)), "Missing independent official digest pin")
    with urllib.request.urlopen(ASSET+name, timeout=60) as response, dest.open("wb") as out:
        shutil.copyfileobj(response, out)
    require(digest(dest, alg)==digest_expected, "Wrong official digest: "+name)

def paths(home):
    p=home/"Library/Application Support"
    return p/"Godot/app_userdata/Little Leaf Cafe",p/"LittleLeafCafePreview"

def isolated_env(home):
    tmp=home/"temporary"
    tmp.mkdir(parents=True)
    return dict(os.environ, HOME=str(home), TMPDIR=str(tmp))

def preset(role, dest):
    return f"""[preset.0]
name="Preview QA"
platform="macOS"
runnable=false
advanced_options=false
dedicated_server=false
custom_features="{'little_leaf_preview' if role=='preview' else ''}"
export_filter="all_resources"
include_filter="{INCLUDE}"
exclude_filter="{EXCLUDE}"
export_path="{dest}"
encryption_include_filters=""
encryption_exclude_filters=""
encrypt_pck=false
encrypt_directory=false
script_export_mode=2

[preset.0.options]
custom_template/debug=""
custom_template/release=""
export/distribution_type=0
binary_format/architecture="universal"
application/bundle_identifier="{PREVIEW if role=='preview' else NORMAL}"
application/short_version="0.1.11"
application/version="0.1.11"
codesign/codesign=1
notarization/notarization=0
"""

def project_settings(body, role):
    require(body.count("[application]")==1 and "config/use_custom_user_dir" not in body and "config/custom_user_dir_name" not in body and "config/disable_project_settings_override" not in body, "Unexpected source profile settings")
    setting = "textures/vram_compression/import_etc2_astc"
    if re.search(r"(?m)^"+re.escape(setting)+r"\s*=",body):
        body,n=re.subn(r"(?m)^"+re.escape(setting)+r"\s*=.*$",setting+"=true",body)
        require(n==1,"Duplicate Mac texture setting")
    else:
        require(body.count("[rendering]")==1,"Missing rendering section")
        body=body.replace("[rendering]","[rendering]\n\n"+setting+"=true")
    if role=="preview":
        require(body.count('config/version="0.1.11-pre"')==1, "Unexpected source version")
        body=body.replace("[application]",'[application]\n\nconfig/use_custom_user_dir=true\nconfig/custom_user_dir_name="LittleLeafCafePreview"\nconfig/disable_project_settings_override=true')
        body=body.replace('config/version="0.1.11-pre"',f'config/version="0.1.11-preview-{SHA[:12]}"')
    return body

def prepare(source, work):
    source=source.resolve()
    for spec,expect in [("HEAD",SHA),("HEAD^{tree}",TREE)]:
        require(capture(["git","-C",str(source),"rev-parse",spec])==expect,"Wrong checkout "+spec)
    require(not capture(["git","-C",str(source),"status","--porcelain","--untracked-files=all"]),"Dirty exact source checkout")
    lock=json.loads((source/"tools/ci/toolchain.json").read_bytes())
    require(lock["godot"]["version"]=="4.6.3" and lock["templates"]["sha256"]==TEMPLATE_SHA, "Unexpected toolchain lock")
    editor_zip=work/"official-mac-editor.zip"
    download("Godot_v4.6.3-stable_macos.universal.zip",EDITOR_SHA,"sha256",editor_zip)
    templates=work/"official-templates.tpz"
    download("Godot_v4.6.3-stable_export_templates.tpz",TEMPLATE_SHA,"sha256",templates)
    private_run(["ditto","-x","-k",editor_zip,work/"editor"],work/"editor-extract.log", timeout=60)
    editor=work/"editor/Godot.app/Contents/MacOS/Godot"
    require(editor.is_file() and "arm64" in capture(["lipo","-archs",str(editor)]).split(), "No pinned arm64 editor")
    env=isolated_env(work/"builder-home")
    require(capture(["/usr/bin/arch","-arm64",str(editor),"--version"],env=env,timeout=15).startswith("4.6.3.stable.official."),"Wrong editor version")
    template_dest=Path(env["HOME"])/"Library/Application Support/Godot/export_templates/4.6.3.stable/macos.zip"
    template_dest.parent.mkdir(parents=True)
    with zipfile.ZipFile(templates) as z,z.open("templates/macos.zip") as f,template_dest.open("wb") as out:
        shutil.copyfileobj(f,out)
    apps={}
    for role in ("normal","preview"):
        p=work/role
        project=p/"game"
        p.mkdir()
        shutil.copytree(source/"game",project,ignore=shutil.ignore_patterns(".godot","export_templates"))
        cfg=project/"project.godot"
        cfg.write_text(project_settings(cfg.read_text(),role))
        dest=p/"LittleLeafCafe.zip"
        (project/"export_presets.cfg").write_text(preset(role,dest))
        for step,argv in [("import",["--editor","--import","--quit"]),("export",["--export-release","Preview QA",str(dest)])]:
            private_run(["/usr/bin/arch","-arm64",editor,"--headless","--path",project]+argv,p/(step+".log"),env=env,timeout=240)
        require(dest.is_file(),"Mac archive missing")
        private_run(["ditto","-x","-k",dest,p/"apps"],p/"extract.log",timeout=45)
        bundles=list((p/"apps").glob("*.app"))
        require(len(bundles)==1, "Expected exactly one Mac bundle")
        apps[role]=bundles[0]
    return apps

def pair(app, role):
    require(app.suffix==".app","not an .app")
    main=app/"Contents"
    require(sp.run(["/usr/bin/codesign","--verify","--strict",str(app)], stdout=sp.DEVNULL, stderr=sp.DEVNULL).returncode==0, "Bundle ad-hoc signature failed local verification (not notarization)")
    plist=plistlib.loads((main/"Info.plist").read_bytes())
    require(plist["CFBundleIdentifier"]==(PREVIEW if role=="preview" else NORMAL), "Unexpected bundle identifier")
    exe=main/"MacOS"/plist["CFBundleExecutable"]
    require(exe.is_file() and exe.resolve().parent==(main/"MacOS").resolve() and os.access(exe,os.X_OK),"Invalid bundle executable")
    require("arm64" in capture(["lipo","-archs",str(exe)]).split(),"Bundle lacks arm64 slice")
    packs=list((main/"Resources").glob("*.pck"))
    require(len(packs)==1 and not list(main.rglob("override.cfg")),"Unexpected pack or override")
    with packs[0].open("rb") as f:
        require(f.read(4)==b"GDPC","Expected standalone Godot PCK")
    return exe,{"exe":digest(exe),"pck":digest(packs[0])},packs[0]

def render(diag, coins, bgm):
    row=json.loads((diag/"runtime_diagnostics.json").read_bytes())
    require(row.get("engine")==ENGINE,"Unexpected native engine")
    require(row.get("rendered_frames",0)>0,"No actual rendered frames")
    require(row.get("coins")==coins and row.get("music_enabled") is bgm,"Wrong save/BGM state")
    image=diag/"LittleLeaf_Runtime.png"
    with image.open("rb") as f:
        head=f.read(24)
        require(head[:8]==b"\x89PNG\r\n\x1a\n" and head[12:16]==b"IHDR","Missing rendered image")
        width,height=struct.unpack(">II",head[16:24])
        f.seek(-12,os.SEEK_END)
        require(width>=640 and height>=480 and f.read(12)[:8]==b"\0\0\0\0IEND","Partial/small rendered image")
    return {"coins":coins,"music_enabled":bgm,"rendered_frames":row["rendered_frames"],"width":width,"height":height}

def capture_is_complete(diag, save):
    try:
        if save.stat().st_size <= 0:
            return False
        json.loads((diag/"runtime_diagnostics.json").read_bytes())
        with (diag/"LittleLeaf_Runtime.png").open("rb") as f:
            f.seek(-12,os.SEEK_END)
            return f.read(12)[:8]==b"\0\0\0\0IEND"
    except (OSError, ValueError):
        return False


def seed(path,coins):
    row=json.loads(path.read_bytes())
    require(type(row.get("coins")) in (int,float) and row["coins"]!=coins,"Need a real generated save")
    row["coins"]=coins
    path.write_text(json.dumps(row,ensure_ascii=False),"utf-8")

def seal(where):
    return {p:digest(where/p) for p in (SAVE,PREF)}

def run_runtime(work, apps, require_manual_settings=False, ax_helper=None):
    env=isolated_env(work/"run-home")
    normal,preview=paths(Path(env["HOME"]))
    neutral=work/"neutral"; neutral.mkdir()
    pairs={k:pair(apps[k],k) for k in ("normal","preview")}
    require(pairs["normal"][1]["pck"]!=pairs["preview"][1]["pck"], "Profile packs must be different")
    result={"source":SHA,"tree":TREE,"packages":{k:pairs[k][1] for k in pairs},"stages":{}}

    def stage(label,role,coins,bgm, await_gesture=False):
        data=normal if role=="normal" else preview
        diag=data/"diagnostics"
        for name in ("runtime_diagnostics.json","LittleLeaf_Runtime.png"):
            (diag/name).unlink(missing_ok=True)
        exe=pairs[role][0]
        args=["/usr/bin/arch","-arm64",str(exe),"--resolution","1024x720","--audio-driver","Dummy","--max-fps","60","--quit-after","240",
              "--","--capture-diagnostics","--skip-tutorial"]
        if await_gesture:
            args[args.index("--quit-after")+1]="7200"
            args += ["--skip-intro"]
            if ax_helper is not None:
                args[args.index("--"):args.index("--")]=["--accessibility","always"]
        with (work/(label+".log")).open("wb") as out:
            proc=sp.Popen(args,env=env,cwd=neutral,stdout=out,stderr=sp.STDOUT)
        try:
            limit=time.monotonic()+55
            while True:
                if capture_is_complete(diag,data/SAVE):
                    result["stages"][label]=render(diag,coins,bgm)
                    print("MAC_QA_RENDER_CAPTURE",json.dumps({"stage":label,**result["stages"][label]},sort_keys=True),flush=True)
                    break
                require(proc.poll() is None and time.monotonic()<limit, label+" did not produce save and real renderer receipt")
                time.sleep(.2)
            if await_gesture:
                if ax_helper is not None:
                    sp.run([str(ax_helper),str(proc.pid),str(exe)],check=True,timeout=45)
                else:
                    print("On this disposable host, in the Preview window only, use Settings to turn Background Music Off; then close that window.",flush=True)
                limit=time.monotonic()+80
                while time.monotonic()<limit and not ((data/PREF).is_file() and re.search(r"(?m)^\s*bgm_enabled\s*=\s*false\s*$",(data/PREF).read_text())):
                    require(proc.poll() is None,"Preview exited before actual settings write")
                    time.sleep(.2)
                require(time.monotonic()<limit,"Settings gesture was not verified")
                if ax_helper is not None:
                    # Tagged Godot 4.6.3 macOS GUI handles SIGINT through Cocoa terminate/clean exit.
                    proc.send_signal(signal.SIGINT)
                require(proc.wait(timeout=35)==0,"Preview did not close successfully after gesture")
            else:
                require(proc.wait(timeout=105)==0,"App did not close successfully")
            print("MAC_QA_CLEAN_EXIT",label,flush=True)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try: proc.wait(timeout=10)
                except sp.TimeoutExpired: proc.kill(); proc.wait()

    require(not normal.exists() and not preview.exists(),"Profiles not fresh")
    stage("normal-fresh","normal",1200,True)
    require(not preview.exists(),"Normal created Preview data")
    seed(normal/SAVE,135791)
    (normal/PREF).write_text("[audio]\nbgm_enabled=false\nsfx_enabled=false\nbgm_volume=13\nsfx_volume=17\n[display]\nframe_rate=30\nshow_stats=false\n")
    stage("normal-reopen","normal",135791,False)
    before=seal(normal)
    stage("preview-fresh","preview",1200,True)
    require(seal(normal)==before,"Preview first launch modified ordinary canary")
    seed(preview/SAVE,246802)
    require(not (preview/PREF).exists(),"Preview settings pre-existed; cannot attest gesture")
    if require_manual_settings or ax_helper is not None:
        stage("preview-settings","preview",246802,True,True)
        stage("preview-reopen","preview",246802,False)
    else:
        stage("preview-reopen","preview",246802,True)
    require(seal(normal)==before,"Preview altered ordinary save or settings")
    result.update(status="MAC_ARM64_RENDER_SAVE_ISOLATION_PASS",ordinary_canary_unchanged=True,settings_ui_reopen=("NATIVE_AX_PASS" if ax_helper is not None else "MANUAL_PASS" if require_manual_settings else "NOT_RUN"))
    print(json.dumps(result,sort_keys=True),flush=True)

def self_test():
    body='[application]\nconfig/name="Little Leaf Cafe"\nconfig/version="0.1.11-pre"\n[rendering]\n'
    normal,preview=(project_settings(body,r) for r in ("normal","preview"))
    require("use_custom_user_dir" not in normal and "disable_project_settings_override=true" in preview and (SHA[:12] in preview),"wrong profile split")
    require(project_settings(body+"textures/vram_compression/import_etc2_astc=false\n","normal").count("import_etc2_astc=true")==1,"Mac staging toggle failed")
    if os.environ.get("MAC_QA_READONLY_SELFTEST") == "1":
        print("MAC_HARNESS_READONLY_SELF_TEST_ONLY")
        return
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        path=p/SAVE
        path.write_text('{"coins":1200}')
        seed(path,246802)
        require(json.loads(path.read_bytes())["coins"]==246802,"Bad save mutator")
        (p/"runtime_diagnostics.json").write_text(json.dumps(dict(engine=ENGINE,rendered_frames=12,coins=246802,music_enabled=False)))
        image=p/"LittleLeaf_Runtime.png"
        image.write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0\x0dIHDR"+struct.pack(">II",1024,720)+b"\0\0\0\0IEND\xaeB\x60\x82")
        require(render(p,246802,False)["rendered_frames"]==12,"Bad receipt reader")
        image.write_bytes(b"invalid")
        try: render(p,246802,False)
        except RuntimeError: pass
        else: raise RuntimeError("Accepted invalid render")
    print("MAC_HARNESS_SELF_TEST_ONLY")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path)
    p.add_argument("--self-test",action="store_true")
    p.add_argument("--require-manual-settings",action="store_true")
    p.add_argument("--settings-ax-helper",type=Path,help="Executable built from the reviewed native AX helper")
    a=p.parse_args()
    if a.self_test: return self_test()
    require(sys_platform(),"Requires standard hosted macos-15 Apple Silicon VM")
    require(a.source is not None,"Exact checkout required")
    require(a.settings_ax_helper is not None and not a.require_manual_settings,"Combined run requires the reviewed native AX helper")
    helper=a.settings_ax_helper.resolve(strict=True) if a.settings_ax_helper else None
    require(helper is None or (helper.is_file() and os.access(helper,os.X_OK)),"AX helper not executable")
    with tempfile.TemporaryDirectory(prefix="ll-private-macos-qa-",dir=os.environ["RUNNER_TEMP"]) as d:
        work=Path(d)
        apps=prepare(a.source,work)
        from qa_macos_package_binding import prove,raw_bundle_members
        exe,_,pck=pair(apps["preview"],"preview")
        frozen=prove(apps["preview"],exe,pck,SHA,TREE)
        run_runtime(work,apps,a.require_manual_settings,helper)
        require(raw_bundle_members(apps["preview"])==frozen,"Exact tested bundle changed during QA")
        print("MAC_BOUND_PACKAGE_POST_RUNTIME_HASHES_UNCHANGED",flush=True)

def sys_platform():
    # Runtime host policy: not an evaluator's personal Mac, Linux, Intel or Rosetta.
    return platform.system()=="Darwin" and platform.machine()=="arm64" and os.getenv("GITHUB_ACTIONS")=="true" and os.getenv("RUNNER_OS")=="macOS" and os.getenv("RUNNER_ENVIRONMENT")=="github-hosted" and bool(os.getenv("RUNNER_TEMP"))

if __name__=="__main__": main()
