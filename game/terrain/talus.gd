extends MultiMeshInstance3D
# Clipped low-poly stone, built once for every size class.
static func stone() -> ArrayMesh:
	var points=PackedVector3Array()
	var tris=PackedInt32Array()
	for level in 3:
		for j in 6:
			var angle=(float(j)+[0.,.18,.48][level])*PI/3.
			var radius=[.68,1.,.66][level]*(.93+.105*sin(j*19.46+level))
			var y=[-.8,.035,.73][level]+.148*cos(j*7.3+level)
			points.append(Vector3(radius*cos(angle),y,radius*sin(angle)))
			if level<2:
				var a=level*6+j
				var b=level*6+(j+1)%6
				tris.append_array(PackedInt32Array([a,b,a+6,b,b+6,a+6]))
	for j in range(1,5):
		tris.append_array(PackedInt32Array([12,12+j,13+j,0,j+1,j]))
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=points
	arrays[Mesh.ARRAY_INDEX]=tris
	var rock=ArrayMesh.new()
	rock.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return rock

# Attached shelves share a tilt. Their lower rings extend under the
# parent to avoid gaps between blocks when viewed just above the sea.
static func ledge() -> ArrayMesh:
	var v=PackedVector3Array()
	var ix=PackedInt32Array()
	for piece in [[0.,0.,1.,1.],[-.78,.33,.68,.73],[.62,-.56,.59,.53]]:
		var first=v.size()
		for tier in 4:
			for j in 8:
				var a=(j+.075*sin(tier+2.*j))*PI*.25
				var r=piece[2]*[.89,1.,.94,.63][tier]*(.94+.14*sin(7.9*j+piece[0]))
				var top=piece[3]*[-1.68,.18,.78,.94][tier]
				var y=top+.11*cos(a*2.+.61*tier)+.16*r*cos(a)
				v.append(Vector3(piece[0]+r*cos(a)+top*.22,y,piece[1]+r*sin(a)))
				if tier<3:
					var i=first+tier*8+j
					var k=first+tier*8+(j+1)%8
					ix.append_array(PackedInt32Array([i,k,i+8,k,k+8,i+8]))
		for j in range(1,7):
			ix.append_array(PackedInt32Array([first+24,first+24+j,first+25+j,first,first+j+1,first+j]))
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=v
	arrays[Mesh.ARRAY_INDEX]=ix
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

func configure(terrain,rock,width:int,step:float,radius:float):
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://terrain/talus.gdshader")
	for param in ["canyon_map","shape_map","pigment","ground","coast","banks","minerals","zones","runoff"]:
		mat.set_shader_parameter(param,terrain.get_shader_parameter(param))
	mat.set_shader_parameter("radius",radius)
	mat.set_shader_parameter("cell",step)
	mat.set_shader_parameter("span",step*width)
	var pool=MultiMesh.new()
	pool.transform_format=MultiMesh.TRANSFORM_3D
	pool.use_custom_data=true
	pool.mesh=rock
	pool.instance_count=width*width
	var half=int(width/2.)
	for j in width:
		for i in width:
			var k=j*width+i
			pool.set_instance_transform(k,Transform3D.IDENTITY)
			pool.set_instance_custom_data(k,Color(i-half,j-half,0.,1.))
	multimesh=pool
	custom_aabb=AABB(Vector3(-10,-130,-10),Vector3(28028,1180,17624))
	material_override=mat
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
