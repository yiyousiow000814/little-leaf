"""Create a separate native Main diagnostic from an isolated imported W stage."""
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path
import shutil

import trace_live


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unexpected stage at "+old)
    return text.replace(old, new)


def prepare(source, target, sustained, events=False):
    if not (source/"candidate.sha").is_file() or target.resolve().is_relative_to(source.resolve()):
        raise ValueError("Separate disposable stages required")
    shutil.copytree(source, target)
    scene = target/"perf_web.gd"
    code = scene.read_text()
    code = once(code, "  game=SyntheticMain.new()", '''  if not "--fresh-review" in OS.get_cmdline_user_args():
   push_error("Disposable native profile required")
   get_tree().quit(2)
   return
  game=preload("res://scripts/main.gd").new()
  game.paused=true''')
    code = once(code, '"save_calls":game.save_calls', '"writes_suppressed":game.save_writes_suppressed')
    code = once(code, "  art=game.illustration", '''  require(game.save_writes_suppressed and game.get_script().get_base_script()==null,"Unexpected controller")
  art=game.illustration''')
    if sustained:
        code = active(code, target, events)
    scene.write_bytes(code.encode())
    stamp = target/"candidate.sha"
    digest = hashlib.sha256(scene.read_bytes())
    for name in ("scripts/main.gd","scripts/rendering/illustrated_cafe.gd","scripts/rendering/asset_cafe.gd","scope557.gd") + (("scripts/core/cafe_model.gd","scripts/gameplay/cafe_floor_tasks.gd") if events else ()):
        if (target/name).is_file():
            digest.update((target/name).read_bytes())
    stamp.write_bytes((stamp.read_text().strip()+"/native-"+digest.hexdigest()).encode())


def active(code, target, events):
    # Only four coarse synchronous scopes. Attribute elapsed gaps separately.
    names = ["other","draw interval"]
    groups = {"main": ["_process","_tick_live_service","_animate_staff"],
              "rendering/illustrated_cafe": ["_draw"]}
    if events:
        groups["main"].extend(["_resolve_meal_deadlines","_assign_service_job","_staff_idle_cell",
                               "_service_destination","_update_ui","_sync_service_guests",
                               "_retry_layout_holds","_advance_meal_wait"])
        groups["core/cafe_model"] = ["_begin_departure","_advance_walk","_spawn_customer","path_between",
                                     "_tick_step","guest_access_for","_departure_distances","segment_blocked"]
        groups["gameplay/cafe_floor_tasks"] = ["observe_walks","spawn","_build_walk_policy"]
    groups["rendering/asset_cafe"] = ["_present_live"]
    for path, funcs in groups.items():
        file = target/"scripts"/(path+".gd")
        source = file.read_text()
        for name in funcs:
            source = trace_live.wrap(source, name, len(names))
            names.append(path+"."+name)
        file.write_bytes(source.encode())
    (target/"scope557.gd").write_bytes(trace_live.CLOCK.encode())
    code = once(code, "func on_pre(): pre_us = Time.get_ticks_usec()", '''func on_pre():
 pre_us=Time.get_ticks_usec()
 preload("res://scope557.gd").switch(1)''')
    code = once(code, "var N=150", """var N=1000000
var camera_epoch=0
var samples=[]
var next_sample=0
func service_sample(n,elapsed_us):
 var guests=[]
 var actions={}
 for guest in game.model.customers:
  guests.append([guest.id,guest.phase,guest.get("paid",false)])
 for staff in game.staff_states:
  var action=staff.get("art_action","")
  actions[action]=actions.get(action,0)+1
 samples.append([n,elapsed_us,game.animation_time,game.model.served,guests,actions])
 next_sample=elapsed_us+250000""")
    start = code.index("  if service:\n   # Controls")
    stop = code.index("  if sweep:",start)
    code = code[:start]+'''  require(game.model.set_operating_open(true),"Opening readiness failed")
  if service:
   var deadline=Time.get_ticks_usec()+60000000
   while game.model.customers.size()<2 and Time.get_ticks_usec()<deadline:
    await RenderingServer.frame_post_draw
   require(game.model.customers.size()==2,"Service warmup population")
  report["active_setup"]=state_info()
  camera_epoch=Time.get_ticks_usec()
'''+code[stop:]
    code = once(code, " var phase=TAU*(i%198)/198.0 if lifetime else TAU*i/float(W+N)",
                " var phase=TAU*(Time.get_ticks_usec()-camera_epoch)/30000000.0")
    code = once(code, ' guard.phase(phase)', ''' guard.phase("active-service")
 camera_epoch=Time.get_ticks_usec()''')
    code = once(code, " var last=Time.get_ticks_usec()", ''' var scopes=preload("res://scope557.gd")
 scopes.totals.resize(%d)
 report["exclusive_names"]=%s
 report["exclusive_us"]=[]
 report["ticks"]=[]
 report["service_samples"]=samples
 var start_us=Time.get_ticks_usec()
 var last=start_us
 scopes.switch(0)
 scopes.totals.fill(0)''' % (len(names),json.dumps(names)))
    code = once(code, "  var now=Time.get_ticks_usec()\n  if live_artist:", '''  var now=Time.get_ticks_usec()
  require(scopes.switch(0)==1,"Missing draw boundary")
  report.exclusive_us.append(Array(scopes.totals))
  scopes.totals.fill(0)
  report.ticks.append([Engine.get_process_frames(),game.animation_time,game.model.customers.size(),game.staff_states.size(),get_window().has_focus()])
  if now-start_us>=next_sample:service_sample(n,now-start_us)
  if game.paused or not game.model.operating_open or not game.ui.visible:guard.failures.append(n)
  if live_artist:''')
    return once(code, "  last=now\n print(\"FINISH", '''  last=now
  if now-start_us>=300000000:
   started=false
   sweep_tick=-1
   N=data.size()
   break
 print("FINISH''')


def run_shift(stage, root, engine):
    """Launch one renderer at a time. Keep the raw receipt on failures."""
    from service_curves import TEXTURE, validate
    root = root.resolve()
    if root.is_relative_to(stage.resolve()) or root.is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError("Use an external results directory")
    root.mkdir()
    args = [engine, "--path", str(stage.resolve()), "--resolution", "1360x880",
            "--disable-vsync", "--audio-driver", "Dummy", "--", "--fresh-review"]
    for arm in (TEXTURE+"WM","WM","WLM",TEXTURE+"WLM",TEXTURE+"W104M","W104M"):
        work = root/arm
        work.mkdir()
        env = dict(os.environ, PERF_SCENE=arm, PERF_OUTPUT=str(work))
        for key in ("HOME","APPDATA","LOCALAPPDATA","XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_CACHE_HOME"):
            env[key] = str(work/"profile")
        log = work/"engine.log"
        with log.open("wb") as f:
            subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,env=env,timeout=420,check=True)
        data = json.loads((work/"result.json").read_bytes())
        if "ERROR:" in log.read_text(errors="replace") or data["supervision"]["source"] != (stage/"candidate.sha").read_text().strip():
            raise ValueError("Engine errors or stale stage")
        validate(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("target",type=Path)
    parser.add_argument("--sustained",action="store_true")
    parser.add_argument("--events",action="store_true",help="Additional nested service attribution, diagnostic only")
    parser.add_argument("--run",type=Path,help="Run six five-minute shifts into this new directory")
    parser.add_argument("--engine",default=os.environ.get("GODOT_BIN","godot"))
    args = parser.parse_args()
    if (args.run or args.events) and not args.sustained:
        parser.error("--run and --events require --sustained")
    prepare(args.source,args.target,args.sustained,args.events)
    if args.run:
        run_shift(args.target,args.run,args.engine)
