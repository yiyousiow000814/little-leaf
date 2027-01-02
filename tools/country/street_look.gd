extends SceneTree
## Eye-height stills of the connected world, nothing replaced.
## godot --path game --script ../tools/country/street_look.gd -- views.json outdir
## With "serve" as third argument it stays open, takes <outdir>/ask.json again and again,
## and reads the shaders named in <outdir>/shaders.txt anew before each round.
## views: [[name,[x,above ground,z],[x,above ground,z],hour,fov], ...]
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
		if i>=(120 if first else 20) and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():return true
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
	world.sky.rate=0.
	DirAccess.make_dir_recursive_absolute(a[1])
	if a.size()<3 or a[2]!="serve":
		await shoot(a[0],a[1])
		quit()
		return
	await shoot(a[0],a[1])
	var ask:=a[1].path_join("ask.json")
	while true:
		await create_timer(1.).timeout
		if FileAccess.file_exists(a[1].path_join("stop")):break
		if not FileAccess.file_exists(ask):continue
		reread(a[1].path_join("shaders.txt"))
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
		eye.y=world.height_at(eye.x,eye.z)+v[1][1];to.y=world.height_at(to.x,to.z)+v[2][1]
		world.sky.hour=v[3];world.cam.fov=v[4]
		var ok:bool=await ready_at(Transform3D(Basis.IDENTITY,eye).looking_at(to,Vector3.UP))
		root.disable_3d=false
		RenderingServer.render_loop_enabled=true
		for j in 4:
			await RenderingServer.frame_post_draw
			print("drawn ",j," ",Time.get_ticks_msec())
		root.get_texture().get_image().save_jpg(out.path_join(v[0]+".jpg"),.95)
		first=false
		RenderingServer.render_loop_enabled=false
		root.disable_3d=true
		print("saved ",v[0]," ",ok," ",Time.get_ticks_msec())
