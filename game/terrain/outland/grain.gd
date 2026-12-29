extends RefCounted
## Retain the source scoop by its material island and original placement.
## Replace the 27-sided bin and straight cone, keeping the same 2.64 x 1.35 m envelope.
static func scoop(arrays:Array,key:String):
	var uv:PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
	var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var ix:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var top:Dictionary={}
	var base:Dictionary={}
	for i in uv.size():
		var p=uv[i].x
		top[p]=maxf(top.get(p,-INF),vertices[i].y)
		base[p]=minf(base.get(p,INF),vertices[i].y)
	var result:=PackedInt32Array()
	for i in range(0,ix.size(),3):
		var p=uv[ix[i]].x
		if base[p]>.46 and top[p]<1.2:
			result.append_array(ix.slice(i,i+3))
	assert(not result.is_empty())
	# The wooden paddle was buried in the old cone. Rest its blade on
	# the irregular slope with the handle propped above the seed.
	var bed:float={"A":.641,"B":.583,"C":.619}.get(key.substr(4,1),.62)
	var normals:PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
	for i in uv.size():
		var p=uv[i].x
		if base[p]>.46 and top[p]<1.2:
			var v=vertices[i]
			if v.z>.55:
				# Pitch the blade down-slope. Its heel receives the tenon.
				v.x=.67+(v.x-.67)*(.73 if v.z<.6 else 1.)
				v.y+=bed-.5-.59*(v.x-.67)-.58*(v.z-.67)
				var n=normals[i]
				normals[i]=Vector3(n.x+.59*n.y,n.y,n.z+.58*n.y).normalized()
			else:
				var t=(v.z+.13)/.65
				v+=Vector3(-.058*t,lerpf(.373,bed+.054-.52,t),.086*t)
			vertices[i]=v
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_INDEX]=result

const SEGMENTS=96
static func ring(tool:SurfaceTool,r:float,h:float,kind:int,phase:float):
	for i in SEGMENTS:
		var a=TAU*i/SEGMENTS
		var point=Vector3(sin(a)*r,h,cos(a)*r)
		if kind==2:
			var t=r/1.2
			var taper=1.-t
			point.x+=.098*taper
			point.z-=.074*taper
			var dunes=.065*sin(a*3.+phase)+.038*sin(a*5.-t*5.)+.012*cos(a*11.+phase)
			var divot=.11*exp(-point.distance_squared_to(Vector3(.67,.83,.35))*13.)
			point.y+=dunes*4.*t*taper-divot
		tool.set_uv(Vector2(kind,phase))
		tool.add_vertex(point)

static func build(mesh:ArrayMesh,key:String):
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://terrain/outland/grain.gdshader")
	var style:=key.substr(4,1)
	var phase:float={"A":.48,"B":1.97,"C":3.6}.get(style,.2)
	mat.set_shader_parameter("wheat",{"A":Vector3(.7157,.4233,.0976),"B":Vector3(.6867,.3916,.0802)}.get(style,Vector3(.768,.497,.15)))
	tool.set_material(mat)
	var rows=[
		[0,[[1.26,.0],[1.279,.02],[1.279,.405],[1.27,.423],[1.21,.423],[1.193,.411],[1.193,.36]]],
		[1,[[1.275,.074],[1.302,.08],[1.302,.12],[1.275,.126]]],
		[1,[[1.275,.302],[1.302,.308],[1.302,.348],[1.275,.354]]]]
	var mound=[]
	for k in range(25):
		var t=1.-k/24.
		mound.append([1.206*t,.394+.955*(1.-pow(t,1.28))])
	rows.append([2,mound])
	var start=0
	for part in rows:
		for p in part[1]:
			ring(tool,p[0],p[1],part[0],phase)
		for j in part[1].size()-1:
			for i in SEGMENTS:
				var a=start+i
				var b=start+(i+1)%SEGMENTS
				for v in [a,a+SEGMENTS,b,b,a+SEGMENTS,b+SEGMENTS]:
					tool.add_index(v)
			start+=SEGMENTS
		start+=SEGMENTS
	tool.generate_normals()
	tool.commit(mesh)
