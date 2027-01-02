extends RefCounted

# Each front and rear hinge seen from outside: -1 right, +1 left.
# The kitchen hearth at 11094 and rear table at 11099 require outward opening.
const HAND = {
	"11091":[-1,1], "11092":[1,-1], "11093":[1,1],
	"11094":[-1,-1], "11095":[1,1], "11096":[-1,-1],
	"11097":[1,-1], "11098":[-1,1], "11099":[1,-1]
}
# Only the first row of Luoyu homes, in street order. Values are hinge side,
# opening face, finish variant. Reverse 12312 around the inner step.
const LUOYU = {
	"12309":[1,1,14], "12310":[-1,1,15], "12311":[1,1,16], "12312":[-1,-1,17],
	"12313":[-1,1,15], "12314":[1,1,14], "12315":[1,1,14], "12316":[1,1,14]
}
# Bridge village, road 21. Paint is specified per house in the map.
const QIAOTOU = {
	"11735":[1,1,"8a9c6c"], "11736":[1,1,"8a9c6c"],
	"11737":[1,1,"8a9c6c"], "11738":[1,1,"8a9c6c"],
	"11739":[1,1,"8a9c6c"], "11740":[-1,1,"7a5340"],
	"11741":[1,1,"3f6b58"], "11742":[-1,1,"8a9c6c"],
	"11743":[-1,1,"8a9c6c"], "11744":[-1,1,"8a9c6c"]
}
# Indexed in the authored partition order, annex last. Bit 1 swaps the jamb,
# bit 0 selects the other face of the wall (hinge and opening arc together).
const INDOOR = {
	"11735":[2,0,3,0,0,3], "11736":[2,1,3,3],
	"11737":[0,0,3,1,2,3,2,0,1,2], "11738":[3,3,1],
	"11739":[2,2,3,3], "11740":[0,2,0], "11741":[0,2,0],
	"11742":[0,3,1,3,0,1,2], "11743":[0,0,0], "11744":[3,3,3],
	"12309":[2,0,2,0], "12310":[3,3,1,3], "12311":[2,0,3,0],
	"12312":[2,2,0], "12313":[0,2,2,2], "12314":[0,0,1,3],
	"12315":[3,1,2], "12316":[0,0,0,0],
	"11091":[0,0,2,0,0], "11092":[0,3,2,0], "11093":[0,2,0,0,0],
	"11094":[0,2,0], "11095":[0,2,2], "11096":[0,2,0,0],
	"11097":[0,0,2,0,0], "11098":[0,2,0], "11099":[3,0,3,0]
}
# The generator only supplied animated leaves for partitions. Additional
# designed openings in full-width end walls connect annexes (not open arches).
const ANNEX = {
	"11738":[0.07,0,-6.7,0,0.95,2.15,0], "11740":[-3.6,0,-1.61,1,0.95,2.15,0],
	"11741":[-3.4,0,-7.12,1,0.95,2.15,0], "11742":[-3.85,0,-8.80,1,0.95,2.15,0],
	"11743":[-2.9,0,-3.56,1,0.95,2.15,0],
	"12310":[-4.1,0,-5.72,1,0.95,2.15,0], "12311":[-2.16,0,-6.3,0,0.95,2.15,0],
	"12315":[-4.9,0,-4.97,1,0.95,2.15,0],
	"11091":[3.65,0,-4.61,1,0.95,2.15,0], "11092":[-3.35,0,-6.30,0,0.95,2.15,0],
	"11093":[-4.90,0,-7.75,1,0.95,2.15,0], "11094":[-2.55,0,-3.71,1,0.95,2.15,0],
	"11095":[-3.45,0,-6.17,1,0.95,2.15,0], "11097":[4.85,0,-7.61,1,0.95,2.15,0],
	"11098":[-3.10,0,-2.81,1,0.95,2.15,0], "11099":[2.25,0,-5.30,0,0.95,2.15,0]
}
const HOUSE_DETAIL=preload("res://terrain/stream_quality.gd").HOUSE_DETAIL
const WOOD="res://town/station/textures/wood.png"
static var bridge_casing:ArrayMesh
static var finishes:={}
static var parts:Array[Mesh]=[]

static func warm():
	if not parts.is_empty():return
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://terrain/entries/crafted/door.gdshader")
	if ResourceLoader.exists(WOOD):
		mat.set_shader_parameter("wood",load(WOOD))
	else:
		var im:=Image.load_from_file(WOOD)
		im.generate_mipmaps()
		mat.set_shader_parameter("wood",ImageTexture.create_from_image(im))
	read_parts("res://terrain/entries/crafted/parts.bin",13,mat)

static func read_parts(path:String,count:int,mat:Material):
	var file:=FileAccess.open(path,FileAccess.READ)
	for i in count:
		var n:=file.get_32()
		var indices:=file.get_32()
		var a:=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=file.get_buffer(n*12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=file.get_buffer(n*12).to_vector3_array()
		a[Mesh.ARRAY_TEX_UV]=file.get_buffer(n*8).to_vector2_array()
		a[Mesh.ARRAY_COLOR]=file.get_buffer(n*16).to_color_array()
		a[Mesh.ARRAY_INDEX]=file.get_buffer(indices*4).to_int32_array()
		var mesh:=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		mesh.surface_set_material(0,mat)
		parts.append(mesh)

static func put(parent:Node3D,index:int,at:Vector3)->MeshInstance3D:
	var n:=MeshInstance3D.new()
	n.mesh=parts[index]
	n.position=at
	parent.add_child(n)
	return n

static func luoyu_parts():
	if parts.size()==13:
		read_parts("res://terrain/entries/crafted/luoyu.bin",8,parts[0].surface_get_material(0))

# Only the narrow bridge-village stone reveals. The decorative moulding
# begins at 519 mm. Carry the hidden edges of the liners 7 mm under it.
static func stone_reveal()->ArrayMesh:
	if bridge_casing:return bridge_casing
	var a:=parts[13].surface_get_arrays(0)
	var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	for i in vertices.size():
		var p:=vertices[i]
		var x:=absf(p.x)
		if absf(x-.5045)<.00001 or (absf(x-.475)<.00001 and p.y>2.10):
			p.x=signf(p.x)*.526
			vertices[i]=p
	a[Mesh.ARRAY_VERTEX]=vertices
	bridge_casing=ArrayMesh.new()
	bridge_casing.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	bridge_casing.surface_set_material(0,parts[13].surface_get_material(0))
	return bridge_casing

static func house_panel(pivot:Node3D,id:String)->MeshInstance3D:
	warm()
	luoyu_parts()
	var profile:Array=QIAOTOU[id] if id in QIAOTOU else LUOYU[id]
	var carrier:=Node3D.new()
	pivot.add_child(carrier)
	carrier.scale=Vector3(profile[0],1,profile[1])
	carrier.position=Vector3(0,-.013,.063 if profile[1]>0 else -.438)
	var casing:=put(carrier,13,Vector3.ZERO)
	if id in QIAOTOU:casing.mesh=stone_reveal()
	pivot.get_node("/root/Quality").distance(casing,"scenery",0.,HOUSE_DETAIL)
	if id in LUOYU:return put(carrier,profile[2],Vector3(-.467,0,-.515))
	var panel:=put(carrier,16,Vector3(-.467,0,-.515))
	var code:String=profile[2]
	if not finishes.has(code):
		# Match the paint to the authored board grain, keeping the hardware intact.
		var shade:=Color(code).srgb_to_linear()/Color("8fa67c").srgb_to_linear()
		var material:=parts[16].surface_get_material(0).duplicate() as ShaderMaterial
		material.set_shader_parameter("wood_tint",Vector3(shade.r,shade.g,shade.b))
		finishes[code]=material
	panel.material_override=finishes[code]
	return panel

static func outside(pivot:Node3D,id:String,row:Array)->MeshInstance3D:
	warm()
	var rear:int=int(row[4]<1.)
	var outward:bool=(id=="11094" and not rear) or (id=="11099" and rear)
	var carrier:=Node3D.new()
	pivot.add_child(carrier)
	var quality=pivot.get_node("/root/Quality")
	quality.distance(put(pivot,10+rear,Vector3.ZERO),"scenery",0.,HOUSE_DETAIL)
	carrier.scale=Vector3(HAND[id][rear],1,1 if outward else -1)
	carrier.position=Vector3(0,.013,.064 if outward else -.444)
	quality.distance(put(carrier,rear*2,Vector3.ZERO),"scenery",0.,HOUSE_DETAIL)
	var blade:=put(carrier,rear*2+1,Vector3(-.5*(row[4]-.068),0,.008))
	if row[8]:
		quality.distance(put(blade,12,Vector3.ZERO),"scenery",0.,HOUSE_DETAIL)
	return blade

static func without_trim(rows:PackedFloat32Array,doors:Array)->PackedFloat32Array:
	# Remove only the old visual casings. The wall solids and collision rows remain.
	var result:=PackedFloat32Array()
	for k in range(0,rows.size(),20):
		var skip:=false
		if absf(Vector2(rows[k+2],rows[k+10]).length()-.165)<.001:
			for q in doors:
				var xz:=Vector2(rows[k+3]-q[0],rows[k+11]-q[2]).abs()
				var u:=xz.x if q[3]==0 else xz.y
				var v:=xz.y if q[3]==0 else xz.x
				if v>.002:continue
				if u<.002 and absf(rows[k+7]-q[1]-q[5])<.002:skip=true
				if absf(u-q[4]*.5-.028)<.002 and absf(rows[k+7]-q[1]-q[5]*.5)<.002:skip=true
		if not skip:result.append_array(rows.slice(k,k+20))
	return result

static func inside(house:Node3D,id:String,hinges:Array,doors:Array):
	warm()
	var revised:bool=id in LUOYU or id in QIAOTOU
	if revised:luoyu_parts()
	for i in INDOOR[id].size():
		var extra:bool=i>=doors.size()
		var q:Array=ANNEX[id] if extra else doors[i]
		var width:float=q[4]-.025
		var deep:=.28 if extra else 0.
		var variant:=8 if extra else (6 if width>1. else 4)
		var blade:=variant+1
		var pin:=Vector3(-width*.5,0,-.058-deep*.5)
		if revised:
			pin+=Vector3(-.006,0,-.004)
			variant=20 if extra else 18
			blade=19
		var mode:int=INDOOR[id][i]
		var basis:=Basis(Vector3.UP,q[3]*PI*.5).scaled_local(Vector3(-1 if mode&2 else 1,1,-1 if mode&1 else 1))
		var pivot:=Node3D.new()
		house.add_child(pivot)
		pivot.transform=Transform3D(basis,Vector3(q[0],q[1],q[2])+basis*pin)
		put(pivot,variant,Vector3(0,0,.060+deep*.5)-pin)
		var leaf:=put(pivot,blade,Vector3.ZERO)
		leaf.set_meta("swing",0.)
		hinges.append(leaf)
