extends "res://terrain/stream_quality.gd"
## Absolute x/z coordinates, streamed independently from the camera and district nodes.
const BASE := "res://terrain/paving/"
const SURFACE := preload("res://terrain/paving/stone.gdshader")
var peak
var chunks := []
var loaded := {}
var material := ShaderMaterial.new()


func _ready() -> void:
	material.shader = SURFACE
	var index := FileAccess.open(BASE + "index.bin", FileAccess.READ)
	while index.get_position() < index.get_length():
		var filename := index.get_buffer(4).get_string_from_ascii()
		var low := Vector2(index.get_float(), index.get_float())
		var high := Vector2(index.get_float(), index.get_float())
		chunks.append([filename, low, high, index.get_32(), index.get_32(), index.get_32(), index.get_32()])


func _stream(eye: Vector3) -> void:
	var point := Vector2(eye.x, eye.z)
	var gap_peak:=point.distance_to(Vector2(14620.,2339.))
	if not peak and gap_peak < 110.+scenery_scale*360.:
		peak=preload("res://terrain/paving/white_peak.gd").new()
		peak.name="SummitChain"
		add_child(peak)
		peak.build(material)
	elif peak and gap_peak>170.+scenery_scale*360.:
		peak.queue_free()
		peak=null
	var radius := horizon_scale * minf(3150., 1400. + maxf(0.,eye.y - 450.) * .8)
	for i in chunks.size():
		var row = chunks[i]
		var gap := point.distance_to(point.clamp(row[1], row[2]))
		if loaded.has(i):
			if gap > radius + horizon_scale * 186.:
				loaded[i].queue_free()
				loaded.erase(i)
		elif gap < radius:
			_load_section(i, row)


func _load_section(id: int, row: Array) -> void:
	var source := FileAccess.open(BASE + row[0] + ".bin", FileAccess.READ)
	source.seek(row[3])
	var raw := source.get_buffer(row[4]).decompress(row[5], FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size() == row[5])
	var count: int = row[6]
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0, count * 12).to_vector3_array()
	var repairs:Array=[]
	# A trail crossing 10-16 metres above the road used to pull both
	# pavements up through the arch. Use the lower survey for this page.
	if row[0]=="C2" and row[3]==16037 and count==25940:
		repairs=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/road.json"))
		var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for fix in repairs[0]:verts[int(fix[0])].y=fix[1]
		arrays[Mesh.ARRAY_VERTEX]=verts
	arrays[Mesh.ARRAY_TEX_UV] = raw.slice(count * 12, count * 20).to_vector2_array()
	arrays[Mesh.ARRAY_INDEX] = raw.slice(count * 20).to_int32_array()
	var dong:bool=row[0]=="H4" and row[3]==1342478
	if dong or not repairs.is_empty():
		var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV]
		var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
		# The new shell contains the whole road, including the formerly
		# patched piece under the trail. Keep the actual trail above it.
		var clip=FileAccess.open("res://terrain/tunnels/%s_road.bin"%("dong" if dong else "ring"),FileAccess.READ)
		var n=clip.get_32()
		var border=clip.get_32()
		var kept=clip.get_buffer(4*n).to_int32_array()
		var keep:=PackedInt32Array()
		for face in kept:
			for i in 3:keep.append(indices[face*3+i])
		for i in border:keep.append(verts.size()+i)
		indices=keep
		verts.append_array(clip.get_buffer(12*border).to_vector3_array())
		uv.append_array(clip.get_buffer(8*border).to_vector2_array())
		arrays[Mesh.ARRAY_VERTEX]=verts
		arrays[Mesh.ARRAY_TEX_UV]=uv
		arrays[Mesh.ARRAY_INDEX]=indices
	var resource := ArrayMesh.new()
	resource.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var page := MeshInstance3D.new()
	page.mesh = resource
	page.material_override = material
	page.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(page)
	loaded[id] = page
