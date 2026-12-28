extends RefCounted
## Legacy village/leaf/oasis crops end up to one 6 m survey cell short.
## Extend the two incomplete borders with matching edge samples, visual only.

static func attach(scene, mat: Material):
	var w := int(scene.info.size[0])
	var h := int(scene.info.size[1])
	var x := int(scene.info.origin[0])
	var y := int(scene.info.origin[1])
	for strip in [Rect2i(w, 0, 6, h), Rect2i(0, h, w + 6, 6)]:
		var points := PackedVector3Array()
		var normals := PackedVector3Array()
		var indices := PackedInt32Array()
		var stride: int = strip.size.x + 1
		for j in range(strip.position.y, strip.end.y + 1):
			for i in range(strip.position.x, strip.end.x + 1):
				var a := points.size()
				var ix := mini(i, w)
				var iy := mini(j, h)
				var pos: int = iy * (w + 1) + ix
				var ys: PackedFloat32Array = scene.height_samples
				points.append(Vector3(x + i, ys[pos], y + j))
				var dx: float = ys[pos - mini(ix, 1)] - ys[pos + mini(w - ix, 1)]
				var dy: float = ys[pos - mini(iy, 1) * (w + 1)] - ys[pos + mini(h - iy, 1) * (w + 1)]
				normals.append(Vector3(dx, 2., dy).normalized())
				if i < strip.end.x and j < strip.end.y:
					indices.append_array([a,a+1,a+stride,a+stride,a+1,a+stride+1])
		var data := []
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX] = points
		data[Mesh.ARRAY_NORMAL] = normals
		data[Mesh.ARRAY_INDEX] = indices
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
		var node := MeshInstance3D.new()
		node.mesh = mesh
		node.material_override = mat
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		scene.add_child(node)
