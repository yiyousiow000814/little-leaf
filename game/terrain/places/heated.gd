extends RefCounted
## Zebra crossings in the snow country lie on a heated slab: wet dark road,
## yellow bars and a rim of half-melted snow. tools/country/heated.py drapes
## each slab over the finished street mesh and lists the white bars it replaces.
const DATA := "res://terrain/places/heated.bin"
const REACH := 430.
const RIM := 85.

var sources := {}
var beds := {}
var rows := []
var base := 0
var active := {}
## One [slab, rim] pair for ground painted with the terrain, one for lit ground.
var paints := []
var world: Node
## Set by the baker only: receives every finished street batch.
var record := Callable()

func _init():
	if not FileAccess.file_exists(DATA):return
	var fp := FileAccess.open(DATA,FileAccess.READ)
	var info = JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())
	base = fp.get_position()
	rows = info.crossings
	for pair in [[info.paint,sources],[info.beds,beds]]:
		for path in pair[0]:
			pair[1][path] = {}
			for offset in pair[0][path]:
				pair[1][path][int(offset)] = pair[0][path][offset]

## Lowers the snowed street by 2 cm under each slab, vertex by vertex, so that
## no lip of it shows through the kerb. Shared vertices keep the mesh closed,
## and walking uses this same mesh.
func sink(source: String, offset: int, geometry: Array):
	if not beds.has(source):return
	var hits = beds[source].get(offset)
	if hits == null:return
	var xyz: PackedVector3Array = geometry[0].to_vector3_array()
	for index in hits:
		var r = rows[int(index)]
		for i in xyz.size():
			var x: float = xyz[i].x-r[0]
			var z: float = xyz[i].z-r[2]
			var u: float = x*r[3]+z*r[4]
			if u > -r[10] and u < r[11] and absf(z*r[3]-x*r[4]) < r[6]+.3:xyz[i].y -= .02
	geometry[0] = xyz.to_byte_array()

## Runs on the street worker. Drops the white bars from the original batch,
## before it is merged with its neighbours.
func clear_paint(source: String, offset: int, geometry: Array):
	var hits = sources[source].get(offset)
	if hits == null:return
	var xyz: PackedVector3Array = geometry[0].to_vector3_array()
	var tone: PackedColorArray = geometry[2].to_color_array()
	var kept := [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start := 0
	var count := xyz.size()/3
	for i in count+1:
		if i < count and not _bar(xyz,tone,i*3,hits):continue
		if i > start:
			for channel in 3:
				var width := 48 if channel == 2 else 36
				kept[channel].append_array(geometry[channel].slice(start*width,i*width))
		start = i+1
	for channel in 3:geometry[channel] = kept[channel]

func _bar(xyz: PackedVector3Array, tone: PackedColorArray, k: int, hits: Array) -> bool:
	# Road white, or the two ochres of the tactile strip: the slab carries both.
	var white := tone[k].b > .8
	if not white and (tone[k].b > .45 or tone[k].r < .85 or absf(tone[k].g-.737) < .03):return false
	var p := (xyz[k]+xyz[k+1]+xyz[k+2])/3.
	for index in hits:
		var r = rows[int(index)]
		var x: float = p.x-r[0]
		var z: float = p.z-r[2]
		var wide := .1 if white else 3.5
		if absf(x*r[3]+z*r[4]) < r[5]+wide and absf(z*r[3]-x*r[4]) < r[6]+(.1 if white else 1.4):return true
	return false

func focus(parent: Node3D, eye: Vector3):
	if rows.is_empty():return
	var reach: float = REACH*maxf(1.,parent.scenery_scale)
	for i in rows.size():
		var distance := eye.distance_to(Vector3(rows[i][0],rows[i][1],rows[i][2]))
		if distance < reach and not active.has(i):
			active[i] = mount(parent,rows[i])
		elif distance > reach+40. and active.has(i):
			active[i].queue_free()
			active.erase(i)

func mount(parent: Node3D, row: Array) -> Node3D:
	if paints.is_empty():
		var noise := FastNoiseLite.new()
		noise.seed = 71
		noise.frequency = .021
		noise.fractal_octaves = 4
		var grain := NoiseTexture2D.new()
		grain.noise = noise
		grain.width = 512
		grain.height = 512
		grain.seamless = true
		grain.generate_mipmaps = true
		for painted in ["","#define PAINTED\n"]:
			var pair := []
			for rim in ["","#define RIM\n"]:
				var cut := Shader.new()
				cut.code = painted+rim+preload("res://terrain/places/heated.gdshader").code
				var paint := ShaderMaterial.new()
				paint.shader = cut
				paint.set_shader_parameter("grain",grain)
				pair.append(paint)
			paints.append(pair)
		world = parent.get_parent()
		world.get_tree().process_frame.connect(sync)
		sync()
	var root := Node3D.new()
	root.name = "HeatedCrossing"
	root.position = Vector3(row[0],row[1],row[2])
	var fp := FileAccess.open(DATA,FileAccess.READ)
	for layer in 2:
		# 0: the slab. 1: the raised rim, only useful from nearby.
		var part = row[7+layer]
		fp.seek(base+int(part[0]))
		var raw := fp.get_buffer(int(part[1])).decompress(int(part[2]),FileAccess.COMPRESSION_DEFLATE)
		var n := int(part[3])
		var data := []
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX] = raw.slice(0,n*12).to_vector3_array()
		data[Mesh.ARRAY_NORMAL] = raw.slice(n*12,n*24).to_vector3_array()
		data[Mesh.ARRAY_TEX_UV] = raw.slice(n*24,n*32).to_vector2_array()
		data[Mesh.ARRAY_TEX_UV2] = raw.slice(n*32,n*40).to_vector2_array()
		var tint := PackedColorArray()
		tint.resize(n)
		for k in n:tint[k] = Color8(raw[n*40+k*4],raw[n*40+k*4+1],raw[n*40+k*4+2],raw[n*40+k*4+3])
		data[Mesh.ARRAY_COLOR] = tint
		data[Mesh.ARRAY_INDEX] = raw.slice(n*44).to_int32_array()
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		mesh.surface_set_material(0,paints[int(row[9])][layer])
		var patch := MeshInstance3D.new()
		patch.mesh = mesh
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if layer:
			patch.visibility_range_end = RIM
			patch.visibility_range_end_margin = 6.
		root.add_child(patch)
	parent.add_child(root)
	return root

func sync():
	var ground = world.mats[0]
	for key in [&"lightdir",&"world_tint",&"world_density",&"world_mist"]:
		var value = ground.get_shader_parameter(key)
		if value == null:continue
		for paint in paints[1]:paint.set_shader_parameter(key,value)
		# Wet asphalt mirrors the sky it lies under; there are no probes outdoors.
		if key == &"world_mist":paints[0][0].set_shader_parameter("sky_tone",value)
