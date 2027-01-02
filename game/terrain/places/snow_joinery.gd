extends RefCounted
## Snow chalet 8138. Complete the two very thin silhouettes at its entry.
## Work in the original stream frame before the door bank splits the leaf.
## Keep them local to the corner and fence instead of the world origin 11 km away.

var verts := PackedVector3Array()
var normals := PackedVector3Array()
var tint := PackedColorArray()

func _face(points: Array, facing: Vector3, col: Color):
	var normal: Vector3 = (points[2]-points[0]).cross(points[1]-points[0]).normalized()
	if normal.dot(facing)<0.:
		points=points.duplicate()
		points.reverse()
		normal = -normal
	for i in range(2,points.size()):
		for p in [points[0],points[i-1],points[i]]:
			verts.append(p)
			normals.append(normal)
			tint.append(col)

# Fold the flat boards back on all exposed edges. The reverse-facing
# surface is set back from the original, never superimposed on it.
func _thicken(perimeter: Array, normal: Vector3, depth: float, col: Color):
	var back := []
	var center := Vector3.ZERO
	for p in perimeter:
		back.append(p-normal*depth)
		center+=p
	center/=float(perimeter.size())
	_face(back,-normal,col)
	for i in perimeter.size():
		var j := (i+1)%perimeter.size()
		_face([perimeter[i],perimeter[j],back[j],back[i]],perimeter[i]+perimeter[j]-2.*center,col)

func _fence(v: PackedVector3Array,n: PackedVector3Array,c: PackedColorArray):
	# Two rails and a diagonal brace. The nine pointed pickets sit
	# 12 mm behind the rails, the brace another 18 mm in front.
	if absf(v[8910*3].distance_to(v[8910*3+1])-1.7728)>.004:return
	for tr in [8910,8912,8914]:
		var k:int=tr*3
		_thicken([v[k],v[k+1],v[k+2],v[k+5]],n[k],.014 if tr<8914 else .019,c[k])
	for tr in range(8916,8943,3):
		var k:=tr*3
		_thicken([v[k],v[k+1],v[k+2],v[k+8],v[k+5]],n[k],.024,c[k])

func _corner(v: PackedVector3Array,n: PackedVector3Array,c: PackedColorArray):
	if v[204*3]!=v[1490*3+2]:return
	var origin:=v[204*3]
	var side:=n[204*3]
	var front:=n[1490*3]
	if absf(side.dot(front))>.004 or absf(origin.distance_to(v[1490*3])-.198)>.004:return
	# The two wall planes ended in a knife edge. A timber corner cap
	# returns to both walls and covers the projecting sill and head.
	var section := [
		origin-front*.11-side*.01,origin-front*.11+side*.032]
	# Ease the exposed arris. Inside radius of the cap stays square.
	for j in 4:
		var theta := j*PI/6.
		section.append(origin+side*(.014+.018*cos(theta))+front*(.014+.018*sin(theta)))
	section.append_array([origin+front*.032-side*.11,origin-side*.11-front*.01])
	var lift:=Vector3.UP*3.32
	var top:=[]
	var col:=c[1494*3]
	for i in section.size():
		var a:Vector3=section[i]
		var b:Vector3=section[(i+1)%section.size()]
		top.append(a+lift)
		_face([a,b,b+lift,a+lift],(a-origin)+(b-origin)+(front+side)*.074,col)
	_face(top,Vector3.UP,col)
	_face(section,Vector3.DOWN,col)

func append(offset: int, raw: Array, mat: int, meshes: Array):
	var v:PackedVector3Array=raw[0].to_vector3_array()
	var n:PackedVector3Array=raw[1].to_vector3_array()
	var c:PackedColorArray=raw[2].to_color_array()
	var corner:=offset==6447301
	if v.size()!=(1614 if corner else 9468)*3:return
	var origin:=v[(204 if corner else 8910)*3]
	if corner:
		for j in [204*3,1490*3,1490*3+2]:v[j]-=origin
		_corner(v,n,c)
	else:
		for j in range(8910*3,8943*3):v[j]-=origin
		_fence(v,n,c)
	if verts.is_empty():return
	var data:=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=verts
	data[Mesh.ARRAY_NORMAL]=normals
	data[Mesh.ARRAY_COLOR]=tint
	# The three-item queue format belongs to doors. A fourth field
	# gives this fixed mesh its local anchor within the same streamed tile.
	meshes.append([data,mat,null,origin])

# 8138 Walls, porch bench. The two end supports originally reached
# the upper face of the seat. Tenon them 12 mm into the 128 mm slab.
static func bench(raw:Array):
	var vertices:PackedVector3Array=raw[0].to_vector3_array()
	if vertices.size()!=249*3:return
	var seat=vertices[197*3].y
	var bottom=vertices[195*3].y
	if absf(seat-bottom-.128)>.001:return
	for i in range(207*3,231*3):
		if absf(vertices[i].y-seat)<.001:vertices[i].y=bottom+.012
	raw[0]=vertices.to_byte_array()
