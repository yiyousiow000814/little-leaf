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
	for hour in [16.,19.]:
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
	await photograph(13694,Vector3(5310.3,80.55,9163.56),Vector3(5312.36,77.,9160.79))
	await photograph(13933,Vector3(14184.52,95.,7046.32),Vector3(14186.52,91.32,7043.32))
	await photograph(12641,Vector3(6766.,9.,15252.),Vector3(6768.49,3.79,15249.79))
	await photograph(12662,Vector3(6473.,13.,14513.),Vector3(6476.,8.13,14511.23))
	await photograph(12680,Vector3(7443.,16.,15287.),Vector3(7444.93,11.17,15284.15))
	await photograph(2403,Vector3(14204.,444.,3587.),Vector3(14206.9,442.6,3584.7))
	world.queue_free()
	for i in 4:await process_frame
	quit()
