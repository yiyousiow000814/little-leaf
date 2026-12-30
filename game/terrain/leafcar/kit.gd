extends RefCounted
## Combine detailed pieces in car space, with one indexed surface per pivot.
var data:={}
var joints:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/leafcar/source/车.json"))["件"]
var shades:={}
var unit:=BoxMesh.new().get_mesh_arrays()

func pivot(part:String)->Vector3:
	var a:Array=joints[part.replace("钳_","轮_")]["轴心"]
	return Vector3(a[0],a[1],a[2])

func surface(part:String)->SurfaceTool:
	if not data.has(part):
		var st:=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		data[part]=st
	return data[part]

func smooth(part:String,a:Vector3,b:Vector3,c:Vector3,na:Vector3,nb:Vector3,nc:Vector3,hex:String,material:int=1,lamp:int=0):
	var st:=surface(part)
	var offset:=pivot(part)
	if not shades.has(hex):shades[hex]=Color(hex).srgb_to_linear()
	st.set_color(shades[hex])
	st.set_uv(Vector2(material,lamp))
	st.set_normal(na)
	st.add_vertex(a-offset)
	st.set_normal(nb)
	st.add_vertex(b-offset)
	st.set_normal(nc)
	st.add_vertex(c-offset)

func tri(part:String,a:Vector3,b:Vector3,c:Vector3,hex:String,material:int=1,lamp:int=0):
	var n:=(c-a).cross(b-a)
	if n.length_squared()<1.e-22:return
	n=n.normalized()
	smooth(part,a,b,c,n,n,n,hex,material,lamp)

func box(part:String,center:Vector3,size:Vector3,hex:String,material:int=1,rotation:Basis=Basis.IDENTITY,lamp:int=0):
	var pts:PackedVector3Array=unit[Mesh.ARRAY_VERTEX]
	var ids:PackedInt32Array=unit[Mesh.ARRAY_INDEX]
	for j in range(0,ids.size(),3):
		tri(part,center+rotation*(pts[ids[j]]*size),center+rotation*(pts[ids[j+1]]*size),center+rotation*(pts[ids[j+2]]*size),hex,material,lamp)

func rod(part:String,a:Vector3,b:Vector3,radius:float,hex:String,material:int=1,sides:int=8,lamp:int=0):
	if a.distance_squared_to(b)<1.e-12:return
	var axis:=(b-a).normalized()
	var u:=axis.cross(Vector3.UP if absf(axis.y)<.95 else Vector3.RIGHT).normalized()
	var v:=axis.cross(u)
	var prev:=u
	for i in range(1,sides+1):
		var t:=TAU*i/sides
		var nxt:=u*cos(t)+v*sin(t) if i<sides else u
		var p:=prev*radius
		var q:=nxt*radius
		smooth(part,a+p,b+p,b+q,prev,prev,nxt,hex,material,lamp)
		smooth(part,a+p,b+q,a+q,prev,nxt,nxt,hex,material,lamp)
		tri(part,a,a+p,a+q,hex,material,lamp)
		tri(part,b,b+q,b+p,hex,material,lamp)
		prev=nxt
