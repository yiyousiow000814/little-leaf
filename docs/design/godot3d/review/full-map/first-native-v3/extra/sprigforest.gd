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
	var area=world.get_node("forest97")
	var shader:Shader=load("res://terrain/forest97/sprigs.gdshader")
	var saved=shader.code
	var orig=FileAccess.get_file_as_string(opt("original",""))
	var seen=[]
	for pos in [Vector2(3672,2664),Vector2(3240,8568),Vector2(24408,5256),Vector2(27288,10296)]:
		var eye=Vector3(pos.x,world.height_at(pos.x,pos.y,true)+3.,pos.y)
		world.sky.rate=0.
		world.sky.hour=14.
		world.sky.rain=0.
		world.sky.target_rain=0.
		world.cam.look_at_from_position(eye,eye+Vector3.FORWARD)
		world.update_lod(true)
		world.sky.advance(0.)
		var ready=await stable_wait()
		print("UNDERSTORY ",area.understory.size()," ready ",area.soil!=null)
		var closest=[]
		for sprout in area.understory.values():
			var mm=sprout.multimesh
			for j in mm.instance_count:
				var root3=mm.get_instance_transform(j).origin
				var where=Vector2(root3.x,root3.z)
				var d=where.distance_to(pos)
				if d<=80.:closest.append([d,where])
		closest.sort_custom(func(a,b):return a[0]<b[0])
		print("FOUND ",pos," ",closest.size())
		for pair in closest:
			if seen.size()>=4:break
			var where=pair[1]
			if seen.any(func(p):return p.distance_to(where)<7.):continue
			eye=Vector3(where.x,world.height_at(where.x,where.y,true)+2.6,where.y)
			world.cam.look_at_from_position(eye+Vector3(1.,0.,2.2),eye-Vector3.UP*2.35)
			world.update_lod(true)
			world.sky.advance(0.)
			ready=await stable_wait()
			if not ready.ok:continue
			var probe_rgb=probe.get_texture().get_image().get_pixel(4,4)
			if probe_rgb.r>.005:continue
			seen.append(where)
			var nodes=area.understory.values()
			paused=true
			for tag in ["a","off","old","again","restore"]:
				if tag=="off":
					for obj in nodes:obj.visible=false
				if tag=="old":
					for obj in nodes:obj.visible=true
					shader.code=orig
				if tag=="restore":shader.code=saved
				for j in 6:await RenderingServer.frame_post_draw
				var status=root.get_texture().get_image().save_png(out.path_join(str(seen.size())+tag+".png"))
				record.store_line(JSON.stringify({"n":seen.size(),"version":tag,"status":status,"camera":xyz(world.cam.position),"target":str(where),"probe":str(probe_rgb),"clusters":nodes.size()}))
				record.flush()
			paused=false
			if seen.size()%2==0:break
		if seen.size()>=4:break
	quit()
