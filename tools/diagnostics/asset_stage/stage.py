"""Build an isolated Godot fixture. The checkout and player profile are read-only."""
import json
import argparse
import os
import shutil
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PIN="fa37d18c6c4411b9e329685a9188fa9fad11cc3f"


def exterior(z):
 def once(old,new):
  nonlocal z
  if z.count(old)!=1:
   raise ValueError("Exterior source changed at "+old)
  z=z.replace(old,new)

 once("var clean_plate=false",(HERE/"exterior.gd.inc").read_text()+"\nvar clean_plate=false")
 once("\tif not clean_plate:road_traffic.draw(self)",'\tstage_break(-997.9,"floor")\n\tif not clean_plate:road_traffic.draw(self)')
 once("\tif not clean_plate:_draw_staff_ground_rings(show_service)",'\tstage_break(-996.9,"floor effects")\n\tif not clean_plate:_draw_staff_ground_rings(show_service)')
 once("\tfor actor in bus_stop_pedestrians.entries", """	if world_stage and clean_plate:
		stage_break(-998.8 if under_roof else -998.6,"bus shelter")
		return
	for actor in bus_stop_pedestrians.entries""")
 once("\t\tvar pose=bus_stop_pedestrians.motion.sample(actor.key)", """		street_actor(actor.key,-998.9 if under_roof else -998.7,rows.size())
		var pose=bus_stop_pedestrians.motion.sample(actor.key)""")
 once("\t\t\tNeighborhood.draw_oriented_car(self,entry.position,entry.heading,entry.color)", """			if collect_street:continue
			stage_break(-800.0+entry.position.x+entry.position.y,"1%06d"%street_index)
			Neighborhood.draw_oriented_car(self,entry.position,entry.heading,entry.color)""")
 once("\tvar next_tree=0\n\tfor entry in entries:","\tvar next_tree=0\n\tvar street_index=0\n\tfor entry in entries:\n\t\tstreet_index+=1")
 if z.count("_draw_depth_tree(scenery_trees[next_tree])")!=2:
  raise ValueError("Street ordering changed")
 z=z.replace("_draw_depth_tree(scenery_trees[next_tree])","stage_tree(scenery_trees[next_tree])")
 once("\t\tvar is_guest=entry.has(\"guest\")","\t\tif world_stage and clean_plate:continue\n\t\tvar is_guest=entry.has(\"guest\")")
 once("\t\tvar pose=motion.sample(key) if is_guest else street_pedestrians.motion.sample(key)", """		street_actor(key,-800.0+entry.position.x+entry.position.y,"%06d"%street_index)
		var pose=motion.sample(key) if is_guest else street_pedestrians.motion.sample(key)""")
 once("\t_finish_drawing_lookups()\n\treturn rows","\tif world_stage:collect_exterior()\n\t_finish_drawing_lookups()\n\treturn rows")
 once("\t_set_art_matrix(Transform2D(rotation,scale,0.0,offset+_presentation_offset))","""	if collect_street:
		_art_transform=Transform2D(rotation,scale,0.0,offset+_presentation_offset)
		return
	_set_art_matrix(Transform2D(rotation,scale,0.0,offset+_presentation_offset))""")
 once("var world_stage=false","var stage_hide=''\nvar world_stage=false")
 once("if not clean_plate:road_traffic.draw(self)", 'if not clean_plate and stage_hide!="cars":road_traffic.draw(self)')
 once("if not clean_plate:_draw_staff_ground_rings(show_service)", 'if not clean_plate and stage_hide!="rings":_draw_staff_ground_rings(show_service)')
 once("\t\t\tvar d=e.entry\n\t\t\tvar key:", '\t\t\tif stage_hide=="indoor":continue\n\t\t\tvar d=e.entry\n\t\t\tvar key:')
 once("if world_stage and clean_plate:continue", 'if (world_stage and clean_plate) or stage_hide=="street":continue')
 once("if not show_people:return", 'if not show_people or stage_hide=="street":return')
 return z


def stage(d):
 src=ROOT/"game"
 tree=subprocess.check_output(["git","rev-parse","HEAD:game"],cwd=ROOT,text=True).strip()
 if tree!=PIN or subprocess.check_output(["git","status","--porcelain","--","game"],cwd=ROOT):
  raise SystemExit("Requires clean matching game tree "+PIN)
 if d.is_relative_to(ROOT):
  raise SystemExit("Use a new directory outside the checkout")
 shutil.copytree(src,d,ignore=shutil.ignore_patterns(".godot","export_templates"))
 for f in ["perf_web.gd","perf_web.tscn","persistent_painter.gd","litter_coverage.gd","projected_world.gd","furniture_view.gd","layout_probe.gd","stage_checks.gd","presented_probe.gd","straight_alpha.gd"]:
  shutil.copyfile(HERE/f,d/f)
 p=d/"project.godot"
 p.write_text(p.read_text().replace('run/main_scene="res://main.tscn"','run/main_scene="res://perf_web.tscn"'))
 p=d/'export_presets.cfg'
 p.write_text((src/'export_presets.cfg').read_text().replace('include_filter="','include_filter="arch.bin,world.bin,shift.bin,small.bin,service.bin,meal.bin,'))
 for file in ['illustrated_cafe','directional_character_art']:
  rel=Path('scripts/rendering')/(file+'.gd')
  z=(src/rel).read_text()
  if file=='illustrated_cafe':
   i=z.index('\tfor guest in game.model.customers:',z.index('# Admission and painting share'))
   j=z.index('\t# Preserve the exact depth comparator',i)
   k=z.index('\t\t\tvar d=e.entry\n\t\t\tvar key:',j)
   l=z.index('\t\t\t_native_indoor_guest_call=false',k)
   live=z[i:j]+'\tfor e in entities:\n\t\tif not e.has("motion_key"):continue\n\t\tcurrent_actor=e\n'+'\n'.join(x[1:] for x in z[k:l].splitlines())+'\n'
   live=live.replace('art_transform(p,0,','_art_transform=Transform2D(0,').replace('if game.wall_detail else 1.0))','if game.wall_detail else 1.0),0,p+_presentation_offset)')
   live=live.replace("_presentation_item(","stage_item(")
   # The split is emitted immediately after its source body. Keep the
   # original second sample for capture so V has an independent oracle.
   live=live.replace("\t\tcurrent_actor=e", """		if quiet_stage and e.get("reach_overlay",false):
			var front=rows.back().duplicate()
			assert(front[0]==e.motion_key and front[7].hide_reach)
			front[7]=front[7].duplicate()
			front[7].hide_reach=false
			front[7].reach_overlay=true
			front[8]=e.depth
			rows.append(front)
			continue
		current_actor=e""")
   z=z.replace('func _draw():','''var quiet_stage=false
var record_stage=false
var current_actor={}
var rows=[]
var boundaries=[]
var sheet_callback:Callable
func live_rows():
	rows=[]
	if not quiet_stage:_begin_drawing_lookups()
	var entities=[]
	var show_service=true
'''+live+'''	current_actor={}
	_native_indoor_guest_call=false
	_native_indoor_sweep_call=false
	_finish_drawing_lookups()
	return rows

func _draw():
	if sheet_callback.is_valid():
		sheet_callback.call(self)
		return
	if quiet_stage:return
	if record_stage:boundaries.clear()
''').replace('var e:Dictionary=entities[slot]','''var e:Dictionary=entities[slot]
		if record_stage:boundaries.append([canvas_stream.cursor,e.depth,str(e.type)+str(e.entry.get("id",0)),e.has("motion_key")])''')
   z=z.replace('\tvar phase = float(pose.get("phase", 0))','''	if not current_actor.is_empty():
		rows.append([current_actor.motion_key,_art_transform,species,away,moving,float(pose.get("phase",0)),staff,options,current_actor.depth,str(current_actor.type)+str(current_actor.entry.get("id",0))])
		return
	var phase = float(pose.get("phase", 0))''')
  else:
   v=z[z.index('func draw(artist:'):z.index(' if not overlay and waiter_tablet.enabled and back:')]
   z+='\n'+v.replace('func draw(','func solve(').replace(' if not overlay:ellipse',' if false:ellipse')+''' var nod=waiter_tablet.head_attention
 var top=origin+(dining_pose.head_offset if not dining_pose.is_empty() else Vector2.ZERO)+Vector2(-.25,.85)*nod
 var bend=cooking_pose if not cooking_pose.is_empty() else pickup_pose
 if not washing_pose.is_empty():bend=washing_pose.near
 return [origin,legs,near_shoulder,near_tip,far_shoulder,far_tip,fur,shadow,cloth,top,bend,cleaning_pose,dining_pose]
'''
  z=z.replace("var quiet_stage=false","var clean_plate=false\nvar quiet_stage=false").replace("\troad_traffic.draw(self)","\tif not clean_plate:road_traffic.draw(self)").replace("\t_draw_staff_ground_rings(show_service)","\tif not clean_plate:_draw_staff_ground_rings(show_service)")
  if file=="illustrated_cafe":z=exterior(z)
  (d/rel).write_text(z)

 cleanup=d/"scripts/gameplay/cafe_manual_cleanup.gd"
 text=cleanup.read_text()
 original="   var paint=HitPaint.new(art,screen)\n   MessArt.draw(paint,record)"
 if text.count(original)!=1:
  raise ValueError("Cleanup source changed")
 text=text.replace("var hovered:Dictionary={}",'var coverage=preload("res://litter_coverage.gd").new()\nvar hovered:Dictionary={}')
 text=text.replace(original,"""   var nominated=false
   if art.quiet_stage:
    nominated=coverage.hit([ledger,id],art,record,screen)
   else:
    var paint=HitPaint.new(art,screen)
    MessArt.draw(paint,record)
    nominated=paint.hit""").replace("if paint.hit:return {}","if nominated:return {}")
 cleanup.write_text(text)


def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("scratch",type=Path)
 parser.add_argument("arms",nargs="*",default=["bake","V","A","B","C","D","E","M"])
 parser.add_argument("--engine",default=os.environ.get("GODOT_BIN","godot"))
 args=parser.parse_args()
 root=args.scratch.resolve()
 if root.exists() or root.is_relative_to(ROOT):
  parser.error("Use a fresh scratch directory outside this repository")
 project=root/"stage"
 stage(project)
 for arm in ["import"]+args.arms:
  if arm not in "import Z QZ Qbake QV QM QE QLbake QLV QLM QLE QLX QLY bake Sbake Hbake HD Lbake LM LE LV A B C D D13 D26 D104 E V M SM SE SV".split():
   parser.error("Unknown arm")
  if arm not in ["import","Z","QZ","A","M","SM","LM","QM","QLM","QLY"] and not arm.endswith("bake"):
   prerequisite={"S":"small.bin","L":"service.bin","H":"meal.bin"}.get(arm[0],"arch.bin")
   if arm.startswith("Q"):prerequisite="shift.bin" if arm.startswith("QL") else "world.bin"
   if not (project/prerequisite).is_file():
    parser.error("Run the matching bake first")
  out=root/arm
  out.mkdir()
  profile=str(out/"profile")
  env=dict(os.environ,HOME=profile,APPDATA=profile,LOCALAPPDATA=profile,
           XDG_CONFIG_HOME=profile,XDG_CACHE_HOME=profile,XDG_DATA_HOME=profile,
           PERF_OUTPUT=str(out),PERF_SCENE=arm)
  flags=["--headless","--import"] if arm=="import" else [
    "--resolution","1360x880","--fixed-fps","60","--disable-vsync","--audio-driver","Dummy"]
  log=out/"engine.log"
  with log.open("wb") as stream:
   subprocess.run([args.engine,"--path",str(project),*flags],env=env,
      stdout=stream,stderr=subprocess.STDOUT,timeout=180,check=True)
  if "ERROR:" in log.read_text(errors="replace"):
   raise SystemExit(str(log))
  if arm.endswith("bake"):
   meta=json.loads((out/"calibration.json").read_text())
   cursor=0
   for offset,width,height in sorted(entry["mask"] for entry in [*meta["actors"].values(),*meta["layers"]]):
    if offset!=cursor or min(width,height)<1:
     raise SystemExit("Bad alpha plane extent")
    cursor+=width*height
   if cursor!=(out/"coverage.a8").stat().st_size or not meta["items"]:
    raise SystemExit("Incomplete calibration")
   shutil.copyfile(out/"arch.bin",project/{"Qbake":"world.bin","QLbake":"shift.bin","Sbake":"small.bin","Hbake":"meal.bin","Lbake":"service.bin"}.get(arm,"arch.bin"))
  elif arm!="import":
   row=json.loads((out/"result.json").read_text())
   if arm.endswith("V") and row["info"][2]==0:
    raise SystemExit("No validation rows")
   if arm in ("C","D","E","V","HD","D13","D26","D104") and row["actors"]!=int(arm[1:] if arm.startswith("D") and len(arm)>1 else 52):
    raise SystemExit("Unexpected population")
   if arm=="HD":
    states,overlays,n,err,_=row["contact"]
    if len(states)!=4 or not overlays or not n or err>0.001:
     raise SystemExit("Contact coverage failed")
   if row["errors"] or len(row["data"])!=150 or row["info"][1] or row["info"][3]:
    raise SystemExit(str(out))
   print(arm,"FPS",150e6/sum(v[0] for v in row["data"]))


if __name__=="__main__":
 main()
