extends SceneTree
func _init():
	for k in JSON.parse_string(FileAccess.get_file_as_string("/tmp/k/out/leaflist.json")):
		var f=FileAccess.get_file_as_bytes("/tmp/k/out/leaf_%s.bin"%k).to_float32_array();var n=f.size()/12
		var V=PackedVector3Array();var N=PackedVector3Array();var C=PackedColorArray();var U=PackedVector2Array();var K=PackedFloat32Array();var I=PackedInt32Array()
		V.resize(n*4);N.resize(n*4);C.resize(n*4);U.resize(n*4);K.resize(n*16);I.resize(n*6);var cs=[Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)];var bb:=AABB(Vector3(f[0],f[1],f[2]),Vector3.ZERO)
		for i in n:
			var o=i*12;var p=Vector3(f[o],f[o+1],f[o+2]);bb=bb.expand(p);var s=f[o+9]
			for q in 4:
				var j=i*4+q;V[j]=p;N[j]=Vector3(f[o+3],f[o+4],f[o+5]).normalized();C[j]=Color(f[o+6],f[o+7],f[o+8],f[o+11]);U[j]=Vector2(.5+cs[q].x*.5,.5-cs[q].y*.5);K[j*4]=cs[q].x*s;K[j*4+1]=cs[q].y*s;K[j*4+3]=f[o+10]
			for q in 6:I[i*6+q]=i*4+[0,2,1,0,3,2][q]
		var A=[];A.resize(Mesh.ARRAY_MAX);A[0]=V;A[1]=N;A[3]=C;A[4]=U;A[Mesh.ARRAY_CUSTOM0]=K;A[Mesh.ARRAY_INDEX]=I
		var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,A,[],{},Mesh.ARRAY_CUSTOM_RGBA_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT);m.custom_aabb=bb.grow(.5)
		print(k," ",n," ",ResourceSaver.save(m,"res://leaf_clock/model/leaves_%s.res"%k,ResourceSaver.FLAG_COMPRESS))
	quit()
