extends SceneTree
var world
var cam
var time=0.
var folder=OS.get_environment("CAFE_OUT")
func _initialize():call_deferred("run")

func step():
	time+=1./60.
	world.update_lod()
	world.atmosphere(time)
	await RenderingServer.frame_post_draw

func run():
	var routes=JSON.parse_string(FileAccess.get_file_as_string(folder+"/routes.json"))
	root.size=Vector2i(1920,1080)
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	cam=world.cam
	cam.fov=60.
	cam.near=.05
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var places=world.get_node("places")
	var logbook={}
	for key in routes:
		var r=routes[key]
		var origin=Vector3(r[0],world.height_at(r[0],r[1],true)+r[2],r[1])
		var tilt=deg_to_rad(-22. if r[2]>4 else -4.)
		var dir=Vector3(-sin(r[3]),0.,-cos(r[3]))
		cam.position=origin
		cam.rotation=Vector3(tilt,r[3]+.18,0.)
		world.walk.foot=cam.position-Vector3.UP*1.7
		var then=Time.get_ticks_usec()
		world.update_lod(true)
		var ready=false
		var pre=[]
		for j in 1800:
			await step()
			var now=Time.get_ticks_usec()
			pre.append((now-then)*.001)
			then=now
			if j>=29 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():
				ready=true
				break
		var frames=[]
		var counts=[]
		var n=int(r[4])
		for j in n:
			cam.position=origin+dir*(j*1.48/60.)
			cam.rotation=Vector3(tilt,r[3]+.18*cos(PI*j/n),0.)
			await step()
			var now=Time.get_ticks_usec()
			frames.append((now-then)*.001)
			then=now
			if j%12==0:
				counts.append([Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
		logbook[key]=[ready,pre,frames,counts,places.active.size(),places.wanted.size(),root.has_focus(),origin.y]
		print("READ ",key," ",ready," ",pre.size()," ",snappedf(1000.*n/frames.reduce(func(a,b):return a+b),.1)," ",frames.max()," ",counts[0]," ",root.size," ",root.scaling_3d_scale," ",root.msaa_3d," ",root.use_taa)
		var f=FileAccess.open(folder+"/frames.json",FileAccess.WRITE)
		f.store_string(JSON.stringify(logbook))
		f.close()
	world.queue_free()
	for i in 5:await process_frame
	quit()
