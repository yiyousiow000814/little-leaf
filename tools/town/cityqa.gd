extends SceneTree

# Run with --path game --script ../tools/town/cityqa.gd -- <district> <stage>
func _initialize():
	call_deferred("survey")

func survey():
	var args = OS.get_cmdline_user_args()
	var zone = args[0]
	var folder = OS.get_environment("CAFE_OUT").path_join(zone)
	var target = folder.path_join(args[1])
	DirAccess.make_dir_recursive_absolute(target)
	var shots = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("final.json" if args[1] == "final" else "shots.json")))
	var town = load("res://town/"+zone+".tscn").instantiate()
	root.add_child(town)
	town.preview = true
	for i in 10:
		await RenderingServer.frame_post_draw
	for key in shots:
		if args[1] == "before" and key.contains("Inside"): continue
		var row = shots[key]
		town.info.shots[key] = row
		town.frame(key)
		town.cam.fov = row[2]
		for i in 15:
			await RenderingServer.frame_post_draw
		var shot = root.get_texture().get_image()
		var err = shot.save_jpg(target.path_join(key+".jpg"), .96)
		print(zone, " ", key, " ", err)
	quit()
