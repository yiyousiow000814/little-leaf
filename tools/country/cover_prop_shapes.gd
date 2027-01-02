extends SceneTree
## Export the exact three streamed bush variants used by crossings.model().
func _initialize():
	var dst = OS.get_cmdline_user_args()[0]
	for key in ["bush", "bush_1", "bush_2"]:
		var bush = preload("res://terrain/cover/shrub.gd").new()
		var mesh = bush.build(key, StandardMaterial3D.new())
		var out = FileAccess.open(dst.path_join(key + ".bin"), FileAccess.WRITE)
		var vertices: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		out.store_buffer(vertices.to_byte_array())
		out.close()
	quit()
