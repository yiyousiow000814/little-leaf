extends RefCounted
## Install both artist-authored ribbons atomically before the first cook.
## The original artist still owns the steam clock, tint, pot and lid, placement
## and painter order. A missing bundle leaves its lazy builder untouched.

static func install(furniture, enabled: bool, path: String, digest: String) -> bool:
	if not enabled or not furniture._stove_steam_meshes.is_empty():
		return false
	if not path.begins_with("res://") or digest.length() != 64 or FileAccess.get_sha256(path) != digest:
		return false
	var file := FileAccess.open(path, FileAccess.READ)
	if not file:
		return false
	var ribbons = file.get_var(false)
	if not ribbons is Array or ribbons.size() != furniture.STEAM_PATHS.size():
		return false
	var meshes: Array[ArrayMesh] = []
	for index in ribbons.size():
		var arrays = ribbons[index]
		if not arrays is Array or arrays.size() != Mesh.ARRAY_MAX:
			return false
		var vertices = arrays[Mesh.ARRAY_VERTEX]
		var colors = arrays[Mesh.ARRAY_COLOR]
		var triangles = arrays[Mesh.ARRAY_INDEX]
		if not vertices is PackedVector2Array or not colors is PackedColorArray or not triangles is PackedInt32Array:
			return false
		var steps: int = (furniture.STEAM_PATHS[index].size() - 1) * 4
		if vertices.size() != (steps + 1) * 5 or colors.size() != vertices.size() or triangles.size() != steps * 24:
			return false
		for point in vertices:
			if not point.is_finite():
				return false
		for id in triangles:
			if id < 0 or id >= vertices.size():
				return false
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(
			Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES
		)
		if mesh.get_surface_count() != 1:
			return false
		meshes.append(mesh)
	furniture._stove_steam_meshes = meshes
	return true
