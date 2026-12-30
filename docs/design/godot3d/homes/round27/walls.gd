extends SceneTree

var world
var output:=OS.get_environment("CAFE_OUT")

func _initialize():
	call_deferred("run")

func photograph(id:int,eye:Vector3,target:Vector3):
	world.sky.hour=14.
	world.cam.transform=Transform3D(Basis.IDENTITY,eye).looking_at(target,Vector3.UP)
	world.update_lod(true)
	var places=world.get_node("places")
	var ready:=false
	for j in 900:
		world.atmosphere(4.)
		world.update_lod()
		await process_frame
		if j%15==14:
			places.focus(eye)
			if j>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():
				ready=true
				break
	print("site ",id," settled ",ready," camera ",eye)
	for hour in [14.,18.8,22.]:
		world.sky.hour=hour
		for i in 12:await RenderingServer.frame_post_draw
		if root.get_texture().get_image().save_jpg(output+"/"+str(id)+"-"+str(int(hour*100))+".jpg",.97)!=OK:
			push_error("Cannot save image")

func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=61.
	world.sky.rate=0.
	await photograph(1695,Vector3(24300.25,33.03,6407.47),Vector3(24297.51,34.41,6404.1))
	await photograph(1697,Vector3(24182.94,35.78,6964.5),Vector3(24184.75,36.83,6968.21))
	await photograph(1108,Vector3(6075.1,6.45,11067.8),Vector3(6079.9,6.2,11073.1))
	world.queue_free()
	for i in 4:await process_frame
	quit()
