extends SceneTree
# Input rows: label, camera and target, in world metres.
func _initialize():
	run.call_deferred()

func vec(arr):
	return Vector3(arr[0],arr[1],arr[2])

func run():
	var args=OS.get_cmdline_user_args()
	var source=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var out=args[1]
	DirAccess.make_dir_recursive_absolute(out)
	var stage=load("res://terrain/world.tscn").instantiate()
	root.add_child(stage)
	stage.set_process(false)
	var cam=stage.cam
	cam.fov=69
	cam.near=.09
	cam.far=13000
	var district=stage.get_node("places")
	for i in range(int(args[2]) if args.size()>2 else 0,mini(source.size(),int(args[3])) if args.size()>3 else source.size()):
		var row=source[i]
		cam.look_at_from_position(vec(row[1]),vec(row[2]))
		stage.update_lod(true)
		stage.atmosphere(16.)
		for frame in 160:
			await process_frame
			district.lock.lock()
			var ok=district.work.is_empty() and district.busy==-2147483648 and district.results.is_empty()
			district.lock.unlock()
			if ok and frame>=6 and district.uploading.is_empty():break
		await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image()
		assert(img.save_jpg(out+"/%03d.jpg"%i,.935)==OK)
		print(i," ",row[0])
	stage.queue_free()
	await process_frame
	await process_frame
	quit()
