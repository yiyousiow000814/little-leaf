extends Node3D
## Treat the 3 km crown as a landmark. The legacy town cells die off
## hundreds of metres before the ends of its branches can be seen.
const CENTER := Vector3(2970,840,3870)
var models := {}
var sections := {}
var barriers := {}
var spring: Node3D
var level := -1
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

func focus(eye: Vector3):
	var d := eye.distance_to(CENTER)
	var next := -1
	if d < (10500. if level>=0 else 9900.):
		next = 0 if d < (2250. if level==0 else 2050.) else 1
	if d<1550. and not spring:
		spring=preload("res://terrain/elder/spring.gd").new()
	elif d>1650. and spring:
		spring.queue_free()
		spring=null
	if spring and not spring.is_inside_tree():
		get_parent().get_node("places").sylvan.prepare(get_parent().get_node("places"))
		add_child(spring)
	settlement(eye,next==0)
	if next==level:
		return
	level=next
	if level<0:
		clear_roots()
		for item in models.values():
			item.queue_free()
		models.clear()
		return
	var places=get_parent().get_node("places")
	var forest=places.sylvan
	forest.prepare(places)
	for key in ["trunk","crown"]:
		if not models.has(key):
			var node:=MeshInstance3D.new()
			node.name=key
			add_child(node)
			models[key]=node
			node.material_override=places.materials[forest.first+forest.WATER.size()+int(key=="crown")]
		models[key].mesh=read_mesh(key+str(level))

func clear_roots():
	if village:village.clear_solids()
	clear_bark()

func clear_bark():
	for body in barriers.values():
		body.queue_free()
	barriers.clear()

# Build only the surfaces that can touch the walking capsule. This index
# includes long triangles that span more than one 64 m square.
func walk(foot: Vector3):
	if village:village.walk(foot)
	if level!=0:
		clear_bark()
		return
	var fp:FileAccess
	if sections.is_empty():
		fp=FileAccess.open("res://terrain/elder/near.bin",FileAccess.READ)
		while fp.get_position()<fp.get_length():
			var lo:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			var hi:=Vector3(fp.get_float(),fp.get_float(),fp.get_float())
			var bytes:=fp.get_32()
			sections[fp.get_position()]=[AABB(lo,hi-lo),bytes]
			fp.seek(fp.get_position()+bytes)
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
