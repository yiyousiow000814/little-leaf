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
	var tuft:Shader=load("res://terrain/cover/tuft.gdshader")
	var original=tuft.code
	var base=opt("base","stock")
	var alternate=FileAccess.get_file_as_string(opt("alt",""))
	if base!="stock":
		assert(original.replace("\r","")==FileAccess.get_file_as_string(opt("original","")).replace("\r",""))
		assert(alternate.length()>200)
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
			row["controls"]=[await write_scene(name,"all")]
			var lights=[]
			for n in root.find_children("*","Light3D",true,false):
				if n is DirectionalLight3D:continue
				if n.is_visible_in_tree() and n.light_energy!=0.:lights.append([n,n.light_energy])
			if lights.size()>12:
				push_error("too many individual lights")
				quit(2);return
			for i in range(-1,lights.size()):
				for j in lights.size():
					lights[j][0].visible=(i==j)
					lights[j][0].light_energy=lights[j][1] if i==j else 0.
				row["controls"].append(await write_scene(name,"only"+str(i)))
			for i in lights.size():
				for j in lights.size():
					lights[j][0].visible=(i!=j)
					lights[j][0].light_energy=lights[j][1] if i!=j else 0.
				row["controls"].append(await write_scene(name,"except"+str(i)))
			for pair in lights:
				pair[0].visible=true
				pair[0].light_energy=pair[1]
			row["controls"].append(await write_scene(name,"restored"))
			paused=false
			record.store_line(JSON.stringify(row));record.flush()
			print("VIEW ",name," ",ready.ok)
	quit()
