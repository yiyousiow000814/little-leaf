"""Build an isolated Godot fixture. The checkout and player profile are read-only."""
import hashlib
import json
import argparse
import re
import io
import tarfile
import tempfile
import os
import shutil
import subprocess
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE="8d2c8560dedee919f18a5c08181606a903db3c78"
PIN="88a659fd302b797e9233a4b340ac80876a8053fa"


def git(*args):
 return subprocess.check_output(["git",*args],cwd=ROOT)


def source_contract():
 if git("rev-parse",SOURCE+":game").decode().strip()!=PIN:
  raise SystemExit("Missing pinned game tree "+PIN)
 master=json.loads(git("show",SOURCE+":tools/geometry_qa/master_geometry.json"))
 return master["production"]


def checkout(destination):
 # Extract only the reviewed game. Never copy editor state or local saves.
 data=git("archive","--format=tar",SOURCE,"game")
 with tarfile.open(fileobj=io.BytesIO(data)) as archive:
  archive.extractall(destination,filter="data")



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
 once("\tNeighborhood.draw_props(self,", '\tif terrain_stage:stage_break(-998.95,"exterior")\n\tNeighborhood.draw_props(self,')
 once("var collect_street=false","var separate_ground=false\nvar collect_street=false")
 once("if use_batched_ground:ground_art.draw_floor(self)","if separate_ground and clean_plate:pass\n\telif use_batched_ground:ground_art.draw_floor(self)")
 once("\t\t_draw_floor_mess(record)","\t\tif not (separate_ground and clean_plate):_draw_floor_mess(record)")
 once("var world_stage=false","var terrain_stage=false\nvar stage_hide=''\nvar world_stage=false")
 once("if not clean_plate:road_traffic.draw(self)", 'if not clean_plate and stage_hide!="cars":road_traffic.draw(self)')
 once("if not clean_plate:_draw_staff_ground_rings(show_service)", 'if not clean_plate and stage_hide!="rings":_draw_staff_ground_rings(show_service)')
 once("\t\t\tvar d=e.entry\n\t\t\tvar key:", '\t\t\tif stage_hide=="indoor":continue\n\t\t\tvar d=e.entry\n\t\t\tvar key:')
 once("if world_stage and clean_plate:continue", 'if (world_stage and clean_plate) or stage_hide=="street":continue')
 once("if not show_people:return", 'if not show_people or stage_hide=="street":return')
 return z


def stage(d):
 if d.exists() or d.resolve().is_relative_to(ROOT):
  raise SystemExit("Use a fresh directory outside the checkout")
 contract=source_contract()
 with tempfile.TemporaryDirectory() as tmp:
  checkout(tmp)
  adapt(Path(tmp)/"game",d,contract)


def adapt(src,d,contract):
 shutil.copytree(src,d,ignore=shutil.ignore_patterns(".godot","export_templates"))
 for f in ["wall_apron.gd","supervision.gd","perf_web.gd","perf_web.tscn","persistent_painter.gd","litter_coverage.gd","projected_world.gd","furniture_view.gd","layout_probe.gd","stage_checks.gd","presented_probe.gd","straight_alpha.gd","land_bake.gd","land_view.gd","sprite_pages.gd","limb_patch.gd","dining_detail.gd","ground_assets.gd","floor_strip.gdshader"]:
  shutil.copyfile(HERE/f,d/f)
 shutil.copyfile(ROOT/"game/scripts/main.gd",d/"scripts/main.gd")
 cafe=Path("scripts/rendering/illustrated_cafe.gd")
 shutil.copyfile(ROOT/"game"/cafe,d/cafe)
 for rel in ["scripts/core/cafe_model.gd","scripts/gameplay/cafe_checkout.gd","scripts/gameplay/cafe_dishwashing.gd","scripts/gameplay/cafe_interaction.gd","scripts/gameplay/dining_hit.gd","scripts/gameplay/dining_hit.gd.uid"]:
  shutil.copyfile(ROOT/"game"/rel,d/rel)
 for name in ["atlas_sprite.gd","atlas_sprite.gd.uid","asset_frames.gd","asset_frames.gd.uid","asset_cafe.gd", "asset_cafe.gd.uid", "asset_exterior.gd", "asset_exterior.gd.uid", "asset_terrain.gd", "asset_terrain.gd.uid","asset_steam.gd","asset_steam.gd.uid"]:
  source=ROOT/"game/scripts/rendering"/name
  if source.is_file():shutil.copyfile(source,d/"scripts/rendering"/name)
 identity=hashlib.sha256()
 for f in sorted([*HERE.glob("*.gd"),*HERE.glob("*.gdshader"),HERE/"stage.py",d/"scripts/main.gd",d/"scripts/core/cafe_model.gd",d/"scripts/gameplay/cafe_checkout.gd",d/"scripts/gameplay/cafe_dishwashing.gd",d/cafe,d/"scripts/rendering/atlas_sprite.gd",d/"scripts/gameplay/cafe_interaction.gd",d/"scripts/gameplay/dining_hit.gd",*d.glob("scripts/rendering/asset_*.gd")],key=lambda p:p.name):
  identity.update(f.name.encode()+b"\\0"+f.read_bytes())
 (d/"candidate.sha").write_text(SOURCE+"/"+identity.hexdigest())
 axes=contract["world_half_axes"]
 source=(d/cafe).read_text()
 grass=re.search(r'art_draw_rect\(Rect2\(Vector2.ZERO,size\),Color\("([0-9a-f]+)"\)\)',source)[1]
 (d/"art_units.gd").write_text("extends RefCounted\nconst TILE=Vector2(%s,%s)\n"%tuple(axes)+"const GRASS=Color(\""+grass+"\")\n")
 p=d/"project.godot"
 p.write_text(p.read_text().replace('run/main_scene="res://main.tscn"','run/main_scene="res://perf_web.tscn"'))
 p=d/'export_presets.cfg'
 p.write_text((src/'export_presets.cfg').read_text().replace('include_filter="','include_filter="candidate.sha,traffic.bin,cafe_planes.bin,planes.sha,steam.bin,steam.sha,terrain.json,ground_scene_live.bin,ground_live.bin,dining_live.bin,detail_live.bin,exterior.json,exterior_live.json,ground_scene.bin,ground.bin,dining.bin,detail.bin,land13.bin,land26.bin,land104.bin,joint.bin,terrain.bin,terrain_live.bin,land.bin,land_live.bin,wide.bin,wide_live.bin,arch.bin,world.bin,shift.bin,small.bin,service.bin,meal.bin,'))
 for file in ['illustrated_cafe','directional_character_art']:
  rel=Path('scripts/rendering')/(file+'.gd')
  z=(d/rel).read_text()
  if file=='illustrated_cafe':
   i=z.index('\tfor guest in game.model.customers:',z.index('# Admission and painting share'))
   j=z.index('func _paint_rows(',i)
   k=z.index('\t\t\tvar d=e.entry\n\t\t\tvar key:',j)
   l=z.index('\t\t\t_native_indoor_guest_call=false',k)
   live=z[i:j]+'\tfor e in entities:\n\t\tif not e.has("motion_key"):continue\n\t\tcurrent_actor=e\n'+'\n'.join(x[1:] for x in z[k:l].splitlines())+'\n'
   live=live.replace('\t\tif frame_library == null or not _frame_actor(e,pose,action,moving,seated,payload,progress,reach):\n\t','')
   live=live.replace('art_transform(p,0,','_art_transform=Transform2D(0,').replace('if game.wall_detail else 1.0))','if game.wall_detail else 1.0),0,p+_presentation_offset)')
   live=live.replace("_presentation_item(","stage_item(")
   live=live.replace("_table_surface_point(","stage_table_surface(")
   live=live.replace("for guest in game.model.customers:", """for guest in game.model.customers:
		if terrain_stage and quiet_stage and not stage_chairs.has(int(guest.table_id)):
			stage_chairs[int(guest.table_id)]=int(guest.chair_id)""")
   live=live.replace("\t\tcharacter(Vector2.ZERO,", """		var slot=null
		if terrain_stage and quiet_stage:
			var n=rows.size()
			slot=stage_seated(e,pose,action,moving,payload,progress,reach)
			if rows.size()!=n:continue
		character(Vector2.ZERO,""")
   live+='\t\tif slot!=null:slot.row=rows.back()\n'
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
	# A hidden artist has no _draw epilogue. The last actor transform
	# otherwise makes render_bounds_visible bypass the viewport guard.
	if terrain_stage and quiet_stage:_art_transform=Transform2D(0,_presentation_offset)
	staging_tick+=1
	stage_chairs.clear()
	rows=[]
	if not quiet_stage:_begin_drawing_lookups()
	var entities=[]
	var show_service=true
'''+live+'''	current_actor={}
	_native_indoor_guest_call=false
	_native_indoor_sweep_call=false
	if terrain_stage and quiet_stage:retire_seats()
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


def requests(path):
 # Feed an observed failed lifecycle receipt back to the offline writer.
 # Data only. The part artist remains authoritative for every pixel.
 doc=json.loads(Path(path).read_text(encoding="utf-8"))
 if len(doc["data"])!=3600 or len(doc["lifetime"])!=31 or doc["errors"]:
  raise ValueError("Expected a complete lifecycle trace")
 result=[]
 for name in doc["info"][1]:
  item=json.loads(name)
  if not isinstance(item,list) or len(item)<3 or not isinstance(item[0],str):
   raise ValueError("Invalid request")
  kind=item[0]
  if len(item)!={"head":6,"wear":4,"body":4,"prop":5}.get(kind) or type(item[2])!=bool:
   raise ValueError(name)
  if kind!="prop" and (type(item[1])!=int or item[1]<0):
   raise ValueError(name)
  if kind=="wear" and type(item[3])!=bool:
   raise ValueError(name)
  if kind=="head" and any(type(flag)!=bool for flag in item[3:5]):
   raise ValueError(name)
  if kind in ("body","head") and not re.fullmatch("[0-9a-fA-F]{6,8}",item[-1]):
   raise ValueError(name)
  if kind=="prop" and not all(re.fullmatch("[a-z_0-9]+",v) for v in [item[1],*item[3:]]):
   raise ValueError(name)
  result.append(item)
 if not result or len(result)>512:
  raise ValueError("Expected a bounded nonempty demand list")
 return json.dumps(result,separators=(",",":"))


def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("scratch",type=Path)
 parser.add_argument("arms",nargs="*",default=["bake","V","A","B","C","D","E","M"])
 parser.add_argument("--service-parts",type=Path,help="Optional original #573 register and equipment source")
 parser.add_argument("--texture-pack",action="store_true",help="Export W rings and live traffic with J dining detail after Jbake")
 parser.add_argument("--requests",type=Path,help="Rejected WLLong result for a new WLbake")
 parser.add_argument("--engine",default=os.environ.get("GODOT_BIN","godot"))
 parser.add_argument("--planes",type=Path,help="Trusted compiled #567 wall bundle")
 parser.add_argument("--steam",type=Path,help="Matching #566 original ribbon arrays")
 args=parser.parse_args()
 root=args.scratch.resolve()
 if root.exists() or root.is_relative_to(ROOT):
  parser.error("Use a fresh scratch directory outside this repository")
 project=root/"stage"
 stage(project)
 if args.planes:
  if not args.steam:parser.error("The live comparison requires matching steam")
  shutil.copyfile(args.planes,project/"cafe_planes.bin")
  shutil.copyfile(args.steam,project/"steam.bin")
  (project/"planes.sha").write_text(hashlib.sha256(args.planes.read_bytes()).hexdigest())
 for scenario in ["import"]+args.arms:
  *variants,arm=scenario.split("_")
  if set(variants)-set("sharp sheets bundled packets compiled persistent cast planes zoom pan split reuse unlit clear native nohi nocaps nostrips nodining noland ring photo steam watch fault apron".split()) or {"zoom","pan"}.issubset(variants):
   parser.error("Invalid experiment")
  if "sheets" in variants and (not {"native","planes"}.issubset(variants) or not (project/"traffic.bin").is_file()):
   parser.error("sheets requires native, planes and Jbake --texture-pack")
  if "bundled" in variants and "packets" not in variants:
   parser.error("bundled requires packets")
  if "packets" in variants and "compiled" not in variants:
   parser.error("packets requires compiled")
  if "compiled" in variants and "persistent" not in variants:
   parser.error("compiled requires persistent")
  if "persistent" in variants and "cast" not in variants:
   parser.error("persistent requires cast")
  if "cast" in variants and "planes" not in variants:
   parser.error("cast requires planes")
  if "planes" in variants and (not args.planes or arm not in ("WM","WLM","W13M","W26M","W104M","W104Z","GZ","GLZ")):
   parser.error("Use --planes and a live M or Z scenario")
  if variants and arm.endswith("bake"):parser.error("Use the canonical bake")
  if "native" in variants and arm not in ["WM","WLM","W13M","W26M","W104M","GZ","GLZ"]:parser.error("Expected original renderer")
  population=next((str(n) for n in [13,26,104] if arm.startswith("W"+str(n))),"")
  if population and arm[1+len(population):] not in ("bake","M","Z","E","V","Vp","Ep","Vk","Ek"):
   parser.error("Unknown population mode")
  if not population and arm not in "import GLbake GLVi GLEi GLZ Gbake GVi GEi GZ Jbake JZ JV JVa JVp JVk JVh JEh JVi JEi WVk WEk WLVk WLEk WEp WVp WLEp WLVp Wbake WE WM WV WLbake WLLong WLE WLM WLV WLY WLX WLR WLS WEa WVa WLEa WLVa Fbake FE FM FV FLbake FLE FLM FLV Z QZ Qbake QV QM QE QLbake QLV QLM QLE QLX QLY bake Sbake Hbake HD Lbake LM LE LV A B C D D13 D26 D104 E V M SM SE SV".split():
   parser.error("Unknown arm")
  if not (population and arm.endswith(("M","Z"))) and arm not in ["import","WM","FM","WLM","FLM","WLY","WLS","GLZ","GZ","JZ","Z","QZ","A","M","SM","LM","QM","QLM","QLY"] and not arm.endswith("bake"):
   prerequisite={"S":"small.bin","L":"service.bin","H":"meal.bin"}.get(arm[0],"arch.bin")
   if arm.startswith("Q"):prerequisite="shift.bin" if arm.startswith("QL") else "world.bin"
   if arm[0] in "WFJG":
    live=arm[1]=="L"
    prerequisite=("ground_scene" if arm[0]=="G" else "joint" if arm[0]=="J" else "wide" if arm[0]=="F" else "land"+population)+("_live" if live else "")+".bin"
    if not (project/("terrain_live.bin" if live else "terrain.bin")).is_file():
     parser.error("Missing terrain")
   if not (project/prerequisite).is_file():
    parser.error("Run the matching bake first")
  out=root/scenario
  out.mkdir()
  profile=str(out/"profile")
  env=dict(os.environ,HOME=profile,APPDATA=profile,LOCALAPPDATA=profile,
           XDG_CONFIG_HOME=profile,XDG_CACHE_HOME=profile,XDG_DATA_HOME=profile,
           PERF_OUTPUT=str(out),PERF_SCENE=scenario)
  env["LEAF_BAKE_REQUESTS"]=requests(args.requests) if args.requests and arm=="WLbake" else ""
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
   if arm=="GLbake":
    shutil.copyfile(out/"steam.bin",project/"steam.bin")
    (project/"steam.sha").write_text(hashlib.sha256((out/"steam.bin").read_bytes()).hexdigest())
   if arm[0] in "WFJG":
    if arm=="Jbake":
     for name in ("detail.bin","dining.bin"):shutil.copyfile(out/name,project/name)
     if args.texture_pack:
      with (out/"texture.log").open("wb") as stream:
       subprocess.run([args.engine,"--headless","--path",str(project),"--quit-after","20",
                       "--script",str(HERE/"export_traffic.gd"),"--",out/"arch.bin",project/"traffic.bin",
                       project/"joint.bin",out/"dining.bin",*([args.service_parts.resolve()] if args.service_parts else [])],env=env,stdout=stream,stderr=subprocess.STDOUT,timeout=90,check=True)
      if "ERROR:" in (out/"texture.log").read_text() or not (project/"traffic.bin").is_file():
       raise SystemExit("Incomplete live texture export")
    suffix="_live.bin" if arm[1]=="L" else ".bin"
    if arm[0]=="G":
     from sparse import compile_layout
     plan=compile_layout(out)
     (project/("exterior"+suffix.replace(".bin",".json"))).write_text(json.dumps(plan))
     for name in ("ground","dining","detail"):
      shutil.copyfile(out/(name+".bin"),project/(name+suffix))
    shutil.copyfile(out/"terrain.bin",project/("terrain"+suffix))
    manifest={"res://"+f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in project.glob("terrain*.bin")}
    (project/"terrain.json").write_text(json.dumps(manifest))
    if not (arm=="Jbake" and args.texture_pack):
     shutil.copyfile(out/"arch.bin",project/(("ground_scene" if arm[0]=="G" else "joint" if arm[0]=="J" else "wide" if arm[0]=="F" else "land"+population)+suffix))
    continue
   shutil.copyfile(out/"arch.bin",project/{"Qbake":"world.bin","QLbake":"shift.bin","Sbake":"small.bin","Hbake":"meal.bin","Lbake":"service.bin"}.get(arm,"arch.bin"))
  elif arm!="import":
   row=json.loads((out/"result.json").read_text())
   if "pan" in variants and arm in ("GVi","GLVi"):
    reference=root/("pan_GLZ" if arm=="GLVi" else "pan_GZ")/"result.json"
    if not reference.exists():parser.error("Capture the matching pan reference first")
    original=json.loads(reference.read_text())
    if len(row.get("trace",[]))!=198 or row["trace"]!=original["trace"] or row["camera_digest"]!=original["camera_digest"]:
     raise SystemExit("Pan motion mismatch")
   elif arm.endswith(("V","Va","Vp","Vk","Vh","Vi")) and row["info"][2]==0:
    raise SystemExit("No validation rows")
   if arm in ("C","D","E","V","HD","D13","D26","D104") and row["actors"]!=int(arm[1:] if arm.startswith("D") and len(arm)>1 else 52):
    raise SystemExit("Unexpected population")
   if arm=="HD":
    states,overlays,n,err,_=row["contact"]
    if len(states)!=4 or not overlays or not n or err>0.001:
     raise SystemExit("Contact coverage failed")
   if row["errors"] or len(row["data"])!=(3600 if arm=="WLLong" else 150) or row["info"][1] or row["info"][3]:
    raise SystemExit(str(out))
   phase=row["supervision"]["phases"][-2][0]
   if phase=="timing":
    print(scenario,"diagnostic only, P95 ms",sorted(v[0] for v in row["data"])[(95*len(row["data"])-1)//100]/1000)
   else:
    print(scenario,phase,"excluded from timing")


if __name__=="__main__":
 main()
