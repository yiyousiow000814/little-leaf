extends "res://terrain/stream_quality.gd"

# Bridges are global, not duplicated at the district boundaries.
const DIR = "res://terrain/trainbridges/"
const FINISH = preload("res://terrain/trainbridges/span.gdshader")
var material := ShaderMaterial.new()
var pages := []
var centers := PackedVector3Array()
var streams := {}
var active := {}

var rescue=preload("res://terrain/trainbridges/rescue.gd").new()

func _ready():
	rescue.prepare(get_parent())
	material.shader = FINISH
	var info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	pages = info.pages
	for row in pages:
		centers.append(Vector3(row[1][0], row[1][1], row[1][2]))

func read_page(entry, crossing_detail:=false, seaside:=false):
	var index := int(entry[0])
	if not streams.has(index):
		streams[index] = FileAccess.open(DIR + "train%d.bin" % index, FileAccess.READ)
	var file: FileAccess = streams[index]
	file.seek(int(entry[1]))
	var raw := file.get_buffer(int(entry[3])).decompress(int(entry[2]), FileAccess.COMPRESSION_DEFLATE)
	var count := int(entry[4])*3
	assert(raw.size() == count*28)
	# The skew road intersects the north and south side paths at different
	# chainages. Only the handrail detail changes, never track or bridge bed.
	if crossing_detail and count == 1536*3:
		var patch := FileAccess.open(DIR+"crossing56.bin", FileAccess.READ)
		var digest := HashingContext.new()
		digest.start(HashingContext.HASH_SHA256)
		digest.update(raw)
		if digest.finish() == patch.get_buffer(32):
			var size := patch.get_32()
			var replacement := patch.get_32()*3
			var rails := patch.get_buffer(patch.get_length()-40).decompress(size,FileAccess.COMPRESSION_DEFLATE)
			assert(rails.size()==replacement*28)
			# Replace faces [48,192) in the independent vertex and colour streams.
			var points := raw.slice(0,48*36)+rails.slice(0,replacement*12)+raw.slice(192*36,count*12)
			var paint := raw.slice(count*12,count*12+48*48)+rails.slice(replacement*12)+raw.slice(count*12+192*48)
			raw = points+paint
			count += replacement-144*3
		else:
			push_warning("Bridge survey changed. Rebuild crossing56 before review.")
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0,count*12).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(count*12).to_color_array()
	if entry[1] in [6953963,6956526] and index==0:
		var pts=arrays[Mesh.ARRAY_VERTEX]
		for j in pts.size():
			var x=pts[j].x
			pts[j].y+=lerpf(.474,.427,clampf((x-14340.)/17.,0.,1.))
		arrays[Mesh.ARRAY_VERTEX]=pts
	if seaside:preload("res://terrain/stations/joint.gd").seat_bridge(arrays[Mesh.ARRAY_VERTEX],arrays[Mesh.ARRAY_COLOR])
	var geometry := ArrayMesh.new()
	geometry.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var body := MeshInstance3D.new()
	body.mesh = geometry
	body.material_override = material
	add_child(body)
	return body

func _stream(eye:Vector3):
	var air=flight_radius()
	rescue.stream(self,eye,1550.*horizon_scale)
	var reach := [1550. * horizon_scale, 325. * scenery_scale]
	var keep := [1605. * horizon_scale, 380. * scenery_scale]
	for j in pages.size():
		var row: Array = pages[j]
		var gap: float = eye.distance_to(centers[j]) - row[2]
		var within=air>0. and Vector2(eye.x-centers[j].x,eye.z-centers[j].z).length()-row[2]<air
		for layer in 2:
			var visible=within and layer==0
			if row[3+layer] == null:continue
			var id := j*2 + layer
			if active.has(id):
				if not visible and gap > keep[layer]:
					active[id].queue_free()
					active.erase(id)
			elif visible or gap < reach[layer]:
				var crossing_detail := layer==1 and Vector2(centers[j].x,centers[j].z).distance_to(Vector2(23269.3,14297.3))<10.
				var seaside := Vector2(centers[j].x,centers[j].z).distance_to(Vector2(6150.,10770.))<20. and "--station-survey" in OS.get_cmdline_user_args()
				active[id] = read_page(row[3 + layer], crossing_detail, seaside)
