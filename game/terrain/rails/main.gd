extends "res://terrain/stream_quality.gd"
const StationSurvey=preload("res://terrain/stations/trim.gd")
const Sakura=preload("res://terrain/sakura_stop/replace.gd")

const DIR := "res://terrain/rails/"
const TRACK := preload("res://terrain/rails/track.gdshader")
const MAX_DISTANCE := 800.0

var pages: Array
var centers := PackedVector3Array()
var streams := {}
var active := {}
var enclosed:=ShaderMaterial.new()
var track := ShaderMaterial.new()
var fittings := StandardMaterial3D.new()
var oldtown=preload("res://terrain/rails/oldtown.gd").new()
var mai_track:=ShaderMaterial.new()
var mai_ties:=ShaderMaterial.new()
var sleeper := BoxMesh.new()
var cable := CylinderMesh.new()

var oasis_pages={}
func _ready():
	var pack=FileAccess.open("res://terrain/stations/oasis_pages.bin",FileAccess.READ)
	while pack.get_position()<pack.get_length():
		var key=pack.get_32()
		var size=pack.get_32()
		oasis_pages[key]=[size,pack.get_buffer(pack.get_32())]
	# B40: two west approach tracks and the loop on both sides.
	var river=FileAccess.open("res://terrain/tunnels/maple_tracks.bin",FileAccess.READ)
	while river.get_position()<river.get_length():
		var key=river.get_32()
		var size=river.get_32()
		oasis_pages[key]=[size,river.get_buffer(river.get_32())]
	pages = JSON.parse_string(FileAccess.get_file_as_string(DIR + "lines.json"))
	for row in pages:
		centers.append(Vector3(row[0],row[1],row[2]))
	track.shader = TRACK
	enclosed.shader=preload("res://terrain/tunnels/sleeper.gdshader")
	track.set_shader_parameter("station_survey",StationSurvey.enabled())
	mai_track.shader=preload("res://terrain/places/mai_surface.gdshader")
	mai_ties.shader=mai_track.shader
	mai_track.set_shader_parameter("kind",1)
	mai_ties.set_shader_parameter("kind",2)
	sleeper.size = Vector3.ONE
	cable.height = 1.0
	cable.radial_segments = 7
	cable.rings = 0
	fittings.vertex_color_use_as_albedo = true
	fittings.roughness = 0.84

func near_tunnel(at:Vector3)->bool:
	var bores=get_node_or_null("../tunnels")
	if bores:
		for b in bores.blocks:
			if absf(at.x-clampf(at.x,b[3],b[6]))<=120. and absf(at.z-clampf(at.z,b[5],b[8]))<=120.:return true
	return false

func read_page(i: int) -> Node3D:
	if i==27: # Entire siding delivered by the river scene.
		var page=Node3D.new()
		add_child(page)
		return page
	var row: Array = pages[i]
	var archive := int(row[3])
	if not streams.has(archive):
		streams[archive] = FileAccess.open(DIR+"line_%02d.bin" % archive, FileAccess.READ)
	var f: FileAccess = streams[archive]
	f.seek(int(row[4]))
	var raw:PackedByteArray
	if oasis_pages.has(i):
		var section=oasis_pages[i]
		raw=section[1].decompress(section[0],FileAccess.COMPRESSION_DEFLATE)
	else:
		raw=f.get_buffer(int(row[5])).decompress(int(row[6]),FileAccess.COMPRESSION_DEFLATE)
	var replace=centers[i].x in [21372.,21588.] and absf(centers[i].z-13106.)<=1. and Sakura.enabled()
	var survey=StationSurvey.area(AABB(centers[i]-Vector3.ONE*115.,Vector3.ONE*230.))
	var pos := 24
	var body := Node3D.new()
	body.position = centers[i]
	var wheat:=Rect2(7050.,8286.,672.,624.).has_point(Vector2(centers[i].x,centers[i].z))
	add_child(body)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	for k in 6:
		var size := raw.decode_u32(k*4)
		if size == 0:
			continue
		var field := raw.slice(pos,pos+size)
		pos += size
		match k:
			0: arrays[Mesh.ARRAY_VERTEX] = field.to_vector3_array()
			1: arrays[Mesh.ARRAY_NORMAL] = field.to_vector3_array()
			2: arrays[Mesh.ARRAY_COLOR] = field.to_color_array()
			3:
				arrays[Mesh.ARRAY_INDEX] = field.to_int32_array()
				if replace:Sakura.trim_track(arrays,centers[i])
				if survey>=0:
					StationSurvey.rails(arrays,centers[i],survey)
					if arrays[Mesh.ARRAY_INDEX].is_empty():continue
				oldtown.shade_bed(centers[i],arrays)
				var bed := MeshInstance3D.new()
				bed.mesh = ArrayMesh.new()
				bed.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
				bed.material_override = mai_track if wheat else track
				body.add_child(bed)
			_:
				if replace:
					field=Sakura.trim_props(field,centers[i])
					size=field.size()
					if not size:continue
				if survey>=0:
					var stops=get_node_or_null("../StationSurvey")
					var frames=[]
					var dressed=stops and stops.current==survey and stops.tie_mesh!=null and k==4
					field=StationSurvey.sleepers(field,centers[i],survey,frames if dressed else null)
					if not frames.is_empty():
						preload("res://terrain/stations/tie.gd").batch(body,stops.tie_mesh,frames)
					size=field.size()
					if not size:continue
				if k==4:oldtown.fit(body,centers[i],field)
				var detail := MultiMeshInstance3D.new()
				var multi := MultiMesh.new()
				multi.mesh = sleeper if k==4 else cable
				multi.transform_format = MultiMesh.TRANSFORM_3D
				multi.use_colors = true
				multi.instance_count = size >> 6
				multi.buffer = field.to_float32_array()
				detail.multimesh = multi
				detail.material_override = mai_ties if wheat and k==4 else (enclosed if k==4 and near_tunnel(centers[i]) else fittings)
				body.add_child(detail)
	assert(pos == raw.size())
	return body

func _stream(eye: Vector3):
	var air=flight_radius()
	for i in pages.size():
		var radius := eye.distance_to(centers[i])
		if air>0. and Vector2(eye.x-centers[i].x,eye.z-centers[i].z).length()<air:radius=0.
		if active.has(i):
			if radius > horizon_scale * (MAX_DISTANCE + 100.0):
				active[i].queue_free()
				active.erase(i)
		elif radius < horizon_scale * MAX_DISTANCE:
			active[i] = read_page(i)
