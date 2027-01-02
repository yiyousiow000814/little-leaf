extends RefCounted
## A district-scoped library. Interior removal also frees this street's model
## and print cache, with no per-family copies of the source GLB geometry.
const PAINT=preload("res://terrain/rooms/decor/paint.gdshader")
var station=preload("res://terrain/rooms/decor/station.gd").new()
var bank: FileAccess
var start: int
var manifest: Dictionary
var models: Dictionary
var textures: Dictionary
var paints: Dictionary

func _init(file_name:String="park"):
	bank=FileAccess.open("res://terrain/rooms/decor/"+file_name+".bin",FileAccess.READ)
	manifest=JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	start=bank.get_position()

func _read(span: Array) -> PackedByteArray:
	bank.seek(start+int(span[0]))
	return bank.get_buffer(int(span[1])).decompress(int(span[2]),FileAccess.COMPRESSION_DEFLATE)

func payload(id: String) -> PackedByteArray:
	# These twelve plans are already cropped from this survey in leaf.bin.
	if preload("res://town/station_rooms.gd").PORTALS.has(id):return PackedByteArray()
	if manifest.plans.has(id):return _read(manifest.plans[id].payload)
	return PackedByteArray()

func _image(span: Array):
	if not textures.has(span[0]):
		var img=Image.new()
		var status=img.load_png_from_buffer(_read(span))
		assert(status==OK)
		img.generate_mipmaps()
		textures[span[0]]=ImageTexture.create_from_image(img)
	return textures[span[0]]

func _shape(key: String):
	if models.has(key):return models[key]
	var meshes=[]
	for part in manifest.models[key]:
		var mesh=ArrayMesh.new()
		var arrays=[]
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=_read(part[5]).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL]=_read(part[6]).to_vector3_array()
		arrays[Mesh.ARRAY_TEX_UV]=_read(part[7]).to_vector2_array()
		if part[8]:arrays[Mesh.ARRAY_COLOR]=_read(part[8]).to_color_array()
		arrays[Mesh.ARRAY_INDEX]=_read(part[9]).to_int32_array()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		meshes.append(mesh)
	models[key]=meshes
	return meshes

func _tint(mode: int, colors: Array, code: String):
	var mat=ShaderMaterial.new()
	mat.shader=PAINT
	mat.set_shader_parameter("mode",mode)
	var dyes=colors.duplicate()
	if code.begins_with("#"):
		dyes.append(code)
		code="555"
	for i in code.length():
		var c=Color(dyes[int(code[i])])
		mat.set_shader_parameter("c"+str(i+1),Vector3(c.r,c.g,c.b))
	return mat

func _material(part, colors, code):
	var name=part[0]
	var mode=2 if name.begins_with("换图") else (1 if name.begins_with("图") else 0)
	var ink=_tint(mode,colors,code)
	ink.set_shader_parameter("metal",part[2])
	ink.set_shader_parameter("rough",part[1])
	if name.ends_with("发光"):ink.set_shader_parameter("shine",1.15)
	for k in part[4].size():
		ink.set_shader_parameter(["art","base","weights"][k],_image(part[4][k]))
	if part[3]<1.:
		ink.shader=preload("res://terrain/rooms/decor/jar.gdshader")
		ink.set_shader_parameter("opacity",part[3])
	return ink

func _near_item(key:String) -> bool:
	return key.begins_with("台_") or key.begins_with("墙_") or key.begins_with("地_") or key.begins_with("椅_")

# Decode one nearby group per frame before the threshold is reached.
# Visibility and collision still change together at the original distance.
func _prime(plan:Dictionary) -> bool:
	for row in plan.items:
		var key:String=row[0]
		if not _near_item(key):continue
		var code:String=row[5]
		var prefix:=key+"/"+code+str(plan.colors)+"/"
		if paints.has(prefix+"0") or manifest.models[key].is_empty():continue
		var meshes=_shape(key)
		for i in meshes.size():
			paints[prefix+str(i)]=_material(manifest.models[key][i],plan.colors,code)
		return true
	return false

func _items(group: Node3D, plan: Dictionary, close: bool):
	var groups={}
	for row in plan.items:
		var key=row[0]
		var detail=_near_item(key)
		if detail!=close:continue
		var pose=Transform3D(Basis(Vector3.UP,deg_to_rad(row[4])),Vector3(row[1],row[2],row[3]))
		var tag=key+"/"+row[5]
		if not groups.has(tag):groups[tag]=[row,[]]
		groups[tag][1].append(pose)
		if row[6]:
			var box=row[6]
			var solid=StaticBody3D.new()
			var volume=BoxShape3D.new()
			volume.size=Vector3(box[3]-box[0],box[5]-box[2],box[4]-box[1])
			var hit=CollisionShape3D.new()
			hit.shape=volume
			hit.position=Vector3(box[3]+box[0],box[5]+box[2],-box[4]-box[1])*.5
			solid.collision_layer=16
			solid.transform=pose
			solid.add_child(hit)
			group.add_child(solid)
	for pair in groups.values():
		var row=pair[0]
		var key=row[0]
		var meshes=_shape(key)
		for i in meshes.size():
			var tag=key+"/"+row[5]+str(plan.colors)+"/"+str(i)
			if not paints.has(tag):
				paints[tag]=_material(manifest.models[key][i],plan.colors,row[5])
			var batch=MultiMesh.new()
			batch.transform_format=MultiMesh.TRANSFORM_3D
			batch.mesh=meshes[i]
			batch.instance_count=pair[1].size()
			for j in batch.instance_count:batch.set_instance_transform(j,pair[1][j])
			var node=MultiMeshInstance3D.new()
			node.multimesh=batch
			node.material_override=paints[tag]
			if key.begins_with("台_") or key.begins_with("墙_"):group.get_node("/root/Quality").distance(node,"scenery",0.,12.)
			group.add_child(node)

func _wall_tint(colors: Array,_pattern:String):
	return _tint(3,colors,"123")

func _wall(group: Node3D, plan: Dictionary, id: String):
	var batches={}
	for p in plan.panels:
		if not batches.has(p[0]):
			var st=SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			batches[p[0]]=st
		var st=batches[p[0]]
		var side=p[1]
		var along=side=="S" or side=="N"
		var reverse=side=="N" or side=="W"
		for k in ([0,2,1,0,3,2] if reverse else [0,1,2,0,2,3]):
			var along_wall=p[4] if k==0 or k==3 else p[6]
			var height=p[5] if k<2 else p[7]
			st.set_uv(Vector2(along_wall/3.,1.-height/2.9))
			st.add_vertex(Vector3(along_wall,p[3]+height,-p[2]) if along else Vector3(p[2],p[3]+height,-along_wall))
	for pattern in batches:
		var st=batches[pattern]
		st.generate_normals()
		var surface=MeshInstance3D.new()
		surface.mesh=st.commit()
		surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat=_wall_tint(plan.colors,pattern)
		var c=Color(plan.colors[0])
		mat.set_shader_parameter("c0",Vector3(c.r,c.g,c.b))
		mat.set_shader_parameter("art",_image(manifest.walls[pattern]))
		if id in station.STREET:
			mat.set_shader_parameter("handwork",2 if pattern=="木板下墙" else 1)
		surface.material_override=mat
		group.add_child(surface)

func _rug(group, plan):
	for r in plan.rugs:
		var w=r[2]-r[0]
		var d=r[3]-r[1]
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in [0,2,1,0,3,2]:
			var u=0. if i==0 or i==3 else w
			var v=0. if i<2 else d
			st.set_uv(Vector2(u,v))
			st.add_vertex(Vector3(r[0]+u,r[4]+.018,-r[1]-v))
		st.generate_normals()
		var surface=MeshInstance3D.new()
		surface.mesh=st.commit()
		surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var mat=_tint(5,plan.colors,r[6])
		mat.set_shader_parameter("c0",Vector3(w,d,["","圆编","边框","宽条","流苏格"].find(r[5])))
		surface.material_override=mat
		group.add_child(surface)

func _dress(house, plan):
	var replaced=0
	for node in house.get_children():
		if node is MeshInstance3D:
			for p in plan.replace:
				if node.position.distance_to(Vector3(p[0],p[1],p[2]))<.01:
					node.free()
					replaced+=1
					break
		elif node is Node3D and node.get_child_count()>=2 and node.get_child(0) is MeshInstance3D and node.get_child(0).mesh is CylinderMesh:
			for p in plan.curtains:
				if absf(node.position.y-p[4]-1.55)>1.45:continue
				if not Rect2(p[0],p[1],p[2]-p[0],p[3]-p[1]).grow(.005).has_point(Vector2(node.position.x,-node.position.z)):continue
				for i in range(1,node.get_child_count()):
					var cloth=node.get_child(i)
					var mat=_tint(4,plan.colors,p[5])
					mat.set_shader_parameter("rough",.94)
					cloth.material_override=mat
				break
	assert(replaced==plan.replace.size())

func decorate(house, id, lights):
	if not manifest.plans.has(id):return
	var plan=manifest.plans[id]
	_dress(house,plan)
	station.polish(house,id)
	var group=Node3D.new()
	group.name="ParkRoad"
	house.add_child(group)
	_wall(group,plan,id)
	_items(group,plan,false)
	for p in plan.lights:lights.append(Vector3(p[0],p[1],p[2]))
	house.set_meta("decor",plan.items.size())
func _near_plan(plan,at: Vector2,margin: float)->bool:
	return Rect2(plan.bounds[0],0,plan.bounds[1],plan.bounds[2]).grow(margin).has_point(at)

func refresh(occupants, lights, eye):
	var prepared:=false
	for id in occupants:
		if not manifest.plans.has(id):continue
		var house=occupants[id]
		var plan=manifest.plans[id]
		var local=house.to_local(eye)
		var at_local=Vector2(local.x,-local.z)
		var group=house.get_node("ParkRoad")
		var detail=group.get_node_or_null("Near")
		var near=_near_plan(plan,at_local,2.35 if detail else 1.8)
		if near and not detail:
			detail=Node3D.new()
			detail.name="Near"
			group.add_child(detail)
			_items(detail,plan,true)
			_rug(detail,plan)
		elif not near and detail:
			detail.free()
		elif not near and not prepared and not group.has_meta("primed") and _near_plan(plan,at_local,5.):
			prepared=_prime(plan)
			if not prepared:group.set_meta("primed",true)
	for bulb in lights:
		if not bulb.visible:continue
		if bulb.get_meta("dining",false):continue
		var warm=false
		for id in occupants:
			if not manifest.plans.has(id):continue
			var p=occupants[id].to_local(bulb.global_position)
			for at in manifest.plans[id].lights:
				if p.distance_squared_to(Vector3(at[0],at[1],at[2]))<.0001:
					warm=true
					break
			if warm:break
		bulb.light_color=Color("ffdfae" if warm else "ffe2b4")

# A first use of the tinted glass multimesh can block Vulkan pipeline
# compilation on the first visible frame. Render that pass once while the
# connected world starts, using a small private viewport with matching MSAA.
static func prepare_glass(world: Node3D) -> void:
	if DisplayServer.get_name()=="headless":return
	var view:=SubViewport.new()
	view.own_world_3d=true
	view.size=Vector2i(16,16)
	preload("res://quality/preview.gd").match_samples(view, world.get_viewport())
	view.render_target_update_mode=SubViewport.UPDATE_ONCE
	world.add_child(view)
	view.add_child(Camera3D.new())
	var part:=ArrayMesh.new()
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=PackedVector3Array([Vector3(-1,-1,-2),Vector3(0,1,-2),Vector3(1,-1,-2)])
	arrays[Mesh.ARRAY_NORMAL]=PackedVector3Array([Vector3.BACK,Vector3.BACK,Vector3.BACK])
	arrays[Mesh.ARRAY_TEX_UV]=PackedVector2Array([Vector2.ZERO,Vector2.UP,Vector2.RIGHT])
	arrays[Mesh.ARRAY_COLOR]=PackedColorArray([Color.WHITE,Color.WHITE,Color.WHITE])
	arrays[Mesh.ARRAY_INDEX]=PackedInt32Array([0,1,2])
	part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var batch:=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.mesh=part
	batch.instance_count=1
	batch.set_instance_transform(0,Transform3D.IDENTITY)
	var node:=MultiMeshInstance3D.new()
	node.multimesh=batch
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://terrain/rooms/decor/jar.gdshader")
	mat.set_shader_parameter("opacity",.4)
	node.material_override=mat
	view.add_child(node)
	_prepare_room(view,arrays)
	RenderingServer.frame_post_draw.connect(view.queue_free,CONNECT_ONE_SHOT)

# Exercise the actual room and furniture shaders without opening a
# district, decoding its props or touching any live world geometry.
static func _prepare_room(view: SubViewport, arrays: Array) -> void:
	var sun:=DirectionalLight3D.new()
	sun.shadow_enabled=true
	view.add_child(sun)
	var door:=MeshInstance3D.new()
	door.mesh=BoxMesh.new()
	door.material_override=StandardMaterial3D.new()
	door.position=Vector3(.5,0.,-4.)
	view.add_child(door)
	var curtain:=MeshInstance3D.new()
	curtain.mesh=preload("res://town/furnish.gd").new()._cloth("ffffff")
	curtain.position=Vector3(0.,.5,-3.)
	view.add_child(curtain)
	var room:=MultiMesh.new()
	room.transform_format=MultiMesh.TRANSFORM_3D
	room.use_colors=true
	room.use_custom_data=true
	room.mesh=BoxMesh.new()
	room.instance_count=1
	room.set_instance_transform(0,Transform3D(Basis.IDENTITY, Vector3(0,0,-3)))
	var walls:=MultiMeshInstance3D.new()
	walls.multimesh=room
	var plaster:=ShaderMaterial.new()
	plaster.shader=preload("res://town/interior.gdshader")
	walls.material_override=plaster
	view.add_child(walls)
	var paints:=preload("res://town/furnish.gdshader")
	var clear:=Shader.new()
	clear.code="#define TRANSLUCENT\n"+paints.code
	var tex:=Image.create(3,1,false,Image.FORMAT_RGBAF)
	tex.fill(Color(1.,1.,1.,1.))
	tex.set_pixel(1,0,Color(-1.,0.,0.,0.))
	var table:=ImageTexture.create_from_image(tex)
	var prints:=Texture2DArray.new()
	prints.create_from_images([tex])
	arrays[Mesh.ARRAY_COLOR]=null
	arrays[Mesh.ARRAY_TEX_UV2]=PackedVector2Array([Vector2.ZERO,Vector2.ZERO,Vector2.ZERO])
	var panel:=PackedFloat32Array()
	panel.resize(12)
	for shader in [paints,clear]:
		var material:=ShaderMaterial.new()
		material.shader=shader
		material.set_shader_parameter("pbr",table)
		material.set_shader_parameter("prints",prints)
		for flags in [0, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT]:
			var sample:=MeshInstance3D.new()
			var triangle:=ArrayMesh.new()
			arrays[Mesh.ARRAY_CUSTOM0]=panel if flags else null
			triangle.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},flags)
			sample.mesh=triangle
			sample.material_override=material
			view.add_child(sample)
