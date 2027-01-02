extends SceneTree
const Gates=preload("res://terrain/elder/leaf_gates.gd")
func _initialize():call_deferred("run")
func run():
	var world=load('res://terrain/world.tscn').instantiate()
	root.add_child(world)
	current_scene=world
	world.set_process(false)
	var worldrows=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/leaf_gates.json"))
	for i in [0,41]:
		var base=Gates.pose(worldrows[i])
		var camera=world.cam
		camera.fov=68.
		camera.near=.07
		camera.look_at_from_position(base*Vector3(.1,1.51,-3.25),base*Vector3(0.,1.52,0.))
		world.atmosphere(0.)
		world.update_lod(true)
		for f in 65:await RenderingServer.frame_post_draw
		for z in [-3.25,-.8,0.,1.6]:
			camera.look_at_from_position(base*Vector3(.1,1.51,z),base*Vector3(0.,1.52,5.))
			for f in 15:await RenderingServer.frame_post_draw
			var name_key=("%d-%.2f.jpg"%[i+1,z])
			root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT").path_join(name_key),.96)
			print("saved ",name_key)
	world.queue_free()
	for f in 4:await process_frame
	quit()
