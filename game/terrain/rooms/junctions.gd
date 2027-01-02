extends RefCounted
## Local millwork. All dimensions in house space. The same solids feed the
## room's MultiMesh and physics, including the returns of the spiral stairs.
const FOLDS := {
	"kasa":["272","274","296","298","318","325"],
	"onsen":["17361","17362","17363","17364","17365","17367","17368","226","227","228","229","231","232","233","234","235","236","237","238","239","240","241","242","243","244","245","246","247","248","249","250","251","253","254","255","256"],
	"star":["10348","18280","18292","18293","18302","18347","19748","19886","19984","19993","20012","20016","7296","7298"],
}
const TOWERS := {"13439":3.5,"13455":3.,"2498":3.5,"2508":4.5,"13454":3.5,"2495":3.,"2501":3.5,"2505":3.5,"2511":5.}
# Door centre x, dressed width, inner and outer edges along +Z, finished top.
# High risers stay outside the leaf sweep. Doors start at +31 mm.
const LIPS := {
	"cloud/2224":[-.37,1.1,-.16,.06,.017],
	"coast/19169":[-.02,1.,-.16,.06,.029],
	"coast/19175":[-.02,1.,-.03,.28,.151],
	"coast/19209":[1.6,1.,-.16,.06,.029],
	"fogport/4304":[-2.57,1.1,-.23,.06,.029],
	"fogport/19350":[1.59,1.1,-.19,.19,.029],
	"fogport/19400":[0.,1.1,-.19,.19,.029],
	"leaf/442":[-.04,1.05,-.16,.06,.017],
	"oldcity/17989":[1.08,1.24,-.16,.06,.017],
	"oldcity/5454":[1.25,1.24,-.16,.06,.029],
	"oldcity/5495":[-.11,1.24,-.03,.26,.117],
	"oldcity/8922":[-1.56,1.24,-.03,.28,.135],
	"outland/13207":[0.,1.,-.05,.32,-.026],
	"snow/13348":[.96,1.04,-.39,-.19,.017],
	"snow/2":[-1.44,1.04,-.39,-.19,.017],
	"snow/2521":[-1.96,1.04,-.39,-.19,.017],
	"snow/2556":[-1.24,1.04,-.39,-.19,.017],
	"snow/8121":[-1.53,1.04,-.03,.29,.157],
	"snow/8142":[1.97,1.04,-.39,-.19,.017],
	"snow/9":[-.98,1.04,-.39,-.19,.017],
	"outland/13434":[-2.28,2.46,2.228,2.65,-.178],
	"outland/16659":[-2.29,1.29,2.345,2.718,-.181],
	"star/18363":[-1.97,1.5,-.08,.245,.15],
	"star/18384":[-1.13,1.5,-.08,.245,.15],
	"star/4186":[1.46,1.,-.07,.25,.16],
}

static func _lip(house: Node3D, lip: Array):
	var top:float = lip[4]
	var size:float = maxf(.195,top+.089)
	var mesh:=BoxMesh.new()
	mesh.size=Vector3(lip[1],size,lip[3]-lip[2])
	var node:=MeshInstance3D.new()
	node.mesh=mesh
	var material:=StandardMaterial3D.new()
	material.albedo_color=Color("796d5d")
	material.roughness=.9
	node.material_override=material
	node.position=Vector3(lip[0],top-size*.5,(lip[2]+lip[3])*.5)
	house.add_child(node)
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	var shape:=CollisionShape3D.new()
	var volume:=BoxShape3D.new()
	volume.size=mesh.size
	shape.shape=volume
	body.add_child(shape)
	node.add_child(body)

static func _turn(rows: PackedFloat32Array, solids: Array, depth: float, axis: Vector3):
	# Match the two opposed chords across the pole and key the landing
	# into the squared west edge of the cut-out, at x = -.30.
	for k in range(0,rows.size()-20,20):
		if absf(rows[k+5]-.07)>.0001 or absf(rows[k+3]+.088397)>.0001:continue
		if absf(rows[k+11]+depth+.615167)>.0001 or absf(rows[k+23]-.586599)>.0001:continue
		var a:=Vector2(rows[k+3]+rows[k],rows[k+11]+rows[k+8])
		var b:=Vector2(rows[k+23],rows[k+31])
		var c:=Vector2(.587275,-depth+.041148)
		var d:=Vector2(-.239373,-depth+.342898)
		var left:=Vector2(-.303,a.y)
		var right:=Vector2(-.303,d.y)
		preload("res://terrain/rooms/spiral_landing.gd")._bridge(rows,solids,k,[
			[a,d,c],[a,c,b],[left,right,d],[left,d,a]],atan2(axis.z,axis.x))


# The observatory and the wall tower both have an east opening. Join
# the end of each spiral to the square floor cut and the starting chord.
static func _east_return(rows: PackedFloat32Array, solids: Array, pole: Vector2, axis: Vector3):
	var landing:=preload("res://terrain/rooms/spiral_landing.gd")
	# The two flights wind by 5.6 radians from .35 rad, in 17 or 18 treads.
	# Match the two contact points against the actual tessellation.
	var c:=pole+Vector2.RIGHT.rotated(-.35)*.12
	var d:=pole+Vector2.RIGHT.rotated(-.35)
	var a:=pole+Vector2.RIGHT.rotated(-5.95)
	var b:=pole+Vector2.RIGHT.rotated(-5.95)*.12
	var edge_a:=Vector2(pole.x+1.002,a.y)
	var edge_d:=Vector2(pole.x+1.002,d.y)
	for k in range(0,rows.size()-20,20):
		if absf(rows[k+5]-.07)>.0001 or absf(rows[k+7]-rows[k+27])>.0001:continue
		var end:=landing._corners(rows,k/20)
		if end.size()!=4:continue
		if not end.any(func(t):return t.distance_squared_to(a)<1.e-8):continue
		if not end.any(func(t):return t.distance_squared_to(b)<1.e-8):continue
		landing._bridge(rows,solids,k,[[a,d,c],[a,c,b],[edge_a,edge_d,d],[edge_a,d,a]],atan2(axis.z,axis.x))

static func _fold(rows: PackedFloat32Array, star: bool):
	for k in range(0,rows.size(),20):
		if absf(rows[k+12]-.59608)>.001 or absf(rows[k+13]-.40392)>.001:continue
		if rows[k+5]<.18 or rows[k+5]>.21:continue
		var a:=Vector2(rows[k],rows[k+8])
		var b:=Vector2(rows[k+2],rows[k+10])
		# Close the 5 mm joint at the half-landing. The star flights
		# finish 2 mm short of their header, with the tread flush on top.
		if star:
			if absf(a.length()-1.06)>.001 or b.length()>.3:continue
			b=b.normalized()*(b.length()+.006)
		else:
			if absf(a.length()-.28)>.001 or absf(b.length()-1.05)>.001:continue
			a=a.normalized()*.296
		rows[k]=a.x
		rows[k+8]=a.y
		rows[k+2]=b.x
		rows[k+10]=b.y

static func fit(area: String, id: String, kind: int, rows: PackedFloat32Array, solids: Array, house: Node3D) -> int:
	if kind==0:
		var address:=area+"/"+id
		if LIPS.has(address):_lip(house,LIPS[address])
		if address=="outland/13434":
			# Diagonal boarding cut at the lifeboat station.
			_lip(house,[-2.28,2.46,2.65,2.98,-.35])
			_lip(house,[-2.28,2.46,2.98,3.31,-.525])
		if address=="outland/16659":
			# Finish the left-hand end of the existing two stone steps.
			_lip(house,[-2.29,1.29,2.718,3.04,-.35])
		# In the two factory offices the middle landing runs only along
		# the descending half of the shaft. Carry it to the opposite wall
		# under the foot of the next flight. The ground-floor passage
		# retains 2.90 m headroom. Use the same solid as the old landing.
		if address=="outland/13318" and rows.size()==1872*20:
			var k:=630*20
			if absf(rows[k+11]+14.025)<.002 and absf(rows[k+8]-1.25)<.002:
				rows[k+11]-=.675
				rows[k+8]+=1.35
		elif address=="outland/13319" and rows.size()==1111*20:
			var k:=395*20
			if absf(rows[k+3]+12.775)<.002 and absf(rows[k]-1.25)<.002:
				rows[k+3]-=.675
				rows[k]+=1.35
		if FOLDS.has(area) and id in FOLDS[area]:_fold(rows,area=="star")
	elif kind==2 and area=="leaf" and id in ["13101","17847","17881"]:
		var axis:=house.global_basis.x
		preload("res://terrain/rooms/spiral_landing.gd")._return(rows,solids,[0,32,3.2,-4.9 if id=="13101" else -5.0],false,atan2(axis.z,axis.x))
	elif kind==2 and area=="outland" and id in ["2515","13106"]:
		var pole:=Vector2(-6.9,-9.) if id=="2515" else Vector2(-1.95,-4.)
		_east_return(rows,solids,pole,house.global_basis.x)
	elif kind==2 and area=="outland" and TOWERS.has(id):
		_turn(rows,solids,TOWERS[id],house.global_basis.x)
	return rows.size()/20

# The cut produced a 31 mm tall sliver of the original door under the
# moving panel. Pack just those remnants down into the new stone sill. Mesh
# and collision continue to use the same faces. No facade vertices move.
static func sill_5454(geometry: Array):
	var xyz:PackedVector3Array = geometry[0].to_vector3_array()
	if xyz.size()!=352*3:return
	var across:=Vector3(.9793,0.,.2022)
	var outward:=across.cross(Vector3.UP)
	var pivot:=Vector3(10092.0141,72.6,10366.4528)
	for k in range(282*3,338*3):
		var d:=xyz[k]-pivot
		if d.y<=.0 or d.y>.0312 or absf(d.dot(across))>.621:continue
		if absf(d.dot(outward)+.105)>.033:continue
		xyz[k].y-=d.y*.29
	geometry[0]=xyz.to_byte_array()
