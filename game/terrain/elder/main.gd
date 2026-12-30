extends "res://terrain/stream_quality.gd"
## Treat the 3 km crown as a landmark. The legacy town cells die off
## hundreds of metres before the ends of its branches can be seen.
const CENTER := Vector3(2970,840,3870)
var models := {}
var sections := {}
var barriers := {}
var spring: Node3D
var lod
var boughs
var collision_active := false
var village
var gates
var furnishings
var thresholds

func settlement(eye:Vector3, nearby:bool):
	if not nearby:
		if village:
			for item in [village,gates,furnishings,thresholds]:item.queue_free()
			village=null
			gates=null
			furnishings=null
			thresholds=null
		return
	if not village:
		village=preload("res://terrain/elder/village.gd").new()
		thresholds=preload("res://terrain/elder/thresholds.gd").new()
		gates=preload("res://terrain/elder/leaf_gates.gd").new()
		furnishings=preload("res://terrain/elder/furnish.gd").new()
		for item in [village,gates,furnishings,thresholds]:add_child(item)
	village.focus(eye)
	gates.focus(eye)
	furnishings.focus(eye)

func _process(delta):
	if lod:
		var cam=get_parent().get("cam")
		if cam and lod.eye.distance_squared_to(cam.global_position)>64.:
			lod.select_pages(cam.global_position,sections,scenery_scale,horizon_scale)
		var eye:Vector3=cam.global_position if cam else lod.eye
		# Start reading before the horizon mesh leaves the screen. The first
		# local frame must contain the replacements for the removed old bark.
		var box:AABB=lod.trunk_bounds
		var reach:= (2050. if boughs.loaded else 1750.)*horizon_scale
		if lod.tier<3 or eye.distance_squared_to(eye.clamp(box.position,box.end))<reach*reach:
			boughs.choose(eye,scenery_scale)
			boughs.pump()
		else:
			boughs.unload()
		lod.canopy_ready=boughs.loaded and boughs.remaining==0
		lod.pump()
		_sync_boughs()

	if village:
		var world=get_parent()
		thresholds.follow(world.cam.global_position,delta,world.sky.day if world.sky else 1.)
		village.focus(world.cam.global_position)
		furnishings.focus(world.cam.global_position)
		if world.sky:village.finish.set_shader_parameter("daylight",world.sky.day)


func read_mesh(stem: String) -> ArrayMesh:
	var fp := FileAccess.open("res://terrain/elder/"+stem+".bin",FileAccess.READ)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=fp.get_buffer(fp.get_32()).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL]=fp.get_buffer(fp.get_32()).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR]=fp.get_buffer(fp.get_32()).to_color_array()
	arrays[Mesh.ARRAY_INDEX]=fp.get_buffer(fp.get_32()).to_int32_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

func _stream(eye: Vector3):
	var d := eye.distance_to(CENTER)
	# Preserve the settlement and walking-collision envelope on all presets.
	collision_active=d<(2250. if collision_active else 2050.)
	if d<1550. and not spring:
		spring=preload("res://terrain/elder/spring.gd").new()
	elif d>1650. and spring:
		spring.queue_free()
		spring=null
	if spring and not spring.is_inside_tree():
		get_parent().get_node("places").sylvan.prepare(get_parent().get_node("places"))
		add_child(spring)
	settlement(eye,collision_active)
	if d>horizon_scale*(10500. if lod else 9900.):
		if lod:
			clear_roots()
			for item in models.values():
				item.queue_free()
			boughs.queue_free()
			boughs=null
			lod=null
			models.clear()
		return
	if not lod:
		var places=get_parent().get_node("places")
		var forest=places.sylvan
		forest.prepare(places)
		var start:int=forest.first+forest.WATER.size()
		boughs=preload("res://terrain/elder/boughs.gd").new()
		boughs.name="BranchDetail"
		add_child(boughs)
		boughs.attach(places.materials[start],get_parent().get("sky"),quality)
		lod=preload("res://terrain/elder/lod.gd").new()
		lod.open(self,models,places.materials.slice(start,start+2))
		index_bark()
	lod.select_pages(eye,sections,scenery_scale,horizon_scale)
	_sync_boughs()

# A manual focus or preset change can switch to the horizon outside
# _process. Withdraw the detailed overlays on the very same frame.
func _sync_boughs():
	boughs.visible=not lod.fallback[0].visible
	if village:village.reveal_boughs(boughs.visible)

func clear_roots():
	if village:village.clear_solids()
	clear_bark()

func clear_bark():
	for body in barriers.values():
		body.queue_free()
	barriers.clear()

# Build only the surfaces that can touch the walking capsule. This index
# includes long triangles that span more than one 64 m square.
func index_bark():
	var fp:FileAccess
	if sections.is_empty():
		fp=FileAccess.open("res://terrain/elder/near.bin",FileAccess.READ)
		while fp.get_position()<fp.get_length():
			var lo:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			var hi:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			var bytes:=fp.get_32()
			var start:=fp.get_position()
			var witness:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			sections[start]=[AABB(lo,hi-lo),bytes,witness]
			fp.seek(start+bytes)

func walk(foot: Vector3):
	if village:village.walk(foot)
	if not collision_active:
		clear_bark()
		return
	index_bark()
	var fp:FileAccess
	for offset in sections:
		var row=sections[offset]
		if barriers.has(offset):
			if not row[0].grow(16.).has_point(foot):
				barriers[offset].queue_free()
				barriers.erase(offset)
			continue
		if not row[0].grow(8.).has_point(foot):continue
		if not fp:fp=FileAccess.open("res://terrain/elder/near.bin",FileAccess.READ)
		fp.seek(offset)
		var shape:=ConcavePolygonShape3D.new()
		shape.set_faces(fp.get_buffer(row[1]).to_vector3_array())
		shape.backface_collision=true
		var node:=CollisionShape3D.new()
		node.shape=shape
		var solid:=StaticBody3D.new()
		solid.collision_layer=8
		solid.collision_mask=0
		solid.add_child(node)
		add_child(solid)
		barriers[offset]=solid
