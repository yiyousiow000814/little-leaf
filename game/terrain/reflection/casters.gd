extends Node3D
## Only reduced copies can reach layer 15. No second copy of interactive
## interiors, entries, lights, distant city blocks or the water surface.
const MASK := 16384
const SHADE = preload("res://terrain/reflection/shore.gdshader")
var world
var towns
var outside
var walls := ShaderMaterial.new()
var wood := ShaderMaterial.new()
var held := {}
var wanted := {}
var archive: FileAccess
var anchor: Vector3

func setup(scene):
	world=scene
	towns=scene.get_node("places")
	outside=scene.get_node_or_null("forest97")
	archive=FileAccess.open(towns.ATLAS,FileAccess.READ)
	wood.shader=SHADE
	walls.shader=SHADE
	walls.set_shader_parameter("facade",true)

func clear():
	for node in held.values():
		node.queue_free()
	held.clear()
	wanted.clear()

func near_shore(box:AABB) -> bool:
	var p:=anchor.clamp(box.position,box.end)
	return p.distance_squared_to(anchor) <= 150.*150.

func keep(key:int) -> bool:
	wanted[key]=true
	return held.has(key)

func attach(key:int,node:GeometryInstance3D,mat:Material,pose:=Transform3D.IDENTITY):
	node.layers=MASK
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.material_override=mat
	node.transform=pose
	held[key]=node
	add_child(node)

func solid(key:int,mesh:Mesh,mat:Material,pose:=Transform3D.IDENTITY):
	var copy:=MeshInstance3D.new()
	copy.mesh=mesh
	attach(key,copy,mat,pose)

func silhouette(key:int,cell:Array):
	archive.seek(cell[2])
	var data:=[]
	data.resize(Mesh.ARRAY_MAX)
	var hull=towns.westbay.distant(cell[2],towns.block(archive))
	hull=preload("res://terrain/places/station_levels.gd").distant(cell[2],hull,towns.shop_skin.plans)
	data[Mesh.ARRAY_VERTEX]=hull.to_vector3_array()
	data[Mesh.ARRAY_NORMAL]=towns.block(archive).to_vector3_array()
	data[Mesh.ARRAY_COLOR]=towns.block(archive).to_color_array()
	if data[Mesh.ARRAY_VERTEX].is_empty():return
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	solid(key,mesh,walls)

func trees(key:int,source:MultiMeshInstance3D,model:Mesh):
	var original:=source.multimesh
	if not original.instance_count:return
	var placements:=original.buffer
	# The headless dummy renderer keeps the size but no transform buffer.
	if placements.is_empty():return
	var grove:=MultiMesh.new()
	grove.transform_format=MultiMesh.TRANSFORM_3D
	grove.use_colors=original.use_colors
	grove.use_custom_data=original.use_custom_data
	grove.mesh=model
	grove.instance_count=original.instance_count
	grove.buffer=placements
	var copy:=MultiMeshInstance3D.new()
	copy.multimesh=grove
	attach(key,copy,wood,source.global_transform)

func settlement():
	for index in towns.active:
		var i:int=index if index>=0 else ~index
		var cell:Array=towns.cells[i]
		var parent:Node3D=towns.active[index]
		if not near_shore(cell[0]) or parent.is_queued_for_deletion():continue
		# Use the same shell index regardless of the primary camera's LOD.
		if cell[1]==0 and cell[3]:
			if not keep(i+1):silhouette(i+1,cell)
			continue
		for child in parent.get_children():
			var key:int=child.get_instance_id()
			if child is MultiMeshInstance3D and child.has_meta("stand"):
				if not near_shore(child.get_meta("stand")) or keep(key):continue
				trees(key,child,towns.tree_model(child.get_meta("kind"),child.get_meta("variant"),true,true))
			elif child is MeshInstance3D:
				# Omit water itself and alpha overlays. Some pier strips are
				# stored as street geometry, some among fixtures.
				if child.material_override==world.mats[1] or child.material_override==towns.materials[1]:continue
				if not child.mesh or not near_shore(child.global_transform*child.get_aabb()):continue
				if keep(key):continue
				solid(key,child.mesh,wood,child.global_transform)

func ground():
	for pieces in world.patches.values():
		for piece in pieces:
			var dist:Vector2=(Vector2(piece.position.x+48.,piece.position.z+48.)-Vector2(anchor.x,anchor.z)).abs()-Vector2(48.,48.)
			if dist.max(Vector2.ZERO).length_squared()>150.*150.:continue
			var key:int=piece.get_instance_id()
			if keep(key):continue
			var copy:=MeshInstance3D.new()
			copy.mesh=world.patch_meshes[2]
			copy.custom_aabb=piece.custom_aabb
			attach(key,copy,piece.material_override,piece.global_transform)

func wild():
	if not outside:return
	var centre:=Vector2(anchor.x,anchor.z)
	for page in outside.active:
		var x:=int(page)%int(outside.stride)
		var z:=floori(float(page)/outside.stride)
		var origin:=Vector2(x,z)*float(outside.span)
		var nearest:=centre.clamp(origin,origin+Vector2.ONE*float(outside.span))
		if nearest.distance_squared_to(centre)>150.*150.:continue
		var nodes:Array=outside.active[page]
		var groups:Array=outside.fringe_groups.get(page,outside.pages[page][4])
		for j in nodes.size():
			var key:int=nodes[j].get_instance_id()
			if not keep(key):
				trees(key,nodes[j],outside._mesh(int(groups[j][0]),2,0))

func update(target:Vector3):
	anchor=target
	wanted.clear()
	ground()
	settlement()
	wild()
	for key in held.keys():
		if not wanted.has(key):
			held[key].queue_free()
			held.erase(key)
