extends SceneTree
## Review helper only. All rendering/resources come from the real terrain/world.tscn.
## Captures only. No timing comparisons.
var opts:=OS.get_cmdline_user_args()
var world
var places
var stop
var quality
var out:=OS.get_environment("LL_BUNDLE_OUT")
var boot_usec:=0
var start_usec:=0
var condition: String
func opt(k:String,d:String)->String:
	for a in opts:
		if a.begins_with("--"+k+"="):return a.get_slice("=",1)
	return d
func vec(a:Array)->Vector3:return Vector3(float(a[0]),float(a[1]),float(a[2]))
func xyz(a:Vector3)->Array:return [a.x,a.y,a.z]
func _initialize():call_deferred("run")
func pending()->int:
	var n:=0
	for k in places.wanted:
		if not places.active.has(k):n+=1
	return n
func stable_wait()->Dictionary:
	var begin:=Time.get_ticks_usec()
	var frames:=0
	var stable:=0
	while Time.get_ticks_usec()-begin<38_000_000:
		await RenderingServer.frame_post_draw
		world.update_lod()
		world.atmosphere(float(Time.get_ticks_usec()-start_usec)*.000001)
		frames+=1
		if frames%15==0:places.focus(world.cam.position)
		if frames>=15 and pending()==0 and world.cover and world.cover.tufts.settled():
			stable+=1
			if stable>=6:break
		else:stable=0
	return {"ok":stable>=6,"ms":(Time.get_ticks_usec()-begin)*.001,"frames":frames,"wanted":places.wanted.size(),"active":places.active.size(),"missing":pending()}
var probe:SubViewport
func setup_probe():
	probe=SubViewport.new()
	probe.size=Vector2i(8,8)
	probe.disable_3d=true
	probe.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(probe)
	var rect=ColorRect.new()
	rect.size=Vector2(8,8)
	var mat=ShaderMaterial.new()
	mat.shader=Shader.new()
	mat.shader.code="shader_type canvas_item;render_mode unshaded;global uniform vec4 dd_look;global uniform float dd_night;global uniform vec3 dd_grass;void fragment(){COLOR=vec4(dd_look.x,dd_night,(dd_grass.r-1.)*2.,1.);}"
	rect.material=mat
	probe.add_child(rect)
func local_state()->Array:
	var found=[]
	for n in root.find_children("*","Light3D",true,false):
		if n is DirectionalLight3D:continue
		var rad:float=n.omni_range if n is OmniLight3D else n.spot_range
		var atten:float=n.omni_attenuation if n is OmniLight3D else n.spot_attenuation
		if n.is_visible_in_tree() and n.light_energy!=0.:
			found.append({"p":str(n.get_path()),"position":xyz(n.global_position),"energy":n.light_energy,"range":rad,"color":[n.light_color.r,n.light_color.g,n.light_color.b],"attenuation":atten,"mask":n.light_cull_mask,"shadow":n.shadow_enabled,"distance":n.global_position.distance_to(world.cam.global_position)})
	return found
func write_scene(name:String,tag:String)->Dictionary:
	for j in 5:await RenderingServer.frame_post_draw
	var ok=root.get_texture().get_image().save_png(out.path_join(name+"_"+tag+".png"))
	return {"tag":tag,"status":ok,"lights":local_state()}
func diagnose(name:String,tag:String)->Array:
	var initial=await write_scene(name,tag)
	var originals=[]
	for n in root.find_children("*","Light3D",true,false):
		if n is DirectionalLight3D:continue
		originals.append([n,n.visible,n.light_energy])
		n.visible=false
		n.light_energy=0.
	var off=await write_scene(name,tag+"0")
	for orig in originals:
		orig[0].light_energy=orig[2]
		orig[0].visible=orig[1]
	return [initial,off]
# Second-stage diagnostic only; no production runtime modifications.
const B_SHA="db9c85ea68671512e77626ada6687c51e75b4cf194d3eecbd708a50238f8626d"
const BULB=Vector3(7312.392267752715,65.89,8627.41420448822)
const ROI=Rect2i(509,810,163,238)
var diag_camera:Transform3D
var diag_subjects:Array=[]
var diag_lights:Array=[]
var diag_target:OmniLight3D
var diag_material:ShaderMaterial
var diag_source:String
func ray_check()->Dictionary:
	var minimum:float=INF
	var inside:int=0
	var rays:int=0
	for y in range(ROI.position.y,ROI.end.y):
		for x in range(ROI.position.x,ROI.end.x):
			var pixel:=Vector2(x+.5,y+.5)
			var origin:Vector3=world.cam.project_ray_origin(pixel)
			var direction:Vector3=world.cam.project_ray_normal(pixel)
			var offset:Vector3=diag_target.global_position-origin
			var t:float=maxf(0.,offset.dot(direction))
			var dist:float=(origin+direction*t).distance_to(diag_target.global_position)
			minimum=minf(minimum,dist)
			if dist<=diag_target.omni_range:inside+=1
			rays+=1
	return {"rays":rays,"inside":inside,"minimum":minimum,"range":diag_target.omni_range,"fov":world.cam.fov,"keep_aspect":world.cam.keep_aspect,"near":world.cam.near,"projection":world.cam.projection,"camera_transform":str(world.cam.global_transform),"roi":[ROI.position.x,ROI.position.y,ROI.end.x,ROI.end.y]}
func light_prepare()->bool:
	var matching:Array=[]
	for n in root.find_children("*","Light3D",true,false):
		if n is DirectionalLight3D:continue
		diag_lights.append([n,n.visible,n.light_energy,n.shadow_enabled])
		if n is OmniLight3D and n.global_position.distance_to(BULB)<.015 and n.is_visible_in_tree() and absf(n.light_energy-.88918)<.005 and absf(n.omni_range-4.75)<.0001 and absf(n.omni_attenuation-1.)<.0001 and n.shadow_enabled and n.light_cull_mask==4294967295:matching.append(n)
	if matching.size()!=1:return false
	diag_target=matching[0]
	return true
func only_selected(on:bool,shadows:bool):
	for row in diag_lights:
		var n:Light3D=row[0]
		n.visible=on and n==diag_target
		n.light_energy=row[2] if on and n==diag_target else 0.
		n.shadow_enabled=shadows if n==diag_target else row[3]
func restore_lights():
	for row in diag_lights:
		var n:Light3D=row[0]
		if not is_instance_valid(n):continue
		n.visible=row[1];n.light_energy=row[2];n.shadow_enabled=row[3]
func restored()->bool:
	for row in diag_lights:
		var n:Light3D=row[0]
		if not is_instance_valid(n) or n.visible!=row[1] or n.light_energy!=row[2] or n.shadow_enabled!=row[3]:return false
	for row in diag_subjects:
		if not is_instance_valid(row[0]) or row[0].material_override!=row[1]:return false
	return world.cam.global_transform==diag_camera
func ground_prepare()->Dictionary:
	var hits:Array=[]
	var eye:Vector3=world.cam.global_position
	for i in world.tiles.size():
		var tile:MeshInstance3D=world.tiles[i]
		var pos:=tile.global_position
		if Rect2(Vector2(pos.x,pos.z),Vector2(768,768)).has_point(Vector2(eye.x,eye.z)):hits.append([i,tile])
	if hits.size()!=1:return {"ok":false,"reason":"ambiguous actual bed tile"}
	var index:int=hits[0][0]
	var tile:MeshInstance3D=hits[0][1]
	if not tile.material_override is ShaderMaterial:return {"ok":false,"reason":"no real ShaderMaterial"}
	diag_material=tile.material_override
	if not diag_material.shader:return {"ok":false,"reason":"no actual shader"}
	diag_source=diag_material.shader.code
	if diag_material.shader.resource_path!="res://terrain/land.gdshader" or diag_source.sha256_text()!=B_SHA or int(diag_material.get_shader_parameter("layer"))!=0:return {"ok":false,"reason":"wrong public layer0 preimage","sha256":diag_source.sha256_text(),"path":diag_material.shader.resource_path}
	if not bool(diag_material.get_shader_parameter("connected")) or not bool(diag_material.get_shader_parameter("fine_page")):return {"ok":false,"reason":"not actual connected fine page"}
	var nodes:Array=[tile]
	if world.patches.has(index):nodes.append_array(world.patches[index])
	var detail:Array=[]
	for node in nodes:
		if not node is MeshInstance3D or node.material_override!=diag_material:return {"ok":false,"reason":"page child material differs; no overwrite"}
		diag_subjects.append([node,node.material_override])
		detail.append({"path":str(node.get_path()),"pos":xyz(node.global_position),"showing":node.is_visible_in_tree(),"mesh":str(node.mesh.resource_path),"aabb":str(node.get_aabb())})
	return {"ok":true,"index":index,"origin":xyz(tile.global_position),"corner":str(diag_material.get_shader_parameter("corner")),"count":nodes.size(),"sha256":diag_source.sha256_text(),"nodes":detail}
func bind_probe(code:String)->bool:
	var sh:=Shader.new()
	sh.code=code
	var copy:ShaderMaterial=diag_material.duplicate(false)
	copy.shader=sh
	for item in diag_material.shader.get_shader_uniform_list():
		var value=diag_material.get_shader_parameter(item.name)
		if value==null:continue
		copy.set_shader_parameter(item.name,value)
		if copy.get_shader_parameter(item.name)!=value:return false
	for row in diag_subjects:row[0].material_override=copy
	return true
func restore_ground():
	for row in diag_subjects:
		if is_instance_valid(row[0]):row[0].material_override=row[1]
func capture_probe(label:String,active_expected:int,sha256:String)->Dictionary:
	for n in 5:await RenderingServer.frame_post_draw
	var active:Array=local_state()
	var image:Image=root.get_texture().get_image()
	var ch0:=PackedInt32Array();var ch1:=PackedInt32Array();var ch2:=PackedInt32Array()
	var white:int=0
	for y in range(ROI.position.y,ROI.end.y):
		for x in range(ROI.position.x,ROI.end.x):
			var col:Color=image.get_pixel(x,y)
			var r:int=roundi(col.r*255.);var g:int=roundi(col.g*255.);var b:int=roundi(col.b*255.)
			ch0.append(r);ch1.append(g);ch2.append(b)
			if mini(r,mini(g,b))>=245:white+=1
	ch0.sort();ch1.sort();ch2.sort()
	var count:int=ch0.size()
	var save:int=image.save_png(out.path_join(label+".png"))
	var equal:bool=world.cam.global_transform==diag_camera
	var valid:bool=active.size()==active_expected and equal and save==OK
	if active_expected==1 and active.size()==1:
		valid=valid and active[0].p==str(diag_target.get_path()) and active[0].shadow==not label.ends_with("SHADOW_OFF") and absf(active[0].energy-.88918)<.005 and absf(active[0].range-4.75)<.0001 and absf(active[0].attenuation-1.)<.0001 and active[0].mask==4294967295
	var stat:Dictionary={"tag":label,"ok":valid,"save":save,"lights":active,"sha256":sha256,"roi_count":count,"nearwhite_pct":100.*white/count,"median":[ch0[count/2],ch1[count/2],ch2[count/2]],"equal_camera":equal}
	print("LOCAL2 ",JSON.stringify(stat))
	return stat
func run_local2()->Dictionary:
	var dir:=opt("probe-dir","")
	var manifest=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("probe_manifest.json")))
	if not manifest is Dictionary or manifest.get("baseline_sha256","")!=B_SHA:return {"ok":false,"reason":"wrong exact probe manifest"}
	var names:=opt("probes","ATT_CLASS_SPEC,ATT_CLASS_DIFF,ATT_VALUE_SPEC,P_DISTANCE,TERM_SPEC,TERM_DIFF,ZERO_SPEC,NDOT,LAMP_VALUE,LIGHT_COLOR").split(",",false)
	var source_codes:Dictionary={}
	for name in names:
		if not manifest.probes.has(name):return {"ok":false,"reason":"unknown probe "+name}
		var entry:Dictionary=manifest.probes[name]
		var code:String=FileAccess.get_file_as_string(dir.path_join("probes").path_join(entry.file))
		if code.sha256_text()!=entry.sha256:return {"ok":false,"reason":"probe hash mismatch "+name}
		source_codes[name]=code
	diag_camera=world.cam.global_transform
	if not light_prepare():return {"ok":false,"reason":"expected unique exact active indoor bulb not found"}
	var ground:Dictionary=ground_prepare()
	if not ground.ok:return ground
	var rays:Dictionary=ray_check()
	print("RAYS ",JSON.stringify(rays))
	var data:Dictionary={"ok":true,"ground":ground,"rays":rays,"target":str(diag_target.get_path()),"records":[]}
	only_selected(true,true)
	var a=await capture_probe("ORIGINAL_SHADOW_ON",1,B_SHA)
	data.records.append(a)
	only_selected(true,false)
	data.records.append(await capture_probe("ORIGINAL_SHADOW_OFF",1,B_SHA))
	only_selected(false,true)
	var off=await capture_probe("ORIGINAL_LOCAL_OFF",0,B_SHA)
	data.records.append(off)
	if not a.ok or not off.ok or not data.records[1].ok or a.nearwhite_pct<50. or off.nearwhite_pct>=1.:
		restore_lights();data.ok=false;data.reason="actual original white symptom did not reproduce";return data
	# Duplicate and rebind the exact source before any debug shader, ruling out
	# altered material parameters from the runtime material swap itself.
	if not bind_probe(diag_source):
		restore_ground();restore_lights();data.ok=false;data.reason="material parameter copy rejected";return data
	only_selected(true,true)
	var identity=await capture_probe("EXACT_CLONE_SHADOW_ON",1,B_SHA)
	data.records.append(identity)
	restore_ground()
	if not identity.ok or absf(identity.nearwhite_pct-a.nearwhite_pct)>2.:
		restore_lights();data.ok=false;data.reason="exact material clone did not reproduce";return data
	for name in names:
		if not bind_probe(source_codes[name]):
			data.ok=false;data.reason="material parameter copy rejected for "+name;break
		var code_sha:String=source_codes[name].sha256_text()
		only_selected(true,true)
		data.records.append(await capture_probe(name+"_SHADOW_ON",1,code_sha))
		if name in ["ATT_CLASS_SPEC","ATT_CLASS_DIFF","ATT_VALUE_SPEC","TERM_SPEC","TERM_DIFF","ZERO_SPEC","NDOT"]:
			only_selected(true,false)
			data.records.append(await capture_probe(name+"_SHADOW_OFF",1,code_sha))
		only_selected(false,true)
		data.records.append(await capture_probe(name+"_LOCAL_OFF",0,code_sha))
		restore_ground()
		for rec in data.records:
			if not rec.ok:data.ok=false
		if not data.ok:break
	restore_ground();restore_lights()
	data.restored_exact=restored()
	data.ok=data.ok and data.restored_exact
	return data

func run():
	condition=opt("condition","")
	var cases_path:=opt("cases","")
	if DisplayServer.get_name()=="headless" or out.is_empty() or cases_path.is_empty() or not condition in ["stock","full","petals-off"]:
		push_error("Native display, LL_BUNDLE_OUT, cases and condition required");quit(2);return
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if root.size!=Vector2i(1920,1080):
		push_error("Expected native 1920x1080, got "+str(root.size));quit(2);return
	if ProjectSettings.has_setting("shader_globals/dd_look")!=(condition!="stock"):
		push_error("Wrong production candidate for condition");quit(2);return
	var cases:Array=JSON.parse_string(FileAccess.get_file_as_string(cases_path))
	var names:=opt("cases-only","platform-along,platform-across,platform-centre,platform-walk").split(",",false)
	boot_usec=Time.get_ticks_usec();seed(765)
	var scene:PackedScene=load("res://terrain/world.tscn")
	if not scene:push_error("No production world");quit(2);return
	world=scene.instantiate()
	root.add_child(world)
	# Use original real world loads, atmosphere and collision. Disable only
	# default tour/camera-input polling so the same QA camera can drive A/B/C.
	world.set_process(false);world.manual=true
	if not world.connected or not world.has_node("places") or not world.has_node("SakuraStop") or world.cover==null:
		push_error("Incomplete connected world: no fallback allowed");quit(2);return
	places=world.get_node("places");stop=world.get_node("SakuraStop")
	quality=root.get_node("Quality")
	if quality.preset()!="high" or absf(root.scaling_3d_scale-1.)>.0001:
		push_error("Use high preset, internal scale 1.0");quit(2);return
	start_usec=Time.get_ticks_usec()
	DirAccess.make_dir_recursive_absolute(out)
	var record:=FileAccess.open(out.path_join("views.jsonl"),FileAccess.WRITE)
	if condition!="stock":setup_probe()
	var lamps=world.sky.world_lamps
	var approved=[]
	for idx in lamps.styles:
		if str(lamps.styles[idx][0]).begins_with("b20_v3:"):approved.append(idx)
	print("B20IDs ",approved.size()," ",approved)
	for c in cases:
		if not c.id in ["lamp2658-7"]:continue
		var focus=opt("selection","all")
		if focus=="lights" and not c.id.begins_with("lamp"):continue
		if focus=="small" and c.id.begins_with("platform-") and c.id!="platform-centre":continue
		if c.has("walk"):continue
		var eye:Vector3
		var target:Vector3
		if c.has("eye"):
			eye=vec(c.eye);target=vec(c.target)
		else:
			eye=Vector3(c.ground_eye[0],0.,c.ground_eye[1])
			eye.y=world.height_at(eye.x,eye.z,true)+1.7
			target=Vector3(c.ground_next[0],eye.y,c.ground_next[1])
		var dir:Vector3=(target-eye).normalized()
		for pose in ["day"]:
			var fixture=c.id.begins_with("lamp") or c.id.begins_with("dong-")
			if fixture and not pose in ["day","night"]:continue
			if focus=="small" and pose in ["drizzle","far"]:continue
			if c.id.begins_with("snow-") and not pose in ["day","night","rain"]:continue
			if c.station and (pose=="roof" or pose=="far"):continue
			var at:=eye
			var aim:=target
			if pose=="roof" or pose=="far":
				var far:bool=pose=="far"
				at=eye+Vector3.UP*(65. if far else 19.)-dir*(70. if far else 4.)
				aim=eye+dir*(52. if far else 15.)
			world.sky.rate=0.
			world.sky.hour=20. if pose=="night" else 14.
			world.sky.rain=.6 if pose=="rain" else (.175 if pose=="drizzle" else 0.)
			world.sky.target_rain=world.sky.rain
			world.cam.look_at_from_position(at,aim)
			world.cam.near=.047;world.cam.fov=72.
			world.update_lod(true)
			world.sky.advance(0.)
			var ready=await stable_wait()
			world.sky.advance(0.)
			for i in 5:await RenderingServer.frame_post_draw
			if c.id.begins_with("lamp"):
				await create_timer(.55).timeout
				print("CHECK ",c.id," ",pose," guard ",lamps.b20_land_valid," style ",lamps.styles.get(int(c.id.substr(4).split("-")[0]))," local ",lamps.b20_slot_state)
			var name=c.id+"_"+pose
			var status=root.get_texture().get_image().save_jpg(out.path_join(name+".jpg"),.965)
			var row={"name":name,"condition":condition,"renderer":RenderingServer.get_current_rendering_method(),"gpu":RenderingServer.get_video_adapter_name(),"hour":world.sky.hour,"rain":world.sky.rain,"eye":xyz(at),"aim":xyz(aim),"loaded":ready,"saved":status,"exposure":world.sky.env.tonemap_exposure}
			if probe:
				var val=probe.get_texture().get_image().get_pixel(4,4)
				row["shader_probe"]=[val.r,val.g,val.b]
			row["focus"]=root.has_focus()
			paused=true
			row["guard"]=lamps.b20_land_valid
			if not ready.ok:push_error("Stream not settled");quit(2);return
			row["local2"]=await run_local2()
			paused=false
			record.store_line(JSON.stringify(row));record.flush()
			print("VIEW ",name," ",ready.ok," local2 ",row.local2.ok)
			if not row.local2.ok:push_error("Invalid local2 diagnostic; HOLD");quit(3);return
	quit()
