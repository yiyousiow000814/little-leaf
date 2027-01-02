extends RefCounted
## Streaming tiles normally have a 17 m skirt at each 96 m edge. It must
## stop above the vault wherever two 1 m terrain patches meet over a bore.
var patches := {}
var meshes := {}

func _init():
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/seams.json")):
		var p := Vector2i(int(row[0]),int(row[1]))
		for dx in [0,-1]:
			for dy in [0,-1]:
				var origin := Vector2i(3,3)+(p+Vector2i(dx-3,dy-3))/96*96
				if not patches.has(origin):patches[origin]={}
				patches[origin][p-origin]=true

func mesh(origin:Vector2i, base:ArrayMesh) -> ArrayMesh:
	if not patches.has(origin):return null
	if not meshes.has(origin):
		var data := base.surface_get_arrays(0)
		var v:PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		for i in range(97*97,v.size()):
			if patches[origin].has(Vector2i(roundi(v[i].x),roundi(v[i].z))):
				v[i].y=-.28
		data[Mesh.ARRAY_VERTEX]=v
		var copy := ArrayMesh.new()
		copy.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		meshes[origin]=copy
	return meshes[origin]
