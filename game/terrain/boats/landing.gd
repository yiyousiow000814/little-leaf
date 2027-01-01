extends RefCounted
## #740 B27. The landing is fixed in the quay frame. Only the plate
## pitches around its shore hinge as the right-hand sill rises and falls.
const PLATE := 1.6
const METAL := Color("78798a")
const RIM := Color("e0af48")
const AXIS := Vector3(-5.335,1.55,3.48)
const BUILDER := preload("res://terrain/boats/cape.gd")
var plate:Node3D
var lines:Array=[]
var frame:Node3D
var mat:=StandardMaterial3D.new()

func shape(parent:Node3D,place:Vector3,size:Vector3):
	var hit:=CollisionShape3D.new()
	var cube:=BoxShape3D.new()
	cube.size=size
	hit.position=place
	hit.shape=cube
	parent.add_child(hit)

func slab(b,centre:Vector3,size:Vector3,c:Color):
	var a:=centre-size*.5
	var d:=centre+size*.5
	var p:=Vector3(a.x,d.y,a.z)
	var q:=Vector3(d.x,d.y,a.z)
	var s:=Vector3(a.x,d.y,d.z)
	var h:=Vector3.UP*size.y
	b.quad(p,q,d,s,c)
	b.quad(p-h,s-h,d-h,q-h,c)
	for edge in [[p,q],[q,d],[d,s],[s,p]]:
		b.quad(edge[1],edge[0],edge[0]-h,edge[1]-h,c)

func finish(b,parent):
	b.st.generate_normals()
	var piece:=MeshInstance3D.new()
	piece.mesh=b.st.commit()
	piece.material_override=mat
	parent.add_child(piece)

func attach(hull:Node3D,point:Vector3,yaw:float):
	mat.vertex_color_use_as_albedo=true
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	frame=StaticBody3D.new()
	frame.name="StarLanding"
	frame.collision_layer=8
	frame.collision_mask=0
	hull.add_child(frame)
	frame.top_level=true
	var basis:=Basis(Vector3.UP,yaw)
	frame.global_transform=Transform3D(basis,point+basis*AXIS)
	var b=BUILDER.new()
	b.st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for sign_x in [-1.,1.]:
		var last:=2.89 if sign_x<0. else 13.9
		var count:=ceili((last-.91)/1.54)
		for k in count+1:
			var x:float=lerpf(.91,last,float(k)/count)*sign_x
			slab(b,Vector3(x,.535,-.088),Vector3(.044,1.07,.044),METAL)
			slab(b,Vector3(x,.018,-.088),Vector3(.146,.036,.15),METAL)
		for y in [.21,.47,.73,1.06]:
			slab(b,Vector3((last+.91)*.5*sign_x,y,-.088),Vector3(last-.86,.046 if y>1. else .023,.062 if y>1. else .021),Color("93603f") if y>1. else METAL)
		shape(frame,Vector3((last+.91)*.5*sign_x,.53,-.088),Vector3(last-.86,1.06,.062))
	for i in 17:
		slab(b,Vector3(i-2.36,.005,.63),Vector3(.991,.01,.421),RIM)
		for j in 4:
			slab(b,Vector3(i-2.36,.013,.49+j*.092),Vector3(.92,.009,.033),Color("ebc660"))
	for x in [-.645,-.25,.25,.645]:
		slab(b,Vector3(x,.012,.089),Vector3(.155,.024,.17),METAL)
		b.rod(Vector3(x-.09,.032,0),Vector3(x+.09,.032,0),.031)
	# Guide the return line over a fixed roller and down the quay face.
	var roller:=frame.to_local(Vector3(24823.30,1.625,10412.72))
	slab(b,roller-Vector3.UP*.053,Vector3(.21,.054,.20),METAL)
	b.rod(roller-Vector3.RIGHT*.10,roller+Vector3.RIGHT*.10,.048)
	var guide:=frame.to_local(Vector3(24822.98,1.17,10413.08))
	slab(b,guide+Vector3.BACK*.17,Vector3(.14,.07,.34),METAL)
	b.rod(guide-Vector3.RIGHT*.08,guide+Vector3.RIGHT*.08,.04)
	finish(b,frame)
	plate=AnimatableBody3D.new()
	plate.sync_to_physics=false
	plate.collision_layer=8
	plate.collision_mask=0
	frame.add_child(plate)
	b=BUILDER.new()
	b.st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for piece in [[0.,.92,.75],[.92,PLATE,.60]]:
		var dz:float=piece[1]-piece[0]
		var centre:=Vector3(0,.03,-piece[0]-dz*.5)
		var size:=Vector3(piece[2]*2,.06,dz)
		slab(b,centre,size,METAL)
		shape(plate,centre,size)
		for sign_x in [-1.,1.]:
			slab(b,centre+Vector3(sign_x*(piece[2]-.025),.034,0),Vector3(.05,.008,dz),RIM)
	for j in 21:
		var z:=.048+.075*j
		slab(b,Vector3(0,.064,-z),Vector3(1.37 if z<.92 else 1.066,.009,.021),Color("a1a5ae"))
	for x in [-.77,.77]:
		for z in [-.035,-.867]:
			slab(b,Vector3(x,.53,z),Vector3(.042,1.02,.041),METAL)
			slab(b,Vector3(x*.95,.056,z),Vector3(.12,.08,.085),METAL)
		for y in [.4,.716,1.04]:
			slab(b,Vector3(x,y,-.451),Vector3(.047,.04,.885),METAL)
		shape(plate,Vector3(x,.55,-.451),Vector3(.043,1.,.88))
	finish(b,plate)
	# Reuse the two existing bollards. Pass the stern line through the
	# outboard fairlead before returning to the quay below the ramp.
	for i in 4:
		var rope:=MeshInstance3D.new()
		var tube:=CylinderMesh.new()
		tube.height=1.
		tube.top_radius=.028
		tube.bottom_radius=.028
		tube.radial_segments=8
		rope.mesh=tube
		var fibre:=StandardMaterial3D.new()
		fibre.albedo_color=Color("ab8150")
		rope.material_override=fibre
		frame.add_child(rope)
		lines.append(rope)
	follow(hull)

func follow(hull:Node3D):
	var sill:=hull.to_global(Vector3(AXIS.x,1.48,AXIS.z-PLATE))
	plate.rotation.x=asin(clampf((sill.y-frame.global_position.y+.006)/PLATE,-.2,.2))
	var stern:=hull.to_global(Vector3(-8.96,1.45,2.39))
	var lead:=Vector3(24823.30,1.625,10412.72)
	var low:=Vector3(24822.98,1.17,10413.08)
	stretch(0,Vector3(24818.13,1.71,10391.62),hull.to_global(Vector3(9.17,1.29,0.)))
	stretch(1,Vector3(24823.79,1.71,10412.69),lead)
	stretch(2,lead,low)
	stretch(3,low,stern)

func stretch(i:int,eye:Vector3,point:Vector3):
	var line:MeshInstance3D=lines[i]
	var axis:=point-eye
	var cross:=axis.cross(Vector3.UP).normalized()
	line.global_transform=Transform3D(Basis(cross,axis, cross.cross(axis.normalized())),eye+axis*.5)
