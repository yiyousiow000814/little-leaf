extends RefCounted
## Only the existing winter props in Kasa. These small caps have no separate
## collision and leave the original props, lamps and light pools in charge.
const Read=preload("res://terrain/places/lookout.gd")

const FILE="res://terrain/places/kasa_caps.bin"
# Only touched on the places read worker.
static var ranges:={}

static func trim(offset:int,raw:Array):
	if ranges.is_empty():
		var input:=FileAccess.open(FILE,FileAccess.READ)
		ranges=JSON.parse_string(Read.block(input).get_string_from_utf8())
	var keep:Array=ranges.get(str(offset),[])
	if keep.is_empty() or raw[0].size()!=int(keep[0])*36:return
	for i in 3:
		var stride:=48 if i==2 else 36
		var buf:=PackedByteArray()
		for j in range(1,keep.size(),2):
			buf.append_array(raw[i].slice(int(keep[j])*stride,int(keep[j+1])*stride))
		raw[i]=buf

static func mount(root:Node3D):
	var stream:=FileAccess.open(FILE,FileAccess.READ)
	Read.block(stream)
	var quality=root.get_node("/root/Quality")
	var material:=StandardMaterial3D.new()
	material.albedo_color=Color("ced9e9")
	material.roughness=.97
	material.metallic_specular=.08
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	while stream.get_position()<stream.get_length():
		var cell:=Vector3(stream.get_16(),0.,stream.get_16())
		var mesh:=ArrayMesh.new()
		var a:=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=Read.block(stream).to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=Read.block(stream).to_vector3_array()
		a[Mesh.ARRAY_INDEX]=Read.block(stream).to_int32_array()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		var node:=MeshInstance3D.new()
		node.name="SnowCap%d_%d"%[cell.x,cell.z]
		node.position=cell
		node.mesh=mesh
		node.material_override=material
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(node)
		quality.distance(node,"scenery",0.,121.,8.)
