extends "res://terrain/stream_quality.gd"
## Baked in 48 m cells in all three dimensions. Keep the storey immediately
## above and below the camera independent from the terrain's streaming ring.
const ROOT := "res://terrain/elder/"
const DETAIL_METRES := {"paths":270., "spans":270., "hollows":245., "free":245., "rooms":105., "supports":245.}
var pages := []
var streams := {}
var live := {}
var ground := {}
var finish := ShaderMaterial.new()
var last := Vector3.INF
const Cuts = preload("res://terrain/elder/bough_cut.gd")
var replacements := {"paths": Cuts.new("paths"), "spans": Cuts.new("spans")}
var paired := {}
var detailed := false

# Keep the walk shape alive when the rendered timber is exchanged. A page
# can contain only a replaced bridge, or also a porch and lift to retain.
func reveal_boughs(enabled:bool):
	if enabled == detailed:return
	detailed = enabled
	for i in paired:
		live[i].mesh = paired[i][int(detailed)]

func _ready():
	finish.shader=preload("res://terrain/elder/bough.gdshader")

func index_pages():
	for key in DETAIL_METRES:
		var file:=FileAccess.open(ROOT+key+".bin",FileAccess.READ)
		if not file:
			push_error("Missing tree settlement "+key)
			continue
		streams[key]=file
		while file.get_position()<file.get_length():
			var lo:=Vector3(file.get_float(),file.get_float(),file.get_float())
			var hi:=Vector3(file.get_float(),file.get_float(),file.get_float())
			var nv:=file.get_32()
			var solid:=file.get_32()
			var ni:=file.get_32()
			var size:=file.get_32()
			var packed:=file.get_32()
			pages.append([key,AABB(lo,hi-lo),nv,solid,ni,size,packed,file.get_position()])
			file.seek(file.get_position()+packed)

func load_page(i:int):
	var row=pages[i]
	var fp:FileAccess=streams[row[0]]
	fp.seek(row[7])
	var block:=fp.get_buffer(row[6]).decompress(row[5],FileAccess.COMPRESSION_DEFLATE)
	var nv:int=row[2]
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=block.slice(0,12*nv).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR]=block.slice(12*nv,28*nv).to_color_array()
	arrays[Mesh.ARRAY_INDEX]=block.slice(28*nv).to_int32_array()
	var skin:=ArrayMesh.new()
	skin.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var node:=MeshInstance3D.new()
	node.name=row[0]+str(i)
	node.mesh=skin
	if replacements.has(row[0]) and replacements[row[0]].pages.has(row[7]):
		var retained:PackedInt32Array = replacements[row[0]].clipped(row[7],arrays[Mesh.ARRAY_INDEX])
		var replacement:ArrayMesh
		if not retained.is_empty():
			arrays[Mesh.ARRAY_INDEX] = retained
			replacement = ArrayMesh.new()
			replacement.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		paired[i] = [skin,replacement]
		if detailed:node.mesh = replacement
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	node.material_override=finish
	add_child(node)
	live[i]=node

func _quality_changed(keys:Array):
	last=Vector3.INF
	super._quality_changed(keys)

func focus(eye:Vector3):
	stream_eye=eye
	if eye.distance_to(last)<20.:return
	last=eye
	if pages.is_empty():index_pages()
	for i in pages.size():
		var row=pages[i]
		var box:AABB=row[1]
		var reach:float=scenery_scale*DETAIL_METRES[row[0]]
		if live.has(i):
			if not box.grow(reach+35.).has_point(eye):
				live[i].queue_free()
				live.erase(i)
				paired.erase(i)
				ground.erase(i)
		elif box.grow(reach).has_point(eye):
			load_page(i)

func clear_solids():
	for body in ground.values():body.queue_free()
	ground.clear()

func walk(foot:Vector3):
	for i in live:
		var row=pages[i]
		if not row[3]:continue
		var box:AABB=row[1]
		if ground.has(i):
			if not box.grow(11.).has_point(foot):
				ground[i].queue_free()
				ground.erase(i)
			continue
		if not box.grow(5.).has_point(foot):continue
		var shape:=ConcavePolygonShape3D.new()
		var original:ArrayMesh = paired[i][0] if paired.has(i) else live[i].mesh
		var faces:PackedVector3Array=original.get_faces()
		# Solid triangles precede purely visual leaves, ropes and ornaments.
		shape.set_faces(faces.slice(0,row[3]))
		shape.backface_collision=true
		var collision:=CollisionShape3D.new()
		collision.shape=shape
		var body:=StaticBody3D.new()
		body.collision_layer=8
		body.collision_mask=0
		body.add_child(collision)
		live[i].add_child(body)
		ground[i]=body

func floor_near(foot:Vector3):
	walk(foot)
	var q:=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*.48,foot-Vector3.UP*1.8,8)
	var result:=get_world_3d().direct_space_state.intersect_ray(q)
	if not result.is_empty() and is_ancestor_of(result.collider) and absf(result.normal.y)>.55:
		return result.position.y
	return null
