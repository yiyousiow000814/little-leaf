extends SceneTree
func _initialize():
	for key in ["pave","path","dress","stone","glow"]:
		var mesh:Mesh=load("res://terrain/power/dam/models/"+key+".res")
		var file:=FileAccess.open(OS.get_cmdline_user_args()[0].path_join(key+".raw"),FileAccess.WRITE)
		file.store_buffer(mesh.get_faces().to_byte_array())
		file.close()
	quit()
