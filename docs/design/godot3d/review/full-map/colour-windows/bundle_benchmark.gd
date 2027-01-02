extends SceneTree
## Review helper only. All rendering/resources come from the real terrain/world.tscn.
## Run on a genuine integrated GPU, native display, no headless mode.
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
	while Time.get_ticks_usec()-begin<90_000_000:
		await RenderingServer.frame_post_draw
		world.update_lod()
		world.atmosphere(float(Time.get_ticks_usec()-start_usec)*.000001)
		frames+=1
		if frames%15==0:places.focus(world.cam.position)
		if frames>=60 and pending()==0 and world.cover and world.cover.tufts.settled():
			stable+=1
			if stable>=30:break
		else:stable=0
	return {"ok":stable>=30,"ms":(Time.get_ticks_usec()-begin)*.001,"frames":frames,"wanted":places.wanted.size(),"active":places.active.size(),"missing":pending()}
func stats(raw:Array)->Dictionary:
	if raw.is_empty():return {}
	var a:=raw.duplicate();a.sort()
	var sum:=0.;var over:=[0,0,0,0]
	for v in a:
		sum+=float(v)
		for j in 4:
			if float(v)>[16.666667,33.333333,50.,100.][j]:over[j]+=1
	return {"n":a.size(),"mean_ms":sum/a.size(),"p50_ms":a[ceili(a.size()*.5)-1],"p95_ms":a[ceili(a.size()*.95)-1],"p99_ms":a[ceili(a.size()*.99)-1],"max_ms":a[-1],"count_over_16_33_50_100_ms":over,"wall_hz":a.size()*1000./sum if sum>0. else 0.}
func count_stats(raw:Array)->Dictionary:
	if raw.is_empty():return {}
	var a:=raw.duplicate();a.sort()
	return {"median":a[ceili(a.size()*.5)-1],"p95":a[ceili(a.size()*.95)-1],"max":a[-1]}
func petals()->Dictionary:
	if not is_instance_valid(stop.group):return {"loaded":false,"instances":0,"batches":0,"triangles_if_all_drawn":0}
	var counts={}
	var batches:=0
	var instances:=0
	var tri:=0
	var ranges:={}
	var sliders:=0
	for n in stop.group.find_children("*","MultiMeshInstance3D",true,false):
		var multi:MultiMesh=n.multimesh
		if not multi or not multi.mesh or multi.mesh.get_surface_count()==0:continue
		var mat:Material=multi.mesh.surface_get_material(0)
		var is_petal:=false
		var label:="stock"
		if mat is ShaderMaterial and mat.shader and mat.shader.resource_path=="res://terrain/sakura_stop/petals.gdshader":
			is_petal=true
			label="flying" if float(mat.get_shader_parameter("fall"))>.5 else "settled"
		elif mat is StandardMaterial3D and mat.albedo_color.is_equal_approx(Color("ffcdde")) and multi.instance_count==248 and n.has_meta("quality_range"):
			is_petal=true
		if not is_petal:continue
		batches+=1;instances+=multi.instance_count
		counts[label]=int(counts.get(label,0))+multi.instance_count
		if n.has_meta("quality_range"):sliders+=1
		var limit:String=str(n.visibility_range_end)
		ranges[limit]=int(ranges.get(limit,0))+multi.instance_count
		var faces:int=multi.mesh.surface_get_array_index_len(0)
		if faces<=0:faces=multi.mesh.surface_get_array_len(0)
		tri+=multi.instance_count*faces/3
	return {"loaded":true,"instances":instances,"batches":batches,"by_type":counts,"by_visibility_end_m":ranges,"quality_linked_batches":sliders,"triangles_if_all_drawn":tri}
func state()->Dictionary:
	var r={"hour":world.sky.hour,"rain":world.sky.rain,"camera":xyz(world.cam.global_position),"tonemap_exposure":world.sky.env.tonemap_exposure}
	if condition!="stock":
		r["dd_look"]=str(RenderingServer.global_shader_parameter_get("dd_look"))
		r["dd_grass"]=str(RenderingServer.global_shader_parameter_get("dd_grass"))
		r["dd_night"]=RenderingServer.global_shader_parameter_get("dd_night")
	return r
func correct_census(c:Dictionary,at_station:bool)->bool:
	if not at_station:return true
	if not c.loaded:return false
	if condition=="stock":return int(c.instances)==2480 and int(c.batches)==10 and int(c.quality_linked_batches)==10
	if condition=="petals-off":return int(c.instances)==0
	return int(c.instances)>=15070 and int(c.instances)<=22870 and int(c.quality_linked_batches)==0
func mount(case:Dictionary)->Dictionary:
	var mount_start:=Time.get_ticks_usec()
	var was_station_loaded:=is_instance_valid(stop.group)
	if world.walk.enabled:world.walk.leave()
	world.sky.rate=0.
	world.sky.hour=float(opt("hour","14"))
	world.sky.rain=float(opt("rain","0"))
	world.sky.target_rain=world.sky.rain
	var eye:Vector3
	var target:Vector3
	if case.has("eye"):
		eye=vec(case.eye);target=vec(case.target)
	else:
		eye=Vector3(float(case.ground_eye[0]),0.,float(case.ground_eye[1]))
		eye.y=world.height_at(eye.x,eye.z,true)+1.7
		target=Vector3(float(case.ground_next[0]),eye.y,float(case.ground_next[1]))
	world.cam.look_at_from_position(eye,target)
	world.cam.near=.047;world.cam.fov=72.
	var focus_started:=Time.get_ticks_usec()
	world.update_lod(true)
	world.sky.advance(0.)
	var sync_ms:=float(Time.get_ticks_usec()-focus_started)*.001
	var ready=await stable_wait()
	ready["focus_sync_ms"]=sync_ms
	ready["mount_total_ms"]=(Time.get_ticks_usec()-mount_start)*.001
	ready["station_preloaded"]=was_station_loaded
	ready["petals"]=petals();ready["state"]=state()
	if not ready.ok or not correct_census(ready.petals,bool(case.station)):ready["ok"]=false;return ready
	if case.get("walk",false):
		# Select a genuine platform top for initial spawn, not an inferred DEM
		# or a manually fabricated collider. No teleport during timed motion.
		world.walk.enter(eye)
		for _i in 4:await physics_frame
		world.walk.refresh()
		var ray:=PhysicsRayQueryParameters3D.create(Vector3(eye.x,float(case.start_floor_y)+.45,eye.z),Vector3(eye.x,float(case.start_floor_y)-.45,eye.z),1)
		ray.hit_back_faces=true
		var hit:Dictionary=world.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty() or not stop.group.is_ancestor_of(hit.collider) or absf(hit.position.y-float(case.start_floor_y))>.025 or hit.normal.y<.72 or world.walk.barrier(hit.position):
			ready["ok"]=false;ready["spawn_failure"]="no verified clear platform surface";return ready
		world.walk.foot=hit.position
		world.walk.spawn_origin=hit.position
		world.walk.spawn_retry=0.
		world.cam.position=world.walk.foot+Vector3.UP*world.walk.EYE
		world.cam.look_at(target)
		ready["spawn_floor"]=xyz(hit.position)
		ready["player_eye"]=world.walk.EYE
		ready["mount_total_ms"]=(Time.get_ticks_usec()-mount_start)*.001
	return ready
func sample(case:Dictionary,phase:String,loaded:Dictionary)->Dictionary:
	var raw:=[];var proc:=[];var phys:=[];var draws:=[];var faces:=[];var objects:=[];var mem:=[];var cams:=[];var driver:=[]
	var walk:bool=case.get("walk",false)
	var goal:Vector3=vec(case.target) if case.has("target")else Vector3.ZERO
	var dt:=1./60.
	var last:=Time.get_ticks_usec()
	var start:=last
	var number:=int(opt("frames","600"))
	var limit:=float(opt("walk_seconds","25"))
	var no_move:=0
	var length:=0.
	var complete:=not walk
	var initial:Vector3=world.cam.position
	for i in (18000 if walk else number):
		if walk and Time.get_ticks_usec()-start>int(limit*1000000.):break
		var before:Vector3=world.cam.position
		var t0:=Time.get_ticks_usec()
		if walk:
			var v:Vector3=goal-world.walk.foot
			v.y=0.
			if v.length()<.35:complete=true;break
			world.cam.basis=Basis.looking_at(v.normalized(),Vector3.UP)
			world.walk.move(dt,v.normalized()*1.48)
		else:
			world.update_lod()
		world.atmosphere(float(Time.get_ticks_usec()-start_usec)*.000001)
		driver.append((Time.get_ticks_usec()-t0)*.001)
		await RenderingServer.frame_post_draw
		var now:=Time.get_ticks_usec()
		var elapsed:=float(now-last)*.001;last=now
		raw.append(elapsed);dt=clampf(elapsed*.001,.001,.08)
		proc.append(Performance.get_monitor(Performance.TIME_PROCESS)*1000.)
		phys.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.)
		draws.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		faces.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		objects.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME))
		mem.append(Performance.get_monitor(Performance.MEMORY_STATIC))
		cams.append(xyz(world.cam.position))
		if walk:
			var change:=Vector2(world.cam.position.x-before.x,world.cam.position.z-before.z).length()
			length+=change
			no_move=no_move+1 if change<.001 else 0
			if no_move>90:break
	var result={"condition":condition,"id":case.id,"phase":phase,"load":loaded,"wall_ms":stats(raw),"process_ms":stats(proc),"physics_ms":stats(phys),"qa_driver_ms":stats(driver),"draw_stats":count_stats(draws),"primitive_stats":count_stats(faces),"object_stats":count_stats(objects),"static_memory_peak_bytes":mem.max() if not mem.is_empty()else 0,"gpu_memory_end_bytes":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),"walk_completed":complete,"walk_metres":length,"start_camera":xyz(initial),"end_camera":xyz(world.cam.position),"actual_weather":state(),"pending_end":pending(),"raw_wall_ms":raw,"raw_process_ms":proc,"raw_physics_ms":phys,"raw_draw_calls":draws,"raw_primitives":faces,"raw_objects":objects,"camera_xyz":cams}
	if not raw.is_empty():result["worst_camera"]=cams[raw.find(raw.max())]
	return result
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
	var f:=FileAccess.open(out.path_join("samples.jsonl"),FileAccess.WRITE)
	var meta={"condition":condition,"engine":Engine.get_version_info().string,"gpu":RenderingServer.get_video_adapter_name(),"gpu_vendor":RenderingServer.get_video_adapter_vendor(),"gpu_type":RenderingServer.get_video_adapter_type(),"renderer":RenderingServer.get_current_rendering_method(),"cpu":OS.get_processor_name(),"cpu_threads":OS.get_processor_count(),"viewport":str(root.size),"scale":root.scaling_3d_scale,"msaa":root.msaa_3d,"taa":root.use_taa,"vsync":DisplayServer.window_get_vsync_mode(),"fps_cap":Engine.max_fps,"preset":quality.preset(),"plants_reach":quality.reach("plants",1.),"regions":places.regions.size(),"cells":places.cells.size(),"boot_ms":(start_usec-boot_usec)*.001}
	f.store_line(JSON.stringify({"meta":meta}));f.flush();print("BUNDLE_META ",JSON.stringify(meta))
	var failed:=0
	var selected:=0
	for case in cases:
		if not names.has(case.id):continue
		selected+=1
		var loaded:Dictionary=await mount(case)
		if not loaded.ok:
			f.store_line(JSON.stringify({"condition":condition,"id":case.id,"failure":loaded}));f.flush();failed+=1;continue
		var row:=await sample(case,"first",loaded)
		f.store_line(JSON.stringify(row));f.flush()
		print("BUNDLE ",case.id," first P95 ",row.wall_ms.get("p95_ms",-1)," count ",row.wall_ms.get("n",0)," walk_completed ",row.walk_completed)
		if case.get("walk",false) and not row.walk_completed:failed+=1
		if not case.get("walk",false):
			row=await sample(case,"warm",loaded)
			f.store_line(JSON.stringify(row));f.flush()
		if opt("trace-slider","0")=="1" and bool(case.station):
			var before:=petals()
			quality.choose("plants",0,false)
			await RenderingServer.frame_post_draw
			var low:=petals()
			quality.choose("plants",3,false)
			await RenderingServer.frame_post_draw
			var best:=petals()
			quality.choose("plants",2,false)
			await RenderingServer.frame_post_draw
			f.store_line(JSON.stringify({"id":case.id,"diagnostic":"live plants slider after timing only","high":before,"few":low,"most":best,"restored_high":petals()}));f.flush()
	if selected!=names.size():failed+=1
	f.store_line(JSON.stringify({"selected":selected,"failed":failed}));f.close()
	world.queue_free()
	for _i in 4:await process_frame
	quit(0 if failed==0 else 1)
