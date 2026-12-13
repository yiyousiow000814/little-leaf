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
    "rendering/asset_cafe": "_draw _paint_native_character character _frame_actor _frame_item _draw_wall_slice painter_order _begin_drawing_lookups _present_layer _assign_resident",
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
    return text[:header.start()]+"\n".join(body)+text[header.end():]

def prepare(source, output):
    shutil.copytree(source,output)
    names = ["outside targeted scripts", "pre to post draw residual"]
    for path, functions in TARGETS.items():
        file = output/"scripts"/(path+".gd")
        code = file.read_text(encoding="utf8")
        for func in functions.split():
            code = wrap(code,func,len(names))
            names.append(path.split("/")[-1]+"."+func)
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
    assert "exclusive_us.append" in code
    file.write_bytes(code.encode())
    stamp = output/"candidate.sha"
    stamp.write_bytes((stamp.read_text().strip()+"/trace-"+hashlib.sha256(Path(__file__).read_bytes()).hexdigest()).encode())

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
    args = parser.parse_args()
    if args.output:prepare(args.source,args.output)
    else:rank(args.source)
