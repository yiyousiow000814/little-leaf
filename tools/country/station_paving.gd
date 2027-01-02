extends SceneTree
## Extract only the grout profiles of both sections of the #740 street resources.
func _initialize():
	var folder := OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(folder)
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for p in data["人行道"]:
		var key: String = "joint_" + p["名"]
		var mesh := load("res://town/station/meshes/" + key + ".res") as Mesh
		var out := FileAccess.open(folder.path_join(key + ".dat"),FileAccess.WRITE)
		out.store_buffer(mesh.get_faces().to_byte_array())
		out.close()
	quit()
