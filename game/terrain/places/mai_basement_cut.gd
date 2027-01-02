extends RefCounted
## Author #740 19612125, map answer 22:00. This quad alone receives
## min(original terrain,64.95). Keep the original one-metre lift untouched.
## The visible cap follows each original actual terrain triangle/LOD.
const PAGE := Vector2i(6915,8451)
const PATCH := Vector2i(7299,8643)
const ORIGIN := Vector2(7307.,8645.)
const CAP := 64.95
const MARKER := 17.
const AUTHOR := [Vector2(7307.29,8651.69),Vector2(7314.81,8645.40),Vector2(7317.78,8648.95),Vector2(7310.26,8655.24)]
const STRIDES := [1,2,4,6,8,12,24,48,96]
const TerrainData := preload("res://terrain/places/mai_batch2_terrain.gd")
var meshes:={}
static func quad_local()->PackedVector2Array:
	var q:=PackedVector2Array()
	for p in AUTHOR:q.append(p-ORIGIN)
	return q
static func inside(x:float,z:float)->bool:
	# The same native-world float32 coordinates and local subtraction
	# are used by land.gdshader to keep the author boundary consistent.
	if x<7307. or x>7318. or z<8645. or z>8656.:return false
	var v:=Vector2(x,z)-ORIGIN
	var q:=quad_local()
	for i in 4:
		var a:=q[i];var b:=q[(i+1)%4]
		if (b-a).cross(v-a)<0.:return false
	return true
static func cap_height(old:float,x:float,z:float)->float:
	return minf(old,CAP) if inside(x,z) else old
static func _grid_height(dem:Image,lift:Image,x:int,z:int)->float:
	return TerrainData.base_height(dem,x,z)+lift.get_pixel(x-PAGE.x,z-PAGE.y).r
static func _project(v:Vector3)->Vector2:
	return Vector2(v.x,v.z)
# Canonical endpoint order: adjacent source triangles calculate the same
# clipped shared edge intersection in the same floating-point order.
static func _cross_point(a:Vector3,b:Vector3,da:float,db:float)->Vector3:
	if a.x>b.x or (a.x==b.x and (a.z>b.z or (a.z==b.z and a.y>b.y))):
		return b.lerp(a,db/(db-da))
	return a.lerp(b,da/(da-db))

# Sutherland-Hodgman against one exact counterclockwise source edge.
static func _clip_edge(poly:Array[Vector3],a:Vector2,b:Vector2)->Array[Vector3]:
	var out:Array[Vector3]=[]
	if poly.is_empty():return out
	var previous:Vector3=poly.back()
	var before:float=(b-a).cross(_project(previous)-a)
	for point in poly:
		var now:float=(b-a).cross(_project(point)-a)
		if (before>=0.)!=(now>=0.):
			out.append(_cross_point(previous,point,before,now))
		if now>=0.:out.append(point)
		previous=point
		before=now
	return out
# Split the old linear triangle height at exactly the author altitude,
# so a previously lower terrain region is never raised.
static func _clip_height(poly:Array[Vector3],above:bool)->Array[Vector3]:
	var out:Array[Vector3]=[]
	if poly.is_empty():return out
	var previous:Vector3=poly.back()
	var before:float=(previous.y-CAP)*(1. if above else -1.)
	for point in poly:
		var now:float=(point.y-CAP)*(1. if above else -1.)
		if (before>=0.)!=(now>=0.):
			var cut:=_cross_point(previous,point,before,now)
			cut.y=CAP
			out.append(cut)
		if now>=0.:out.append(point)
		previous=point
		before=now
	return out
static func _append_fan(poly:Array[Vector3],out:PackedVector3Array,flat:bool):
	if poly.size()<3:return
	for i in range(1,poly.size()-1):
		var a:=poly[0];var b:=poly[i];var c:=poly[i+1]
		if absf((_project(b)-_project(a)).cross(_project(c)-_project(a)))<=1e-9:continue
		if flat:
			a.y=CAP;b.y=CAP;c.y=CAP
		out.append(a);out.append(b);out.append(c)
static func _cap_triangle(triangle:Array[Vector3],q:PackedVector2Array,out:PackedVector3Array):
	var p:=triangle
	for i in 4:
		p=_clip_edge(p,q[i],q[(i+1)%4])
		if p.size()<3:return
	# Exactly equal old vertices belong only once: a completely level
	# triangle at64.95 is preserved as its original single polygon.
	var low:=false;var high:=false
	for v in p:
		if v.y<CAP:low=true
		elif v.y>CAP:high=true
	if not high:
		_append_fan(p,out,false)
	elif not low:
		_append_fan(p,out,true)
	else:
		_append_fan(_clip_height(p,false),out,false)
		_append_fan(_clip_height(p,true),out,true)
func _make(dem:Image,lift:Image,stride:int)->ArrayMesh:
	var q:=quad_local()
	var points:=PackedVector3Array()
	# Tile and 96m patch origins both share this integer lattice at
	# these original strides. Never replace a neighboring patch mesh.
	var lx:=floori((7307.-PAGE.x)/stride)
	var hx:=floori((7318.-PAGE.x)/stride)
	var lz:=floori((8645.-PAGE.y)/stride)
	var hz:=floori((8656.-PAGE.y)/stride)
	for j in range(lz,hz+1):
		for i in range(lx,hx+1):
			var x:int=PAGE.x+i*stride;var z:int=PAGE.y+j*stride
			var a:=Vector3(x-ORIGIN.x,_grid_height(dem,lift,x,z),z-ORIGIN.y)
			var b:=Vector3(x+stride-ORIGIN.x,_grid_height(dem,lift,x+stride,z),z-ORIGIN.y)
			var c:=Vector3(x-ORIGIN.x,_grid_height(dem,lift,x,z+stride),z+stride-ORIGIN.y)
			var d:=Vector3(x+stride-ORIGIN.x,_grid_height(dem,lift,x+stride,z+stride),z+stride-ORIGIN.y)
			var one:Array[Vector3]=[a,b,c]
			var two:Array[Vector3]=[c,b,d]
			_cap_triangle(one,q,points);_cap_triangle(two,q,points)
	if points.is_empty():return null
	var area:=0.
	for i in range(0,points.size(),3):
		area+=absf((_project(points[i+1])-_project(points[i])).cross(_project(points[i+2])-_project(points[i])))*.5
	var expected:=0.
	for i in 4:expected+=q[i].cross(q[(i+1)%4])*.5
	if absf(area-expected)>.001:return null
	var marker:=PackedVector2Array()
	marker.resize(points.size());marker.fill(Vector2(0.,MARKER))
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=points;arrays[Mesh.ARRAY_TEX_UV]=marker
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh
func configure(origin:Vector2i,dem:Image,lift:Image)->bool:
	meshes.clear()
	if origin!=PAGE or lift==null or lift.get_size()!=Vector2i(769,769) or lift.get_format()!=Image.FORMAT_RF:return false
	for stride in STRIDES:
		var mesh:=_make(dem,lift,stride)
		if mesh==null:
			meshes.clear()
			return false
		meshes[stride]=mesh
	return true
func mesh(stride:int)->ArrayMesh:
	return meshes.get(stride)
func clear():
	meshes.clear()
