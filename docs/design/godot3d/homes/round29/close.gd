extends SceneTree

var world
var flurry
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
	for hour in [14.,18.,22.,22.01,22.02]:
		flurry.visible=hour>22.015
		world.sky.target_rain=1. if hour>22. and not flurry.visible else 0.
		world.sky.rain=world.sky.target_rain
		world.sky.hour=hour
		for i in 18:
			world.atmosphere(5.+i/60.)
			await RenderingServer.frame_post_draw
		if root.get_texture().get_image().save_jpg(output+"/"+str(id)+"-"+str(roundi(hour*100))+".jpg",.97)!=OK:
			push_error("Cannot save image")

func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	flurry=load(OS.get_environment("FLURRY")).new()
	world.add_child(flurry)
	flurry.setup(world.cam)
	world.cam.near=.047
	world.cam.fov=61.
	world.sky.rate=0.
	await photograph(10350,Vector3(8905.7,61.86,7106.42),Vector3(8908.7,63.04,7100.3))
	await photograph(10362,Vector3(8642.05,59.28,7118.7),Vector3(8645.31,60.4,7113.385))
	await photograph(10347,Vector3(8965.72,63.42,7096.3),Vector3(8965.5,66.8,7093.6))
	await photograph(10370,Vector3(8470.,62.05,7084.8),Vector3(8472.943,62.44,7088.768))
	await photograph(1,Vector3(25013.5,13.53,10577.65),Vector3(25016.8,14.13,10582.7))
	world.queue_free()
	for i in 4:await process_frame
	quit()
