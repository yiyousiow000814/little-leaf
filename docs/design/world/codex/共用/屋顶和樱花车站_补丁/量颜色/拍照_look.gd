extends SceneTree
## Eye-height stills of the connected world, nothing replaced.
## godot --path game --script ../tools/country/street_look.gd -- views.json outdir
## With "serve" as third argument it stays open, takes <outdir>/ask.json again and again,
## and reads the shaders named in <outdir>/shaders.txt anew before each round.
## views: [[name,[x,above ground,z],[x,above ground,z],hour,fov], ...]  A sixth value: y is world height, not above ground.
## Seventh and eighth: sun azimuth and height in degrees (the design picture's own sun).
var world
var first:=true

func _initialize():
	run.call_deferred()

func ready_at(at:Transform3D)->bool:
	world.cam.transform=at
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 1500:
		var t:=[Time.get_ticks_usec()]
		world.atmosphere(4.);t.append(Time.get_ticks_usec())
		world.update_lod();t.append(Time.get_ticks_usec())
		await process_frame
		t.append(Time.get_ticks_usec())
		if i%10==3:print("cost ",i," ",(t[1]-t[0])/1000," ",(t[2]-t[1])/1000," ",(t[3]-t[2])/1000)
		if i%15==14:places.focus(at.origin)
		if i%100==0:print("settle ",i," ",places.active.size(),"/",places.wanted.size()," ",world.cover.tufts.settled()," ",Time.get_ticks_msec())
		if i>=(120 if first else 45) and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():return true
	return false

func run():
	var a:=OS.get_cmdline_user_args()
	RenderingServer.render_loop_enabled=false
	root.disable_3d=true
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	if OS.get_environment("TEA")=="import":tea()
	world.sky.rate=0.;print("REGIONS ",world.get_node("places").regions)
	DirAccess.make_dir_recursive_absolute(a[1])
	if a.size()<3 or a[2]!="serve":
		await shoot(a[0],a[1])
		await checks(a[1])
		quit()
		return
	await shoot(a[0],a[1])
	var ask:=a[1].path_join("ask.json")
	while true:
		await create_timer(1.).timeout
		if FileAccess.file_exists(a[1].path_join("stop")):break
		if not FileAccess.file_exists(ask):continue
		reread(a[1].path_join("shaders.txt"))
		# <outdir>/go.gd with func go(world): runs once before the round, to print or to change things without a restart.
		if FileAccess.file_exists(a[1].path_join("go.gd")):
			var gd:=GDScript.new();gd.source_code=FileAccess.get_file_as_string(a[1].path_join("go.gd"));gd.reload()
			gd.new().go(world)
			DirAccess.rename_absolute(a[1].path_join("go.gd"),a[1].path_join("go.done"))
		DirAccess.rename_absolute(ask,ask+".done")
		await shoot(ask+".done",a[1])
		print("round done")
	quit()

func reread(list:String):
	if not FileAccess.file_exists(list):return
	for path in FileAccess.get_file_as_string(list).split("\n",false):
		if path.ends_with("inc"):
			var inc=load(path);inc.code=FileAccess.get_file_as_string(path)
		else:
			var sh=load(path);sh.code="";sh.code=FileAccess.get_file_as_string(path)

func shoot(views:String,out:String):
	for v in JSON.parse_string(FileAccess.get_file_as_string(views)):
		var eye:=Vector3(v[1][0],0,v[1][2]);var to:=Vector3(v[2][0],0,v[2][2])
		if v.size()>5:
			eye.y=v[1][1];to.y=v[2][1]
		else:
			eye.y=world.height_at(eye.x,eye.z,true)+v[1][1];to.y=world.height_at(to.x,to.z,true)+v[2][1]
		world.sky.hour=v[3];world.cam.fov=v[4]
		var ok:bool=await ready_at(Transform3D(Basis.IDENTITY,eye).looking_at(to,Vector3.UP))
		if v.size()>7:
			var az:=deg_to_rad(v[6]);var ray:=Vector3(sin(az),tan(deg_to_rad(v[7])),-cos(az))
			world.sky.sun.look_at(world.sky.sun.global_position-ray,Vector3.UP)
		root.disable_3d=false
		RenderingServer.render_loop_enabled=true
		for j in 4:
			await RenderingServer.frame_post_draw
			print("drawn ",j," ",Time.get_ticks_msec())
		RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
		var t0:=Time.get_ticks_msec()
		for j in 3:await RenderingServer.frame_post_draw
		print("FRAME ",v[0]," ms ",(Time.get_ticks_msec()-t0)/3.," tris ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)," calls ",RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		root.get_texture().get_image().save_jpg(out.path_join(v[0]+".jpg"),.95)
		first=false
		RenderingServer.render_loop_enabled=false
		root.disable_3d=true
		print("开关 ",v[0]," 换了 ",world.sky.day_lit," 个着色器")
		print("saved ",v[0]," ",ok," ",Time.get_ticks_msec())


func tea():
	var d:=GLTFDocument.new();var st:=GLTFState.new()
	print("glb ",d.append_from_file("/tmp/w/tm/tea2012.glb",st))
	var n:=d.generate_scene(st);world.add_child(n)
	n.global_transform=Transform3D(Basis(Vector3(-.8130,0,-.5823),Vector3.UP,Vector3(.5823,0,-.8130)).orthonormalized(),Vector3(7762.,78.72,5035.30))
	for m in n.find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var nm:String=m.mesh.surface_get_material(i).resource_name
			var q:=ShaderMaterial.new()
			if nm=="glass":q.shader=load("res://maiqiu_houses/materials/glass.gdshader")
			else:
				q.shader=load("res://maiqiu_houses/materials/surface.gdshader")
				if nm!="body":
					q.shader=q.shader.duplicate();q.shader.code=q.shader.code.replace("render_mode ","render_mode cull_disabled,")
				q.set_shader_parameter("detail_on",0.);q.set_shader_parameter("ground",78.6)
				if nm in ["room","bulb"]:q.set_shader_parameter("sun_on",0.)
			m.set_surface_override_material(i,q)


func picture(shader_code:String)->Color:
	var v:=SubViewport.new();v.size=Vector2i(8,8);v.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(v)
	var r:=ColorRect.new();r.size=Vector2(8,8);var m:=ShaderMaterial.new();m.shader=Shader.new();m.shader.code=shader_code;r.material=m;v.add_child(r)
	RenderingServer.render_loop_enabled=true
	for j in 4:await RenderingServer.frame_post_draw
	var c:=v.get_texture().get_image().get_pixel(4,4);v.queue_free();return c
const READ:="shader_type canvas_item;global uniform vec4 dd_look;global uniform vec3 dd_grass;global uniform float dd_night;void fragment(){COLOR=vec4(dd_look.x,dd_grass.x-1.,dd_night,1.);}"

func checks(out:String):
	var q=root.get_node("Quality")
	var station=null
	for n in world.find_children("*","MultiMeshInstance3D",true,false):
		if n.multimesh and n.multimesh.mesh and n.multimesh.mesh.get_surface_count()>0:
			var m=n.multimesh.mesh.surface_get_material(0)
			if m is ShaderMaterial and m.shader and m.shader.resource_path.ends_with("petals.gdshader"):
				if station==null:station=[]
				station.append(n)
	print("花瓣分成 ",station.size() if station else 0," 格")
	var i:=0
	for step in ["low","medium","high","best"]:
		q.choose("plants",i,false);i+=1
		var ends:={};var fade:={}
		for n in station:
			var e:float=n.visibility_range_end;ends[e]=ends.get(e,0)+1;fade[e]=snappedf(n.multimesh.mesh.surface_get_material(0).get_shader_parameter("reach"),.01)
		print("画质 ",step," 整格关掉(米)和格数 ",ends,"，花瓣缩到没有(米) ",fade)
		var v=["花瓣_"+step,[21432,48.1,13110.3],[21446,46.4,13107.],15,50,1,205,36]
		var f:=FileAccess.open(out.path_join("one.json"),FileAccess.WRITE);f.store_string(JSON.stringify([v]));f.close()
		await shoot(out.path_join("one.json"),out)
	print("白天在车站：开关 ",await picture(READ)," 换了 ",world.sky.day_lit)
	var sh:Shader=load("res://town/shell.gdshader")
	var t:=Time.get_ticks_usec();sh.code=sh.code.trim_prefix("#define DD_LIT\n");var u:=Time.get_ticks_usec();sh.code="#define DD_LIT\n"+sh.code
	print("换一个着色器 ",(u-t)/1000.," 毫秒（处理器，没有显卡）")
	world.queue_free()
	for j in 3:await process_frame
	print("离开以后：dd_look dd_grass-1 dd_night = ",await picture(READ),"，还开着的着色器 ",["town/shell","terrain/places/street_stone","terrain/places/distant","terrain/hand/lime","terrain/hand/snowgate"].filter(func(p):return load("res://"+p+".gdshader").code.begins_with("#define DD_LIT")).size())
