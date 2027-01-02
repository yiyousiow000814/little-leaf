extends SceneTree
# Two uninterrupted 18 m approaches, then a stationary lighting check.
var world
var output=OS.get_environment("CAFE_OUT")
var failures:=0
var flurry
var climate:=""
var full:bool
func _initialize():call_deferred("run")

func pose(x:float,z:float):
	var feet:float=world.height_at(x,z)
	var p=Vector3(x,feet+1.67,z)
	world.cam.transform=Transform3D(Basis.IDENTITY,p).looking_at(p+(Vector3(15.,1.,-5.) if x<10000. else Vector3(15.,1.,1.2)),Vector3.UP)

func record(k:String,x:float,z:float):
	world.sky.hour=22.
	world.sky.target_rain=1. if climate=="rain" else 0.
	world.sky.rain=world.sky.target_rain
	if flurry:flurry.visible=climate=="snow"
	if climate:k+="-"+climate
	pose(x,z)
	world.update_lod(true)
	var places=world.get_node("places")
	var ok=false
	for j in 900:
		world.atmosphere(4.)
		world.update_lod()
		await process_frame
		if j%15==14:
			places.focus(world.cam.position)
			if j>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():
				ok=true
				break
	if not ok:failures+=1
	var path=[]
	for i in 241:
		pose(x+18.*i/240.,z)
		path.append(world.cam.transform)
	world.cam.transform=path[0]
	for i in 25:await RenderingServer.frame_post_draw
	var rows=[]
	var start=Time.get_ticks_usec()
	var last=start
	var worst=0
	for i in path.size():
		world.cam.transform=path[i]
		world.atmosphere(5.+i/60.)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var now=Time.get_ticks_usec()
		var visible=0
		var spots=0
		if full:
			var lamp=world.sky.world_lamps
			for light in lamp.pool:
				if light.visible and light.light_energy>.001:visible+=1
			spots=lamp.visible_ground
			if visible>lamp.budget:failures+=1
		rows.append([i,now-last,visible,spots,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),int(DisplayServer.window_is_focused()),path[i].origin.x,path[i].origin.y,path[i].origin.z])
		worst=maxi(worst,now-last)
		last=now
	print(k," settled ",ok," fps ",241000000./(last-start)," max_ms ",worst*.001," eye ",world.cam.position)
	var f=FileAccess.open(output+"/"+k+".csv",FileAccess.WRITE)
	f.store_line("frame,us,lights,spots,draws,primitives,focus,x,y,z")
	for row in rows:f.store_csv_line(PackedStringArray(row.map(func(v):return str(v))))
	f.close()
	for hour in ([22.] if climate else [22.,18.8,14.]):
		world.sky.hour=hour
		for i in 9:await RenderingServer.frame_post_draw
		if full:
			var active=0
			for light in world.sky.world_lamps.pool:
				if light.visible and light.light_energy>.001:active+=1
			print(k," ",hour," on ",active," ground ",world.sky.world_lamps.visible_ground)
			if (hour==14.)!=(active==0):failures+=1
		if root.get_texture().get_image().save_jpg(output+"/"+k+"-"+str(int(hour*100))+".jpg",.96)!=OK:failures+=1

func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	world.sky.rate=0.
	full=world.sky.get("world_lamps")!=null
	print("LIGHT_TEST ",full," ",RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale," ",root.get_node("Quality").preset())
	if OS.get_environment("FLURRY"):
		flurry=load(OS.get_environment("FLURRY")).new()
		world.add_child(flurry)
		flurry.setup(world.cam)
	for weather in (["rain","snow"] if flurry else [""]):
		climate=weather
		await record("leaf",8884.,7107.)
		await record("star",25006.,10580.)
	world.queue_free()
	for i in 4:await process_frame
	print("FAILURES ",failures)
	quit(1 if failures else 0)
