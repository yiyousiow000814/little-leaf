extends Node3D
## The 1.2 m portals have no spare swing space between their handrails and
## furniture. Four narrow timber leaves fold together against each post.
const BOARDS := 8
const WIDTH := .149
var stock := {}
var sites := {}
var live := {}
var last := Vector3.INF

func _ready():
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/entries.json")):
		sites[row[0]]=[Vector3(row[1][0],row[1][1],row[1][2]),row[2],Color(row[3]),row[4]]

# Eight short edge flats give the thin leaves a planed edge without
# increasing their folded envelope. Build each piece once per settlement.
func plank(size:Vector3, bevel:float) -> ArrayMesh:
	if stock.has(size):return stock[size]
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var half:=size*.5
	var rings:=[]
	for layer in 4:
		var end:=layer==0 or layer==3
		var ext:=half-Vector3(bevel,bevel,0.) if end else half-Vector3.BACK*bevel
		var z:=ext.z*(-1. if layer<2 else 1.)
		var x:=ext.x
		var y:=ext.y
		var k:=bevel*(.62 if end else 1.5)
		rings.append([Vector3(-x+k,-y,z),Vector3(x-k,-y,z),Vector3(x,-y+k,z),
			Vector3(x,y-k,z),Vector3(x-k,y,z),Vector3(-x+k,y,z),Vector3(-x,y-k,z),Vector3(-x,-y+k,z)])
	for i in 8:
		var j:=(i+1)%8
		for layer in 3:
			var a:Array=rings[layer]
			var b:Array=rings[layer+1]
			for v in [a[i],b[i],b[j],a[i],b[j],a[j]]:st.add_vertex(v)
		for v in [Vector3.FORWARD*half.z,rings[0][i],rings[0][j],
				Vector3.BACK*half.z,rings[3][j],rings[3][i]]:st.add_vertex(v)
	st.generate_normals()
	st.index()
	stock[size]=st.commit()
	return stock[size]

func timber(parent:Node3D,at:Vector3,size:Vector3,ink:Color,iron:=false):
	var material:=StandardMaterial3D.new()
	material.albedo_color=ink
	material.roughness=.58 if iron else .83
	material.metallic=.42 if iron else 0.
	var mesh:=MeshInstance3D.new()
	mesh.mesh=plank(size,.006 if iron else .003)
	mesh.material_override=material
	mesh.position=at
	parent.add_child(mesh)

func build(id:String):
	var spec=sites[id]
	var pivot:=StaticBody3D.new()
	pivot.position=spec[0]
	pivot.rotation.y=spec[1]
	pivot.collision_layer=8
	pivot.collision_mask=0
	pivot.name="Leaves"+id
	add_child(pivot)
	var shape:=BoxShape3D.new()
	shape.size=Vector3(1.18,2.26,.03)
	var collider:=CollisionShape3D.new()
	collider.shape=shape
	collider.position=Vector3(0,1.15,-.106)
	pivot.add_child(collider)
	var leaves:=[]
	for k in BOARDS:
		var hinge:=Node3D.new()
		pivot.add_child(hinge)
		leaves.append(hinge)
		var tint:Color=spec[2].darkened(.17+.028*sin(k*4.+float(id)))
		timber(hinge,Vector3(0,1.15,0),Vector3(WIDTH-.002,2.27,.019),tint)
		for h in [.33,1.96]:
			timber(hinge,Vector3(0,h,0),Vector3(WIDTH-.003,.068,.027),tint.darkened(.21))
		if k%4==3:
			timber(hinge,Vector3(0,1.06,0),Vector3(.041,.21,.044),Color("4b3930"),true)
	var lights:=[]
	for item in spec[3]:
		var lamp:=OmniLight3D.new()
		lamp.light_color=Color("ffd28c") if item[3]==0 else Color("ffe1ae")
		lamp.omni_range=[2.5,2.8,3.4][int(item[3])]
		lamp.omni_attenuation=1.15
		lamp.position=Vector3(item[0],item[1],item[2])
		add_child(lamp)
		get_node("/root/Quality").lamp(lamp,false)
		lights.append(lamp)
	live[id]=[pivot,leaves,collider,0.,lights]

func pose(row,amount:float):
	row[3]=amount
	var angle:=smoothstep(0.,1.,amount)*1.425
	for k in BOARDS:
		var side:=1. if k>=4 else -1.
		var leaf:Node3D=row[1][k]
		leaf.position=Vector3(side*(.596-(k%4+.5)*WIDTH*cos(angle)),0,-.106+WIDTH*.5*sin(angle))
		leaf.rotation.y=side*angle*(1 if k%2==0 else -1)
	row[2].disabled=amount>.65

func follow(eye:Vector3,delta:float,day:float):
	if last.distance_to(eye)>3.:
		last=eye
		for id in sites:
			var distance:float=sites[id][0].distance_to(eye)
			if distance<35. and not live.has(id):
				build(id)
				pose(live[id],1. if distance<2.45 else 0.)
			elif distance>43. and live.has(id):
				for lamp in live[id][4]:lamp.queue_free()
				live[id][0].queue_free()
				live.erase(id)
	for row in live.values():
		var local:Vector3=eye*row[0].transform
		var open:=absf(local.x)<1.34 and absf(local.z)<2.85 and local.y>-.1 and local.y<2.63
		var target:=1. if open else 0.
		if row[3]!=target:pose(row,move_toward(row[3],target,delta*(2.52 if open else 1.45)))
		for lamp in row[4]:
			var dist:float=lamp.position.distance_to(eye)
			lamp.visible=dist<12.
			if lamp.visible:
				lamp.light_energy=lerpf(.51,.42,day)*(1.-smoothstep(8.,12.,dist))
