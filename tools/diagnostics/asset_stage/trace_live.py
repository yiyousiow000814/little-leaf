"""Inject nested wall timers into a disposable native stage. Never use for acceptance."""
import argparse
from pathlib import Path
import hashlib
import json
import re
import shutil
import statistics

TARGETS = {
    "main": "_process _tick_live_service _animate_staff _update_people",
    "rendering/illustrated_cafe": "update_motion item _sink_dishes _station_payloads",
    "rendering/asset_cafe": "_draw _present_live _paint_native_character character _frame_actor _frame_item _draw_wall_slice painter_order _begin_drawing_lookups _present_layer _assign_resident",
    "rendering/cafe_native_draw_node": "_draw configure submit_shape",
    "rendering/asset_terrain": "update",
    "world/ambient_road_traffic": "draw",
}
CLOCK = """extends RefCounted
static var totals := PackedInt64Array()
static var previous := 0
static var active := 0
static func switch(next: int) -> int:
	var now := Time.get_ticks_usec()
	var parent := active
	if not totals.is_empty():totals[parent] += now - previous
	previous = now
	active = next
	return parent
"""

def wrap(text, name, slot):
    header = re.search(r"^func "+name+r"\((.*)\)([^:]*):$", text, re.M)
    if header is None:
        raise ValueError(name)
    args = [part.split(":")[0].split("=")[0].strip() for part in re.sub(r'\([^()]*\)', '', header[1]).split(',')]
    call = f"_traced_{name}({', '.join(args)})"
    body = [header[0], f'\tvar parent_scope := preload("res://scope557.gd").switch({slot})']
    returns = "->" in header[2] and "void" not in header[2]
    body.append("\t"+("var scope_result = " if returns else "")+call)
    body.append('\tpreload("res://scope557.gd").switch(parent_scope)')
    if returns:
        body.append("\treturn scope_result")
    body.append(header[0].replace("func ", "func _traced_"))
    # Godot requires one indentation style across the entire script.
    indent = re.match(r"[ \t]+", text[header.end()+1:])
    if indent is None:
        raise ValueError("Expected indented body for "+name)
    wrapper = "\n".join(body).replace("\n\t", "\n"+indent[0])
    return text[:header.start()]+wrapper+text[header.end():]

DEEP = {
    "main": "_staff_idle_cell _idle_scoped_static_path _build_static_service_path _staff_route _assign_service_job _service_destination _update_ui",
    "core/cafe_model": "path_between path_tree_from",
    "rendering/illustrated_cafe": "_process _draw_staff_ground_rings _finish_native_objects paint_native_object _meal",
    "rendering/cafe_shape_2d": "_draw configure",
    "rendering/asset_cafe": "_select_layout append_furniture_layers _present_station",
}


def idle_events(text):
    # Measure the exhaustive fallback only. Never override the stock guard.
    start = text.index("\n\tfor z in range(model.depth):", text.index("var exact_idle_model:"))
    end = text.index("\n\treturn best", start)
    scan = text[start:end]
    if scan.count("var route=_idle_scoped_static_path") != 1:
        raise ValueError("Unexpected idle loop")
    marker = "if model.active_routes!=null:" if "if model.active_routes!=null:" in scan else "var route=_idle_scoped_static_path"
    scan = scan.replace(marker, "probe_scans+=1\n\t\t\t"+marker,1)
    return text[:start]+"""
	var probe_start=Time.get_ticks_usec()
	var probe_paths=static_service_paths.size()
	var probe_scans=0
""" + scan + """
	idle_events.append([index,staff.role,staff.job_kind,str(from),str(best),probe_scans,
		static_service_trees.size(),probe_paths,static_service_paths.size(),
		Time.get_ticks_usec()-probe_start,str(staff.pos),str(staff.destination),allow_home,exact_idle_model])
""" + text[end:] + "\nvar idle_events=[]\n"


def prepare(source, output, deep=False):
    shutil.copytree(source,output)
    names = ["outside targeted scripts", "pre to post draw residual"]
    targets = TARGETS.copy()
    if deep:
        for path, names_to_add in DEEP.items():
            targets[path] = (targets.get(path, "")+" "+names_to_add).strip()
    for path, functions in targets.items():
        file = output/"scripts"/(path+".gd")
        code = file.read_text(encoding="utf8")
        for func in functions.split():
            code = wrap(code,func,len(names))
            names.append(path.split("/")[-1]+"."+func)
        if deep and path == "main":
            code = idle_events(code)
        file.write_bytes(code.encode())
    (output/"scope557.gd").write_bytes(CLOCK.encode())
    file = output/"perf_web.gd"
    code = file.read_text(encoding="utf8")
    code = code.replace("func on_pre(): pre_us = Time.get_ticks_usec()", """func on_pre():
 pre_us = Time.get_ticks_usec()
 preload("res://scope557.gd").switch(1)""")
    code = code.replace(" var last=Time.get_ticks_usec()",""" var scopes=preload("res://scope557.gd")
 scopes.totals.resize(%d)
 report["exclusive_names"]=%s
 report["exclusive_us"]=[]
 scopes.switch(0)
 scopes.totals.fill(0)
 var last=Time.get_ticks_usec()""" % (len(names),json.dumps(names)))
    code = code.replace("  var now=Time.get_ticks_usec()\n  if live_artist:", """  var now=Time.get_ticks_usec()
  assert(scopes.switch(0)==1)
  report.exclusive_us.append(Array(scopes.totals))
  scopes.totals.fill(0)
  if live_artist:""")
    if deep:
        code = code.replace(" report[\"exclusive_us\"]=[]", """ report["exclusive_us"]=[]
 report["idle"]=[]
 report["native"]=[]
 game.idle_events.clear()
 var has_setup=RenderingServer.has_method("get_frame_setup_time_cpu")""")
        code = code.replace("  scopes.totals.fill(0)", """  scopes.totals.fill(0)
  report.idle.append(game.idle_events)
  game.idle_events=[]
  var setup_ms=RenderingServer.call("get_frame_setup_time_cpu") if has_setup else null
  report.native.append([Engine.get_process_frames(),game.animation_time,began-last,setup_ms])""")
        assert code.count("report.idle.append")==1
    assert "exclusive_us.append" in code
    file.write_bytes(code.encode())
    stamp = output/"candidate.sha"
    stamp.write_bytes((stamp.read_text().strip()+("/deep-" if deep else "/trace-")+hashlib.sha256(Path(__file__).read_bytes()).hexdigest()).encode())

def rank(receipt):
    data = json.loads(receipt.read_bytes())
    rows = data["exclusive_us"]
    assert len(rows)==len(data["data"])==data["live_frames"]==150
    assert not data["errors"] and not data["supervision"]["hidden"]
    assert all(abs(sum(row)-timing[0])<100 for row,timing in zip(rows,data["data"]))
    values = [(statistics.mean(col)/1000,name) for name,col in zip(data["exclusive_names"],zip(*rows),strict=True)]
    for value,name in sorted(values, reverse=True):
        print(f"{value:7.3f} ms  {name}")

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path,nargs="?")
    parser.add_argument("--deep",action="store_true")
    args = parser.parse_args()
    if args.output:prepare(args.source,args.output,args.deep)
    else:rank(args.source)
