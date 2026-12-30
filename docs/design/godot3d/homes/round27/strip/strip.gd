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
	for hour in [14.]:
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
	await photograph(10346,Vector3(8979.1,64.1,7093.18),Vector3(8982.01,62.62,7091.79))
	await photograph(984,Vector3(8891.3,61.53,7119.44),Vector3(8889.,59.99,7120.2))
	await photograph(982,Vector3(8841.24,61.07,7126.34),Vector3(8839.1,59.55,7128.41))
	await photograph(10350,Vector3(8906.27,61.85,7102.54),Vector3(8908.7,60.4,7100.22))
	await photograph(10370,Vector3(8470.8,62.03,7090.64),Vector3(8473.62,60.54,7088.11))
	world.queue_free()
	for i in 4:await process_frame
	quit()
