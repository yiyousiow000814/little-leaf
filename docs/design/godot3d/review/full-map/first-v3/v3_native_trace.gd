extends SceneTree
## QA-only driver. Uses the connected production world, never writes res://.
## Outside camera movement is normal 70 m/s free flight at ground+4, NOT walking.
const REGIONS=["fogport","dukou","huwei","qiaotou","dongcha","crane","cherry"]
const SW=["town/shell","terrain/places/street_stone","terrain/places/distant","terrain/hand/lime","terrain/hand/snowgate"]
var args:=OS.get_cmdline_user_args()
var world
var places
var quality
var stop
var out:FileAccess
var candidate:=false
var diagnostic:=false
var profile:=false
var lost_focus:=false
var boot_start:=0
var running_start:=0
var bad:=0
var frame_rows:Array=[]
var previous_tick:=0
func opt(name:String,default:String)->String:
	for a in args:
		if a.begins_with("--"+name+"="):return a.get_slice("=",1)
	return default
func v3(a:Array)->Vector3:return Vector3(float(a[0]),float(a[1]),float(a[2]))
func xyz(v:Vector3)->Array:return [v.x,v.y,v.z]
func _initialize()->void:run.call_deferred()
func pending()->int:
	var n:=0
	for k in places.wanted:
		if not places.active.has(k):n+=1
	return n
func write(row:Dictionary)->void:
	out.store_line(JSON.stringify(row));out.flush()
func sky_state()->Dictionary:
	var s=world.sky
	var row={"hour":s.hour,"rain":s.rain,"target_rain":s.target_rain,"exposure":s.env.tonemap_exposure}
	if candidate:
		row["lit"]=s.day_lit;row["shut"]=s.day_shut;row["busy"]=s.day_busy
		row["marked"]=SW.map(func(key):return load("res://"+key+".gdshader").code.begins_with("#define DD_LIT\n"))
	return row
func petals()->Dictionary:
	var rows:Array=[]
	if is_instance_valid(stop.group):
		for n in stop.group.find_children("*","MultiMeshInstance3D",true,false):
			var mm:MultiMesh=n.multimesh
			if not mm or not mm.mesh or mm.mesh.get_surface_count()==0:continue
			var mat:Material=mm.mesh.surface_get_material(0)
			var fly:=false
			var is_petal:=false
			if mat is ShaderMaterial and mat.shader and mat.shader.resource_path=="res://terrain/sakura_stop/petals.gdshader":
				is_petal=true;fly=float(mat.get_shader_parameter("fall"))>.5
			elif not candidate and mat is StandardMaterial3D and mat.albedo_color.is_equal_approx(Color("ffcdde")) and mm.instance_count==248 and n.has_meta("quality_range"):
				is_petal=true
			if not is_petal:continue
			if diagnostic:n.visible=false
			var indices:int=mm.mesh.surface_get_array_index_len(0)
			var tris:int=(indices if indices>0 else mm.mesh.surface_get_array_len(0))/3
			rows.append({"count":mm.instance_count,"fly":fly,"end":n.visibility_range_end,"margin":n.visibility_range_end_margin,"fade":mat.get_shader_parameter("reach") if candidate else null,"quality_link":n.has_meta("quality_range"),"tris":tris,"visible":n.visible,"shadow":n.cast_shadow})
	var count:=0;var flying:=0;var tris:=0
	for row in rows:
		count+=row.count;tris+=row.count*row.tris
		if row.fly:flying+=row.count
	return {"groups":rows.size(),"instances":count,"air":flying,"triangles_if_all_drawn":tris,"rows":rows}
func petal_ok(c:Dictionary,step:int)->bool:
	var ground:=[10.,15.,20.,28.]
	var air:=[14.,21.,28.,39.2]
	if candidate and (c.groups!=361 or c.air!=1470 or c.instances<15070 or c.instances>22870):return false
	if not candidate and (c.groups!=10 or c.instances!=2480):return false
	for row in c.rows:
		var want:float=air[step] if row.fly else ground[step]
		if not row.quality_link or row.shadow!=0 or not is_equal_approx(row.end,want):return false
		if candidate and (row.tris!=12 or not is_equal_approx(float(row.fade),want-(7.1 if row.fly else 3.55))):return false
	return true
func view(eye:Vector3,to:Vector3,near:float=.047,fov:float=72.)->void:
	world.cam.look_at_from_position(eye,to)
	world.cam.near=near;world.cam.fov=fov
func drive()->float:
	var t:=Time.get_ticks_usec()
	world.update_lod()
	world.atmosphere(float(Time.get_ticks_usec()-running_start)*.000001)
	return float(Time.get_ticks_usec()-t)*.001
func settle()->Dictionary:
	var t:=Time.get_ticks_usec();var count:=0;var stable:=0
	world.update_lod(true)
	while Time.get_ticks_usec()-t<90_000_000:
		drive();await RenderingServer.frame_post_draw
		count+=1
		if count%15==0:places.focus(world.cam.global_position)
		if count>=60 and pending()==0 and world.cover.tufts.settled() and (not candidate or not world.sky.day_busy):
			stable+=1
			if stable>=40:break
		else:stable=0
	return {"ok":stable>=40,"ms":float(Time.get_ticks_usec()-t)*.001,"presented":count,"pending":pending(),"sky":sky_state(),"petals":petals(),"gpu_mem":RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)}
func clock_(hour:float,rain:float)->void:
	world.sky.rate=0.;world.sky.hour=hour
	world.sky.rain=rain;world.sky.target_rain=rain
	# Outside the measured window only. Production sky then advances itself.
	world.sky.advance(0.)
func anchor()->void:
	await RenderingServer.frame_post_draw
	previous_tick=Time.get_ticks_usec()
func grab(tag:String,driver_ms:float)->void:
	var t:=Time.get_ticks_usec()
	var row:Array=[tag,t, t-previous_tick,Engine.get_process_frames(),Engine.get_frames_drawn(),xyz(world.cam.global_position),driver_ms,Performance.get_monitor(Performance.TIME_PROCESS)*1000.,Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),places.wanted.size(),places.active.size()]
	previous_tick=t
	if candidate:row.append_array([world.sky.day_lit,world.sky.day_shut,world.sky.day_busy])
	else:row.append_array([-1,-1,false])
	if profile:
		row.append(RenderingServer.viewport_get_measured_render_time_cpu(root.get_viewport_rid()))
		row.append(RenderingServer.viewport_get_measured_render_time_gpu(root.get_viewport_rid()))
	frame_rows.append(row)
func hold(tag:String,seconds:float,frames:int=0)->void:
	var begin:=Time.get_ticks_usec();var i:=0
	while (i<frames if frames>0 else Time.get_ticks_usec()-begin<int(seconds*1e6)):
		var cost:=drive()
		await RenderingServer.frame_post_draw
		grab(tag,cost);i+=1
func gap(p:Vector2,r:Rect2)->float:
	var d:Vector2=(p-r.get_center()).abs()-r.size*.5
	return d.max(Vector2.ZERO).length()+minf(0.,maxf(d.x,d.y))
func wanted_weight(p:Vector2)->float:
	var result:=0.
	for name in REGIONS:result=maxf(result,1.-smoothstep(0.,125.,gap(p,places.regions[name])))
	result*=smoothstep(0.,125.,gap(p,places.regions.leaf))*smoothstep(0.,100.,gap(p,places.regions.wheat))
	return result
func boundary(name:String)->Dictionary:
	var r:Rect2=places.regions[name]
	# Exact atlas rectangles; choose an isolated edge, not an invented road.
	for normal in [Vector2.RIGHT,Vector2.LEFT,Vector2.DOWN,Vector2.UP]:
		for f in [.5,.25,.75]:
			var centre:Vector2=r.get_center()
			var e:Vector2=centre+normal*(r.size.x*.5 if normal.x!=0. else r.size.y*.5)
			e+=Vector2(0.,(f-.5)*r.size.y) if normal.x!=0. else Vector2((f-.5)*r.size.x,0.)
			var inside:Vector2=e-normal*20.
			var outside:Vector2=e+normal*155.
			var short_out:Vector2=e+normal*128.
			if wanted_weight(inside)>.99 and wanted_weight(outside)==0. and wanted_weight(short_out)==0.:
				var good:=true;var last:=0.
				for i in 36:
					var w:=wanted_weight(outside.lerp(inside,float(i)/35.))
					if w+.00001<last:good=false
					last=w
				if good:return {"in":inside,"out":outside,"short_out":short_out,"edge":e,"normal":normal}
	return {}
func flight(p:Vector2,d:Vector2)->void:
	var h:float=world.height_at(p.x,p.y,true)
	var at:=Vector3(p.x,h+4.,p.y)
	view(at,at+Vector3(d.x,0.,d.y),clampf(at.y*.002,.3,40.),72.)
func travel(tag:String,a:Vector2,b:Vector2)->void:
	var start:=Time.get_ticks_usec()
	var direction:Vector2=(b-a).normalized()
	var duration:float=a.distance_to(b)/70.
	while true:
		var t:=minf(1.,float(Time.get_ticks_usec()-start)*.000001/duration)
		flight(a.lerp(b,t),direction)
		var cost:=drive()
		await RenderingServer.frame_post_draw
		grab(tag,cost)
		if t>=1.:break
func transition(name:String)->void:
	var r:=boundary(name)
	if r.is_empty():write({"region":name,"failure":"no unambiguous atlas edge"});bad+=1;return
	flight(r.out,(r.in-r.out).normalized())
	clock_(14.,0.)
	var mount=await settle()
	if not mount.ok or (candidate and world.sky.day_lit!=0):
		write({"region":name,"failure":"outside not settled/off","mount":mount});bad+=1;return
	frame_rows=[];lost_focus=not root.has_focus()
	await anchor()
	await travel("enter",r.out,r.in)
	await hold("inside",2.)
	var entered=sky_state()
	await travel("short_leave",r.in,r.short_out)
	await hold("short_off",0.,6)
	var short_state=sky_state()
	await travel("short_reenter",r.short_out,r.in)
	await hold("inside_again",2.)
	var reentered=sky_state()
	await travel("full_leave",r.in,r.out)
	await hold("full_off",0.,45)
	var left=sky_state()
	await travel("full_reenter",r.out,r.in)
	await hold("full_reentered",2.)
	var returned=sky_state()
	var focus_bad:=lost_focus or not root.has_focus()
	var multi:Array=[];var call_bursts:Array=[]
	var prev:Array=[]
	for row in frame_rows:
		if candidate and not prev.is_empty():
			if absi(int(row[14])-int(prev[14]))>1:multi.append([prev[3],row[3],prev[14],row[14],prev[15],row[15],row[5],row[0]])
			if int(row[15])>int(prev[15])+1:call_bursts.append([prev[3],row[3],prev[15],row[15],row[5],row[0]])
		prev=row
	var okay:bool=not focus_bad and (not candidate or (entered.lit==5 and short_state.lit==5 and short_state.shut<31 and reentered.lit==5 and left.lit==0 and returned.lit==5))
	if not okay or not multi.is_empty():bad+=1
	write({"region":name,"camera_mode":"normal speed freeflight; actual production focus/sky; no collision claim","edge":str(r.edge),"inside":str(r.in),"outside":str(r.out),"mount":mount,"entered":entered,"short_off":short_state,"reentered":reentered,"left":left,"returned":returned,"focus_ok":not focus_bad,"state_ok":okay,"multi_shader_switch_evidence":multi,"multiple_off_calls_lower_bound":call_bursts,"raw":frame_rows})
func steady(case:Dictionary)->void:
	var at:Vector3;var target:Vector3
	if case.has("eye"):
		at=v3(case.eye);target=v3(case.target)
	else:
		at=Vector3(float(case.ground_eye[0]),0.,float(case.ground_eye[1]))
		at.y=world.height_at(at.x,at.z,true)+1.7
		target=Vector3(float(case.ground_next[0]),at.y,float(case.ground_next[1]))
	view(at,target)
	clock_(float(opt("hour","14")),float(opt("rain","0")))
	var mount=await settle()
	if not mount.ok:write({"id":case.id,"failure":"stream not ready","mount":mount});bad+=1;return
	if case.get("station",false) and not petal_ok(mount.petals,2):
		write({"id":case.id,"failure":"station petal census differs from exact author/stock gate","mount":mount});bad+=1;return
	# Keep warm-up and GPU profiling separate from the actual gate trace.
	var wait_start:=Time.get_ticks_usec()
	while Time.get_ticks_usec()-wait_start<30_000_000:
		drive();await RenderingServer.frame_post_draw
	frame_rows=[];lost_focus=not root.has_focus();await anchor()
	var begin=sky_state()
	await hold("steady",float(opt("seconds","30")))
	var ending=sky_state()
	var focus_bad:=lost_focus or not root.has_focus()
	if focus_bad or pending()!=0:bad+=1
	write({"id":case.id,"mount":mount,"begin":begin,"end":ending,"focus_ok":not focus_bad,"pending_end":pending(),"raw":frame_rows})
	if case.get("station",false) and opt("slider","0")=="1":
		for step in 4:
			quality.choose("plants",step,false);await RenderingServer.frame_post_draw
			var census:=petals()
			var okay:=petal_ok(census,step)
			if not okay:bad+=1
			write({"id":case.id,"slider_only":step,"census":census,"ok":okay})
		quality.choose("plants",2,false)
func walk_case(case:Dictionary)->void:
	var at:=v3(case.eye);var target:=v3(case.target)
	view(at,target);clock_(float(opt("hour","14")),float(opt("rain","0")))
	var mount=await settle()
	if not mount.ok or not petal_ok(mount.petals,2):write({"id":case.id,"failure":"walk stream or petal census not ready","mount":mount});bad+=1;return
	world.walk.enter(at)
	for i in 4:await physics_frame
	world.walk.refresh()
	var ray:=PhysicsRayQueryParameters3D.create(Vector3(at.x,float(case.start_floor_y)+.45,at.z),Vector3(at.x,float(case.start_floor_y)-.45,at.z),1)
	ray.hit_back_faces=true
	var hit:Dictionary=world.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty() or not is_instance_valid(stop.group) or not stop.group.is_ancestor_of(hit.collider) or absf(hit.position.y-float(case.start_floor_y))>.025 or hit.normal.y<.72 or world.walk.barrier(hit.position):
		write({"id":case.id,"failure":"no actual clear platform start collider"});bad+=1;world.walk.leave();return
	world.walk.foot=hit.position;world.walk.spawn_origin=hit.position;world.walk.spawn_retry=0.
	world.cam.position=world.walk.foot+Vector3.UP*world.walk.EYE;world.cam.look_at(target)
	var start_foot:Vector3=world.walk.foot
	var start:=Time.get_ticks_usec();var dt:=1./60.;var complete:=false
	frame_rows=[];lost_focus=not root.has_focus();await anchor()
	var length:=0.;var no_move:=0
	while Time.get_ticks_usec()-start<35_000_000:
		var d:Vector3=target-world.walk.foot;d.y=0.
		if d.length()<.35:complete=true;break
		var before:Vector3=world.walk.foot
		var a:=Time.get_ticks_usec()
		world.cam.basis=Basis.looking_at(d.normalized(),Vector3.UP)
		world.walk.move(dt,d.normalized()*1.48)
		world.atmosphere(float(Time.get_ticks_usec()-running_start)*.000001)
		var cost:=float(Time.get_ticks_usec()-a)*.001
		var prev:=previous_tick
		await RenderingServer.frame_post_draw
		grab("actual_capsule_walk",cost)
		dt=clampf(float(previous_tick-prev)*.000001,.001,.08)
		var step:=Vector2(world.walk.foot.x-before.x,world.walk.foot.z-before.z).length()
		length+=step;no_move=no_move+1 if step<.001 else 0
		if no_move>90:break
	var focus_ok:bool=not lost_focus and root.has_focus()
	if not complete or not focus_ok:bad+=1
	write({"id":case.id,"mount":mount,"start_foot":xyz(start_foot),"end_foot":xyz(world.walk.foot),"walk_m":length,"completed":complete,"eye_offset":world.walk.EYE,"focus_ok":focus_ok,"raw":frame_rows})
	world.walk.leave()
func run()->void:
	var phase:=opt("phase","steady")
	var c:=opt("condition","")
	var outfile:=opt("out","")
	candidate=c in ["v3","petals-hidden"];diagnostic=c=="petals-hidden";profile=opt("profile","wall")=="gpu"
	if not c in ["stock","v3","petals-hidden"] or not phase in ["steady","transitions"] or outfile.is_empty() or FileAccess.file_exists(outfile) or DisplayServer.get_name()=="headless":
		push_error("Native display+new external output+condition+phase required");quit(2);return
	if diagnostic and phase!="steady":push_error("Petals-hidden is fixed-view diagnostic only");quit(2);return
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var dims:=Vector2i(int(opt("width","1920")),int(opt("height","1080")))
	var expect:=opt("gpu","UHD Graphics 770").to_lower()
	if root.size!=dims or not RenderingServer.get_video_adapter_name().to_lower().contains(expect) or ProjectSettings.has_setting("shader_globals/dd_look")!=candidate:
		push_error("Wrong native size/device or wrong stock/candidate project: "+str(root.size)+" "+RenderingServer.get_video_adapter_name());quit(2);return
	boot_start=Time.get_ticks_usec()
	var scene:PackedScene=load("res://terrain/world.tscn")
	world=scene.instantiate();root.add_child(world)
	world.set_process(false);world.manual=true
	if world.walk.enabled:world.walk.leave()
	places=world.get_node("places");stop=world.get_node("SakuraStop");quality=root.get_node("Quality")
	quality.use_preset("high",false)
	if not world.connected or places.regions.size()!=57 or absf(root.scaling_3d_scale-1.)>.0001 or quality.preset()!="high":
		push_error("Incomplete world or wrong quality/native scale");quit(2);return
	root.focus_exited.connect(func():lost_focus=true)
	for k in REGIONS+["leaf","wheat"]:
		if not places.regions.has(k):push_error("Missing exact region "+k);quit(2);return
	running_start=Time.get_ticks_usec()
	out=FileAccess.open(outfile,FileAccess.WRITE)
	if not out:push_error("Cannot open output");quit(2);return
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),profile)
	write({"meta":{"condition":c,"phase":phase,"profile":opt("profile","wall"),"engine":Engine.get_version_info().string,"gpu":RenderingServer.get_video_adapter_name(),"vendor":RenderingServer.get_video_adapter_vendor(),"renderer":RenderingServer.get_current_rendering_method(),"cpu":OS.get_processor_name(),"viewport":str(root.size),"scale":root.scaling_3d_scale,"taa":root.use_taa,"msaa":root.msaa_3d,"quality":quality.preset(),"vsync":DisplayServer.window_get_vsync_mode(),"cap":Engine.max_fps,"boot_ms":float(running_start-boot_start)*.001,"regions":places.regions.size(),"cells":places.cells.size(),"columns":["phase","monotonic_us","wall_delta_us","process_frame","drawn_frame","camera","qa_driver_ms","engine_process_ms","physics_ms","draw_calls","primitives","objects","wanted","active","day_lit","day_shut","day_busy"]+(["render_cpu_ms","render_gpu_ms"] if profile else [])}})
	if phase=="transitions":
		for name in REGIONS:await transition(name)
	else:
		var names:=opt("cases-only","platform-along,platform-across,platform-centre").split(",",false)
		var cases=JSON.parse_string(FileAccess.get_file_as_string(opt("cases","")))
		var done:=0
		if not cases is Array:push_error("Missing cases");quit(2);return
		for case in cases:
			if names.has(case.id):
				if case.get("walk",false):await walk_case(case)
				else:await steady(case)
				done+=1
		if done!=names.size():bad+=1
	# Actual exit clears shader prefixes, not an in-window GPU readback.
	world.queue_free()
	for i in 5:await process_frame
	var after:Array=[]
	if candidate:
		for s in SW:after.append(load("res://"+s+".gdshader").code.begins_with("#define DD_LIT\n"))
		if after.has(true):bad+=1
	write({"exit_marks":after,"failures":bad})
	out.close()
	quit(0 if bad==0 else 1)
