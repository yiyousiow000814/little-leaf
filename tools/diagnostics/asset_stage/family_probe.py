"""Suppression diagnostics on a frozen post-draw. Never use for performance qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path

import shutil

import subprocess

import stage

PROBE = """
# Observe logical state transitions only. The driver can merge or split these.
var state_counts={}
var last_state=[]
func observe_state(node, family):
 if not node.visible:return
 if node.get_script()==art.NativeDrawNode:
  for part in node.shapes:
   if part!=null:observe_state(part,family)
  return
 if node.get_script()!=preload("res://scripts/rendering/cafe_shape_2d.gd") or node.draw_method==&"":return
 var tex=null
 for value in node.draw_arguments:
  if value is Texture2D:
   tex=value.atlas if value is AtlasTexture else value
   break
 var mat=node.material
 var state=[tex,mat,mat.shader if mat is ShaderMaterial else null,node.draw_method]
 if not state_counts.has(family):state_counts[family]=[0,0,0,0,0,0]
 var row=state_counts[family]
 row[0]+=1
 if not last_state.is_empty():
  for k in 4:
   if last_state[k]!=state[k]:row[k+1]+=1
  if state==last_state:row[5]+=1
 last_state=state

# Conservative triangle classification after shader scale and UV displacement.
# Counts do not include occlusion, fragment discard or the pavement underlay.
func classify(data,scale,view,contour,target):
 var ids=data[Mesh.ARRAY_INDEX]
 var pts=data[Mesh.ARRAY_VERTEX]
 var offsets=data[Mesh.ARRAY_TEX_UV]
 for i in range(0,ids.size(),3):
  var first=pts[ids[i]]*scale
  if contour:first+=offsets[ids[i]]
  var second=pts[ids[i+1]]*scale
  if contour:second+=offsets[ids[i+1]]
  var third=pts[ids[i+2]]*scale
  if contour:third+=offsets[ids[i+2]]
  var box=Rect2(first,Vector2.ZERO).expand(second).expand(third)
  if not box.intersects(view,true):
   target[0]+=1
  elif view.encloses(box):
   target[1]+=1
   target[3]+=absf((second-first).cross(third-first))*.5
  else:target[2]+=1

# Re-evaluate the exact retained grass window without changing live commands.
# Smaller spans increase the number of bounds checks at a window crossing.
func grass_ranges(bg):
 var result={}
 if not bg.compiled or bg.grass_data.is_empty():return result
 var points=bg.grass_data[Mesh.ARRAY_VERTEX]
 for stride in [72, 24, 12, 6, 3]:
  var tested=0
  var retained=0
  for part in bg.grass_regions:
   var ids=part[1]
   for start in range(0,ids.size(),stride):
    var stop=mini(start+stride,ids.size())
    var bounds=Rect2(points[ids[start]],Vector2.ZERO)
    for i in range(start+1,stop):bounds=bounds.expand(points[ids[i]])
    tested+=1
    if bounds.grow(1).intersects(bg.grass_view,true):retained+=stop-start
  result[str(stride)]=[tested,retained]
 return result

func visibility(bg):
 var grass=[0,0,0,0.0]
 var contours=[0,0,0,0.0]
 var mesh=bg.blades if bg.compiled else art.grass_mesh
 if mesh!=null:classify(mesh.surface_get_arrays(0),bg.previous_scale,bg.last_view,false,grass)
 for packet in bg.packets:
  if packet[1]!=null and (bg.compiled or packet[4]):
   classify(packet[1].surface_get_arrays(0),bg.previous_scale,bg.last_view,true,contours)
 return {"grass":grass,"contours":contours,"grass_ranges":grass_ranges(bg)}


func census():
 started=false
 sweep_tick=-1
 get_tree().paused=true
 art.set_process(false)
 game.set_process(false)
 var buckets={}
 var cpu=preload("res://family_times.gd").samples.duplicate(true)
 var bg=art.background_cache
 buckets["roads"]=[bg.geometry_items[0],bg.geometry_items[2]]
 buckets["pavement"]=[bg.geometry_items[1]]
 buckets["grass"]=[]
 for node in art._visible_objects:
  var name=str(node.appearance[0][0])
  if name in ["shelter-front","shelter-back","bus","car"]:name="traffic"
  if name in ["wall-slice","asset-wall"]:name="openings"
  if name=="furniture" and node.appearance[0][2].kind in ["stove","beverage","sink","register"]:name="workstation"
  if name=="station-part":name="workstation"
  if name=="chair-atlas":name="furniture"
  if not buckets.has(name):buckets[name]=[]
  buckets[name].append(node.get_canvas_item())
  if name=="character":
   for part in node.shapes:
    if not part.visible:continue
    if part.get_meta("prop_revision",-1)==node.paint_revision:
     if not buckets.has("equipment"):buckets["equipment"]=[]
     buckets["equipment"].append(part.get_canvas_item())
    elif part.get_script()==art.NativeDrawNode:
     var part_name=str(part.appearance[0][0])
     if not buckets.has(part_name):buckets[part_name]=[]
     buckets[part_name].append(part.get_canvas_item())
 for node in art._visible_shapes:
  var name=node.get_meta("family_probe","unclassified")
  if not buckets.has(name):buckets[name]=[]
  buckets[name].append(node.get_canvas_item())
 var labels={}
 for key in buckets:
  if key in ["head","torso","apparel"]:continue
  for rid in buckets[key]:labels[rid]=key
 for node in art.get_children():
  if node is Node2D and labels.has(node.get_canvas_item()):
   observe_state(node,labels[node.get_canvas_item()])
 var result={}
 var baseline=[]
 for name in ["all"]+buckets.keys()+["restore"]:
  if name=="grass":RenderingServer.canvas_item_clear(bg.canvas)
  for rid in buckets.get(name,[]):RenderingServer.canvas_item_set_visible(rid,false)
  var costs=[]
  var counter=[]
  for i in 9:
   await RenderingServer.frame_post_draw
   if i>=3:costs.append(Time.get_ticks_usec()-pre_us)
   counter=[Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)]
  costs.sort()
  if name=="all":baseline=counter
  result[name]=[baseline[0]-counter[0],baseline[1]-counter[1],counter,costs]
  if name=="grass":RenderingServer.canvas_item_add_mesh(bg.canvas,(bg.blades if bg.compiled else art.grass_mesh).get_rid(),Transform2D(0,Vector2.ONE*bg.previous_scale,0,Vector2.ZERO),Color.WHITE)
  for rid in buckets.get(name,[]):RenderingServer.canvas_item_set_visible(rid,true)
 print("CENSUS ",JSON.stringify({"bounds":visibility(bg),"cpu":cpu,"counters":result,"states":state_counts,"retained_indices":[bg.total,bg.grass_total],"submitted_indices":[bg.submitted,bg.grass_visible]}))
"""


def measure(d, path, methods):
    p = d / "scripts" / (path + ".gd")
    s = p.read_text()
    for name in methods:
        header, = [line for line in s.splitlines() if line.startswith("func " + name + "(")]
        args = header.split("(", 1)[1].split(")", 1)[0]
        params = ", ".join(field.split(":")[0].split("=")[0].strip() for field in args.split(","))
        label = path.split("/")[-1] + "." + name
        start = header + "\n\tvar probe_start = Time.get_ticks_usec()\n"
        tail = f'\tpreload("res://family_times.gd").record("{label}", Time.get_ticks_usec()-probe_start)\n\n'
        s = s.replace(header, start + f"\tprobe_{name}({params})\n" + tail +
                      header.replace("func ", "func probe_"), 1)
    p.write_bytes(s.encode())


def instrument(d):
    (d / "family_times.gd").write_text("""extends RefCounted
static var samples={}
static func record(key,cost):
 if not samples.has(key):samples[key]=[0,0]
 samples[key][0]+=1
 samples[key][1]+=cost
""")

    p=d/'scripts/rendering/illustrated_cafe.gd'
    s=p.read_text()
    for k,expr in [
        ('decor','Neighborhood.draw_props(self,'),
        ('traffic','if not clean_plate and stage_hide'),
        ('floor','if separate_ground and clean_plate:pass'),
        ('openings','_parcel_ground(hovered_parcel)'),
        ('mess','for record in game.service_guests.values()+game.floor_tasks.messes.values():'),
        ('trees','_scenery_tree(Vector2(13.5,-.5)'),
        ('live','for slot in order:')]:
        a='\n\t'+expr
        if a not in s:
            raise ValueError(expr)
        s=s.replace(a,'\n\tprobe_family="'+k+'"'+a,1)
    s=s.replace('\n\t\t\t_draw_depth_tree(e)','\n\t\t\tprobe_family="trees"\n\t\t\t_draw_depth_tree(e)\n\t\t\tprobe_family="live"').replace('func _submit_native_world_shape','var probe_family=""\nfunc _submit_native_world_shape').replace('\n\t_next_shapes.append(shape)','\n\t_next_shapes.append(shape)\n\tshape.set_meta("family_probe",probe_family)')
    s=s.replace('\n\t\t\t\t_draw_world_bubble(anchor,bubble_symbol)','\n\t\t\t\tprobe_family="bubbles"\n\t\t\t\t_draw_world_bubble(anchor,bubble_symbol)\n\t\t\t\tprobe_family="live"')
    p.write_bytes(s.encode())
    # Mark only the newly submitted prop commands. An unchanged parent may
    # legitimately reuse them. A later paint revision invalidates the mark.
    p = d / "scripts/rendering/asset_cafe.gd"
    lines = []
    for number, line in enumerate(p.read_text().splitlines()):
        call = line.lstrip()
        if call.startswith(("waiter_tablet.draw_", "a._draw_floor_tools(", "a._action_prop(")):
            indent = line[:-len(call)]
            lines.extend([indent + f"var before{number} = slot.shape_cursor", line,
                          indent + f"for offset in range(before{number}, slot.shape_cursor):",
                          indent + '\tslot.shapes[offset].set_meta("prop_revision", slot.paint_revision)'])
        else:
            lines.append(line)
    p.write_bytes(("\n".join(lines) + "\n").encode())
    measure(d, "world/ambient_road_traffic", ["draw"])
    measure(d, "rendering/illustrated_ground", ["draw_floor"])
    measure(d, "rendering/illustrated_cafe", ["_draw_world_bubble", "_paint_furniture_body", "_draw_staff_ground_rings"])
    measure(d, "rendering/asset_cafe", ["_draw_depth_tree", "_draw_floor_mess", "_draw_wall_slice"])
    p=d/'perf_web.gd'
    s=p.read_text().replace('var phase="timing" if job in ["M","E"] else "diagnostic"','var phase="suppression"').replace('  var now=Time.get_ticks_usec()\n  if live_artist:', '''  if n==0:preload("res://family_times.gd").samples.clear()
  if n==74:
   await census()
   get_tree().quit()
   return
  var now=Time.get_ticks_usec()
  if live_artist:''')
    if "await census()" not in s or 'phase="suppression"' not in s:
        raise ValueError("unrecognized harness")
    p.write_bytes((s + PROBE).encode())
    (d/'candidate.sha').write_text("suppression/" + hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def probe(project, root, engine):
    if root.is_relative_to(stage.ROOT):
        raise ValueError("Use a fresh directory outside the checkout")
    root.mkdir(parents=True)
    d = root / "project"
    shutil.copytree(project, d, ignore=shutil.ignore_patterns("export_templates", ".godot"))
    instrument(d)
    for job in ["import", "packets_compiled_persistent_cast_planes_WM", "bundled_packets_compiled_persistent_cast_planes_WM"]:
        out = root / job
        profile = out / "profile"
        profile.mkdir(parents=True)
        env = dict(os.environ, PERF_SCENE=job, PERF_OUTPUT=str(out))
        for key in ("APPDATA", "LOCALAPPDATA", "HOME", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME"):
            env[key] = str(profile)
        flags = ["--headless", "--import"] if job == "import" else [
            "--resolution", "1360x880", "--audio-driver", "Dummy", "--fixed-fps", "60", "--disable-vsync"]
        log = out / "engine.log"
        with log.open("wb") as stream:
            subprocess.run([engine, "--path", d, *flags], env=env, check=True, stdout=stream,
                           stderr=subprocess.STDOUT, timeout=180)
        if "ERROR:" in log.read_text(errors="replace"):
            raise ValueError(str(log))
        if job == "import":
            continue
        line, = [x for x in log.read_text().splitlines() if x.startswith("CENSUS ")]
        data = json.loads(line[7:])
        if data["counters"]["restore"][:2] != [0, 0] or not data["states"]:
            raise ValueError("unrestored or absent controls")
        if data["bounds"]["grass_ranges"]["72"][1] != data["submitted_indices"][1]:
            raise ValueError("grass window does not reproduce the live selection")
        data["parent"] = (project/"candidate.sha").read_text().strip()
        (out/"counts.json").write_text(json.dumps(data, indent=2))
        print(job, data["counters"]["all"][2])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Prepared stage.py output's stage directory")
    parser.add_argument("output", type=Path)
    parser.add_argument("--engine", default=os.environ.get("GODOT_BIN", "godot"))
    args = parser.parse_args()
    probe(args.project.resolve(), args.output.resolve(), args.engine)
