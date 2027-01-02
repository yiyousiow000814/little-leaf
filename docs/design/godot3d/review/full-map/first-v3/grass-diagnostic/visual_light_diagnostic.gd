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
## Review-only light isolation. Never import this helper into game runtime.
## Enumerate actual Light3D nodes under the SceneTree, including interior and
## vehicle pools as well as street lamps; no source assumption by owner.
func local_light_nodes()->Array[Light3D]:
	var found:Array[Light3D]=[]
	for light in root.find_children("*","Light3D",true,false):
		if light is Light3D and not light is DirectionalLight3D:
			found.append(light as Light3D)
	return found
func local_light_rows(nodes:Array[Light3D],eye:Vector3,aim:Vector3)->Array:
	var rows:Array=[]
	for light in nodes:
		if not is_instance_valid(light):continue
		var distance:float=light.global_position.distance_to(eye)
		var aim_distance:float=light.global_position.distance_to(aim)
		var light_range:float=0.
		var attenuation:float=0.
		var cone:float=0.
		if light is OmniLight3D:
			light_range=light.omni_range;attenuation=light.omni_attenuation
		elif light is SpotLight3D:
			light_range=light.spot_range;attenuation=light.spot_attenuation;cone=light.spot_angle
		var rgb:Color=light.light_color
		var row:Dictionary={"path":str(light.get_path()),"type":light.get_class(),"world_pos":xyz(light.global_position),"axis":xyz(-light.global_transform.basis.z.normalized()),"eye_distance":distance,"aim_distance":aim_distance,"range":light_range,"attenuation":attenuation,"cone":cone,"energy":light.light_energy,"color":[rgb.r,rgb.g,rgb.b],"node_visible":light.visible,"visible":light.is_visible_in_tree(),"cull_mask":light.light_cull_mask,"shadow":light.shadow_enabled,"negative":light.light_negative}
		if light.light_projector!=null:row["projector"]=light.light_projector.resource_path
		rows.append(row)
	return rows
func active_light_count(nodes:Array[Light3D])->int:
	var n:int=0
	for light in nodes:
		if is_instance_valid(light) and light.is_visible_in_tree() and absf(light.light_energy)>.000001:n+=1
	return n
func isolate_locals(name:String,eye:Vector3,aim:Vector3)->Dictionary:
	var original_pause:bool=paused
	paused=true
	# Capture both views at exactly the manager case transform; global shader
	# TIME may continue independently, so retain the actual before/after timestamps.
	for n in 2:await RenderingServer.frame_post_draw
	var original_camera:Transform3D=world.cam.global_transform
	var nodes:Array[Light3D]=local_light_nodes()
	var inventory:Array=local_light_rows(nodes,eye,aim)
	var active_before:int=active_light_count(nodes)
	var original:Array=[]
	for light in nodes:
		original.append([light,light.visible,light.light_energy])
	var normal_at:int=Time.get_ticks_usec()
	var normal_save:int=root.get_texture().get_image().save_jpg(out.path_join(name+".jpg"),.965)
	for light in nodes:
		light.visible=false
		light.light_energy=0.
	for n in 5:await RenderingServer.frame_post_draw
	var after_nodes:Array[Light3D]=local_light_nodes()
	var active_after:int=active_light_count(after_nodes)
	var off_at:int=Time.get_ticks_usec()
	var off_save:int=root.get_texture().get_image().save_jpg(out.path_join(name+"_local_off.jpg"),.965)
	var equal_camera:bool=world.cam.global_transform==original_camera
	for row in original:
		if is_instance_valid(row[0]):
			row[0].visible=row[1]
			row[0].light_energy=row[2]
	var restored:int=active_light_count(local_light_nodes())
	var exact_restore:bool=true
	for state in original:
		if not is_instance_valid(state[0]) or state[0].visible!=state[1] or state[0].light_energy!=state[2]:exact_restore=false
	paused=original_pause
	var ok:bool=active_after==0 and after_nodes.size()==nodes.size() and restored==active_before and exact_restore and equal_camera and normal_save==OK and off_save==OK
	return {"ok":ok,"normal_saved":normal_save,"off_saved":off_save,"normal_usec":normal_at,"off_usec":off_at,"count":nodes.size(),"active_before":active_before,"active_off":active_after,"active_restored":restored,"exact_restore":exact_restore,"equal_camera":equal_camera,"light_rows":inventory}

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
	var names:=opt("cases-only","lamp2658-7,lamp2659-7,lamp1749-7,lamp536-7").split(",",false)
	var local_off:=opt("local-off","yes")=="yes"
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
		if not c.id in names:continue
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
		for pose in ["day","night","drizzle","rain","roof","far"]:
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
			var isolation:Dictionary={}
			var status:int
			if local_off:
				isolation=await isolate_locals(name,at,aim)
				status=isolation.normal_saved
			else:
				status=root.get_texture().get_image().save_jpg(out.path_join(name+".jpg"),.965)
				isolation={"light_rows":local_light_rows(local_light_nodes(),at,aim),"active_before":active_light_count(local_light_nodes())}
			var row={"name":name,"condition":condition,"renderer":RenderingServer.get_current_rendering_method(),"gpu":RenderingServer.get_video_adapter_name(),"hour":world.sky.hour,"rain":world.sky.rain,"eye":xyz(at),"aim":xyz(aim),"loaded":ready,"saved":status,"exposure":world.sky.env.tonemap_exposure}
			row["local_light_diagnostic"]=isolation
			if probe:
				var val=probe.get_texture().get_image().get_pixel(4,4)
				row["shader_probe"]=[val.r,val.g,val.b]
			row["focus"]=root.has_focus()
			record.store_line(JSON.stringify(row));record.flush()
			print("VIEW ",name," ",ready.ok," local-active ",isolation.active_before," isolated ",isolation.get("ok","inventory_only"))
			if local_off and not isolation.ok:push_error("Invalid local isolation; hold this evidence");quit(3);return
	quit()
