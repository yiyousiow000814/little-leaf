extends RefCounted

const PAINT=preload("res://terrain/rooms/decor/paint.gdshader")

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
			node.set_meta("diagnostic_poses",pair[1].duplicate())
			node.material_override=paints[tag]
			if key.begins_with("台_") or key.begins_with("墙_"):group.get_node("/root/Quality").distance(node,"scenery",0.,12.)
			group.add_child(node)
