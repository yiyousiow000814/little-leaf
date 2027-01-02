extends RefCounted
## Daytime workshop court. Partition by surface so the grass never blocks walking.
static func mount(parent):
	var f=FileAccess.open("res://terrain/places/snow_court.bin",FileAccess.READ)
	var count=f.get_32()
	var size=f.get_32()
	var data=f.get_buffer(f.get_length()-8).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	var groups={}
	var cursor=0
	for i in count:
		var key=data.decode_u32(cursor)
		var n=data.decode_u32(cursor+4)
		var indices=data.decode_u32(cursor+8)
		cursor+=12
		var g=groups.get_or_add(key,[PackedVector3Array(),PackedVector3Array(),PackedColorArray(),PackedInt32Array()])
		var base=g[0].size()
		var vals=data.slice(cursor,cursor+n*36).to_vector3_array()
		cursor+=n*36
		for j in n:
			g[0].append(vals[3*j])
			g[1].append(vals[3*j+1])
			var c=vals[3*j+2]
			g[2].append(Color(c.x,c.y,c.z) if key==4 else Color(c.x,c.y,c.z).srgb_to_linear())
		for id in data.slice(cursor,cursor+indices*4).to_int32_array():g[3].append(base+id)
		cursor+=indices*4
	for key in groups:
		var g=groups[key]
		var arr=[]
		arr.resize(Mesh.ARRAY_MAX)
		arr[0]=g[0]
		arr[1]=g[1]
		arr[Mesh.ARRAY_COLOR]=g[2]
		arr[Mesh.ARRAY_INDEX]=g[3]
		var m=MeshInstance3D.new()
		m.mesh=ArrayMesh.new()
		m.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
		var mat=StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo=true
		mat.vertex_color_is_srgb=false
		var scale=.25 if key==2 else (.28 if key==0 else .31)
		mat.albedo_color=Color(scale,scale,scale).linear_to_srgb()
		mat.metallic_specular=.03
		mat.roughness=.48 if key==3 else .9
		mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		m.material_override=parent.get_parent().materials[parent.get_parent().shop_start+6] if key==4 else mat
		parent.add_child(m)
		if key==2:continue
		var body=StaticBody3D.new()
		body.collision_layer=8
		body.collision_mask=0
		var shape=CollisionShape3D.new()
		shape.shape=m.mesh.create_trimesh_shape()
		shape.shape.backface_collision=true
		body.add_child(shape)
		m.add_child(body)

# Cut only the retired installation. Traffic packets also contain the lamps
# of the opposite street, so apply this after the recorded vehicle edits.
static func retire(source:String,key:int,geo:Array):
	if source.ends_with("yards00.bin") and key==14691:
		var flowers=geo[0].to_vector3_array()
		for j in range(376*3,506*3):flowers[j]+=Vector3(-2.72,0,-.35)
		geo[0]=flowers.to_byte_array()
	var traffic=source.ends_with("town_traffic00.bin") and key==105169
	var fixtures=source.ends_with("fixtures00.bin") and key in [133248,228837,268506]
	var kerb=source.ends_with("streets00.bin") and key==550178
	var paving=source.ends_with("streets00.bin") and key==846958
	var old_path=source.ends_with("streets00.bin") and key==710509
	if not (traffic or fixtures or paving or kerb or old_path):return
	var pts=geo[0].to_vector3_array()
	var spans=[]
	var start=-1
	for i in range(0,pts.size(),3):
		var a=(pts[i]+pts[i+1]+pts[i+2])/3.
		var in_yard=a.x>6739. and a.x<6799. and a.z>1176. and a.z<1203.+.36*(a.x-6740.)
		if kerb or paving:in_yard=a.x>=6735. and a.x<6800. and absf(a.z-1203.5-.36*(a.x-6740.))<3.75
		if in_yard and start<0:start=i
		if not in_yard and start>=0:
			spans.append([start,i])
			start=-1
	if start>=0:spans.append([start,pts.size()])
	for j in 3:
		var take=0
		var stride=16 if j==2 else 12
		var result=PackedByteArray()
		for pair in spans:
			result.append_array(geo[j].slice(take,pair[0]*stride))
			take=pair[1]*stride
		result.append_array(geo[j].slice(take))
		geo[j]=result
