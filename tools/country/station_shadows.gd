extends SceneTree
## Push toward a shop over the first directional cascade. Keep the door plane
## parallel to the sensor so consecutive samples can be compared in metres.
const POSES="res://../docs/design/godot3d/homes/station12/poses.json"
var destination=OS.get_environment("CAFE_OUT")

func _initialize():call_deferred("run")

func run():
	if destination.is_empty() or DirAccess.make_dir_recursive_absolute(destination)!=OK:
		push_error("Set CAFE_OUT to a writable capture directory.")
		quit(1)
		return
	var poses=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path(POSES)))
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var camera:Camera3D=world.cam
	camera.near=.047
	camera.fov=72.
	world.sky.hour=14.
	var sun:DirectionalLight3D=world.sky.sun
	print("Sun: ",sun.directional_shadow_mode," blend ",sun.directional_shadow_blend_splits," reach ",sun.directional_shadow_max_distance," split ",sun.directional_shadow_split_1)
	for key in ["17655","17452","17652","17449"]:
		var a:Array=poses[key]
		var door:=Vector3(a[3],a[4],a[5])
		var into:=(door-Vector3(a[0],a[4],a[2])).normalized()
		for i in 55:
			var distance:=10.-i*.06
			var at:=door-into*distance
			camera.look_at_from_position(at,at+into)
			world.update_lod(i==0)
			if i==0:
				for j in 180:
					world.atmosphere(2.)
					world.update_lod()
					await process_frame
			world.atmosphere(2.+i/30.)
			await RenderingServer.frame_post_draw
			var image=root.get_texture().get_image()
			if image.save_png(destination.path_join("%s-%02d.png"%[key,i]))!=OK:
				push_error("Failed to save shop %s frame %d"%[key,i])
				world.free()
				quit(1)
				return
		print("Captured ",key)
	world.free()
	quit()
