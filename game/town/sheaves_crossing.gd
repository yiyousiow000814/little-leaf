extends RefCounted
## Share only the five Sheaves junction blocks with the continuous world.
## The island's own trains, road materials, shadows and collision stay local.
var map: Dictionary
var junctions: FileAccess

func _init():
	map = JSON.parse_string(FileAccess.get_file_as_string("res://town/sheaves/crossing56.json"))
	junctions = FileAccess.open("res://terrain/places/junctions.bin", FileAccess.READ)

func apply(district: Node3D, samples: PackedByteArray):
	for idx in map.soil:
		samples.encode_float(int(idx) * 4, map.soil[idx])
	var controls = load("res://terrain/crossings/main.gd").new()
	controls.name = "BayCrossing"
	district.add_child(controls)
	var pose: Array = map.pose
	var marker := MeshInstance3D.new()
	marker.mesh = controls.model("cross_56")
	marker.transform = Transform3D(Basis(Vector3.UP, -pose[3]).scaled(Vector3.ONE * pose[4]),
			Vector3(pose[0], pose[1], pose[2]))
	controls.add_child(marker)
	controls._barrier(controls, controls.index.barriers["cross_56"])

func read(district: Node3D, stream: String, offset: int) -> Array:
	var entry = map.refs.get(stream, {}).get(str(offset))
	if entry == null:
		return []
	junctions.seek(int(entry))
	return [district.block(junctions).to_vector3_array(),
			district.block(junctions).to_vector3_array(),
			district.block(junctions).to_color_array()]
