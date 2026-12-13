"""Disposable, instrumented scaling diagnostics. Never admit to the benchmark pool."""
import argparse
import os
import subprocess
import hashlib
import json
from pathlib import Path
import re
import trace_live as trace

CASES = {**{f"staff{n}": (n,30) for n in (10,20,40,60,80)},
         **{f"guest{n}": (22,n) for n in (5,10,15,20,25,30)},
         **{f"synthetic{n}": (n-10,10) for n in (25,50,100,200,400,800)}}

SETUP = """
func resize_population():
 var label=OS.get_environment("LEAF_SCALE")
 var sizes=%s
 var size=sizes[label]
 var workers=int(size[0])
 var chefs=roundi((workers-1)*.27)
 var cleaners=roundi((workers-1)*.33)
 var c=[chefs,workers-1-chefs-cleaners,cleaners,1,int(size[1])]
 population=workers+c[4]
 report["scale_case"]=label
 report["scale_samples"]=[]
"""

# Use independent nodes with the same starts at extreme densities. These are
# unadmitted, deliberately overlapping, diagnostic roster entries only.
OVERFLOW = """ if label.begins_with("synthetic"):
  for role in ["chef","waiter","cleaner"]:
   var peers=game.staff_states.filter(func(s):return s.role==role)
   for i in wanted[role]:
    var w=peers[i%%peers.size()].duplicate(true)
    w.node=Node3D.new()
    game.people.add_child(w.node)
    w.node.position=Vector3(w.pos.x,0,w.pos.y)
    game.staff_states.append(w)
 game._update_people()
 game._sync_staff_duty()""".replace("%%","%")

def run(stage, output, engine, repeats):
    from geometry_budget import check_resident, check_routes, check_migrated
    if repeats<2 or output.resolve().is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError("Use at least two rounds in a fresh external directory")
    output.mkdir()
    source=(stage/"candidate.sha").read_text()
    if "/scale-" not in source:
        raise ValueError("Instrumented stage required")
    for index in range(repeats):
        for case in (CASES if index%2==0 else reversed(CASES)):
            work=output/str(index)/case
            work.mkdir(parents=True)
            profile=str(work.resolve()/"profile")
            env=dict(os.environ, LEAF_SCALE=case, LEAF_ROUTES="1", LEAF_ROUTE_REPLAY="0",
                     PERF_SCENE="sheets_native_planes_WM", PERF_OUTPUT=str(work.resolve()))
            for key in ("HOME","APPDATA","LOCALAPPDATA","XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_CACHE_HOME"):
                env[key]=profile
            log=work/"engine.log"
            with log.open("wb") as stream:
                subprocess.run([engine,"--path",str(stage.resolve()),"--resolution","1360x880",
                                "--fixed-fps","60","--disable-vsync","--audio-driver","Dummy","--","--fresh-review"],
                               stdout=stream,stderr=subprocess.STDOUT,env=env,timeout=420,check=True)
            row=json.loads((work/"result.json").read_bytes())
            if ("ERROR:" in log.read_text(errors="replace") or row["errors"] or row["scale_case"]!=case
                    or row["supervision"]["source"]!=source or row["supervision"]["hidden"]
                    or len(row["data"])!=48 or row["actors"]!=sum(CASES[case])
                    or len(row["scale_samples"])!=48 or not row["before"]["focused"] or not row["after"]["focused"]
                    or any(tuple(sample[4:6])!=CASES[case] for sample in row["scale_samples"])):
                raise ValueError("Invalid scaling sample: "+case)
            check_routes(row["navigation"])
            check_resident(row,settled=False)
            check_migrated(row["sheets"])
            print(index,case,flush=True)


def prepare(source, target):
    if target.exists() or "/native-" not in (source/"candidate.sha").read_text():
        raise ValueError("Use a fresh path and a fixed native stage")
    names = {"main":"_staff_idle_cell _assign_service_job _service_destination _service_station _occupied_service_station_ids _available_work_route_length _work_intent _task_owned _chef_work_order _staff_route _service_offers _retire_service_station_references",
             "rendering/asset_cafe":"_present_people _refresh_dining _move_world _present_station",
             "rendering/illustrated_cafe":"_shared_staff_stances _append_people _paint_rows _draw_staff_ground_rings _finish_native_objects"}
    old = trace.TARGETS
    trace.TARGETS = old.copy()
    for file, funcs in names.items():
        trace.TARGETS[file] += " "+funcs
    try:
        trace.prepare(source,target)
    finally:
        trace.TARGETS = old
    p=target/"scope557.gd"
    p.write_bytes((p.read_text()+"""
static var calls={}
static var inclusive={}
static var visits={}
static func hit(key):
	visits[key]=visits.get(key,0)+1
static func done(slot,started):
	inclusive[slot]=inclusive.get(slot,0)+Time.get_ticks_usec()-started
	calls[slot]=calls.get(slot,0)+1
""").encode())
    for file in old:
        p=target/"scripts"/(file+".gd")
        code=p.read_text()
        code=re.sub(r'^(\s*)(var parent_scope := preload\("res://scope557.gd"\).switch\((\d+)\))$',r'\1\2\n\1var probe_slot=\3\n\1var probe_began=Time.get_ticks_usec()',code,flags=re.M)
        code=re.sub(r'^([ \t]+)(preload\("res://scope557.gd"\).switch\(parent_scope\))$',r'\1preload("res://scope557.gd").done(probe_slot,probe_began)\n\1\2',code,flags=re.M)
        lines=[]
        name=''
        for line in code.splitlines():
            if line.startswith('func '):
                name=line.split('(')[0][5:].removeprefix('_traced_')
            if file=="main":
                # Count actual executions, including failed lookups. Instrument
                # both revisions from the same definitions, outside production.
                for token,label in (("while cursor<choices.size():","standing comparison"),
                                    ("var slot:int=_sweep.identity.get","identity query"),
                                    ("var remaining=_sweep.claims.get","claim query"),
                                    ("_sweep.claim(destination)","claim mutation"),
                                    ("_sweep.index_staff(index","roster mutation"),
                                    ("if not _sweep.busy(","station query"),
                                    ("_sweep.index_station(index","equipment mutation"),
                                    ("offer_mutations+=","queue change"),
                                    ("return staff_states.find(","identity fallback")):
                    if line.strip().startswith(token):
                        indent=line[:len(line)-len(line.lstrip())]
                        probe='preload("res://scope557.gd").hit('+json.dumps(label)+')'
                        if token.startswith("while"):
                            line+="\n"+indent+"\t"+probe
                        else:
                            lines.append(indent+probe)
                if line.strip().startswith("for index in staff_states.size():_sweep.index_staff"):
                    line=line.replace(":_sweep.index_staff", ':preload("res://scope557.gd").hit("roster mutation");_sweep.index_staff')
            if file=="main" and name in (names[file]+" _animate_staff _index_assignment _service_target _publish_work_peer _staff_work_peers").split():
                m=re.match(r'^(\t+)(for \w+ in [^:]+:)(.*)$',line)
                if m:
                    key=name+'/'+m[2][:-1]
                    lines.extend([m[1]+m[2],m[1]+'\tpreload("res://scope557.gd").hit('+json.dumps(key)+')'])
                    if m[3].strip():lines.append(m[1]+'\t'+m[3])
                    continue
            lines.append(line)
        p.write_bytes(('\n'.join(lines)+'\n').encode())
    p=target/'perf_web.gd'
    s=p.read_text().replace('const W=48','const W=16').replace('var N=150','var N=48')
    s=s.replace('if population!=52:resize_population()','resize_population()')
    a=s.index('func resize_population():')
    b=s.index(' var wanted=',a)
    s=s[:a]+SETUP%json.dumps(CASES)+s[b:]
    s=s[:a]+s[a:].replace(' game._update_people()\n game._sync_staff_duty()',OVERFLOW,1)
    s=s.replace(' var last=Time.get_ticks_usec()', ''' scopes.calls.clear()
 scopes.inclusive.clear()
 scopes.visits.clear()
 report["scale_memory_start"]=OS.get_static_memory_usage()
 var last=Time.get_ticks_usec()''')
    s=s.replace('  report.exclusive_us.append(Array(scopes.totals))','''  report.exclusive_us.append(Array(scopes.totals))
  report.scale_samples.append([scopes.calls,scopes.inclusive,scopes.visits,OS.get_static_memory_usage(),game.staff_states.size(),game.model.customers.size()])
  scopes.calls={}
  scopes.inclusive={}
  scopes.visits={}''')
    p.write_bytes(s.encode())
    stamp=target/'candidate.sha'
    stamp.write_bytes((stamp.read_text().strip()+'/scale-'+hashlib.sha256(Path(__file__).read_bytes()+Path(trace.__file__).read_bytes()).hexdigest()).encode())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native',type=Path)
    parser.add_argument('target',type=Path)
    parser.add_argument('--run',type=Path)
    parser.add_argument('--repeats',type=int,default=2)
    parser.add_argument('--engine',default=os.environ.get("GODOT_BIN","godot"))
    args=parser.parse_args()
    prepare(args.native,args.target)
    if args.run:run(args.target,args.run,args.engine,args.repeats)
