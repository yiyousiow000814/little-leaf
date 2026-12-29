extends StaticBody3D
## Public stair on the steep 11219 brick path. Six flights in two lanes:
## the upper flight crosses above the first, preserving full headroom.
const START=-9.67
const END=-.49
const RISE=(END-START)/54.
const RUN=.30
const REST=1.20
const EXTRA=REST-RUN
const LOWER=1.19
const UPPER=LOWER+18*RUN+EXTRA
const LANES=[-.51,.91,-.51]
const COPING=Color("897568")
const MASONRY=Color("64574e")
const WOOD=Color("573b32")
var boxes=[]

func box(center:Vector3,size:Vector3,color:Color,physical=true,slope=0.):
	var t=Transform3D(Basis(Vector3(size.x,0,0),Vector3(0,size.y,0),Vector3(0,-slope*size.z,size.z)),center)
	boxes.append([t,color.srgb_to_linear()])
	if physical:
		var piece=CollisionShape3D.new()
		var shape=BoxShape3D.new()
		shape.size=size
		piece.shape=shape
		piece.position=center
		add_child(piece)

func deck(x,y,s,w,d):
	box(Vector3(x,y-.099,-s),Vector3(w,.198,d),COPING)
	for i in 4:
		box(Vector3(x,y+.003,-s+d*(.375-i*.25)),Vector3(w-.01,.013,d*.25-.013),Color("9c6551"),false)

func rail(x,y,a,b,slope=0.,skip_start=false):
	var count=ceili((b-a)/.92)
	for i in range(int(skip_start),count+1):
		var s=lerpf(a,b,i/float(count))
		box(Vector3(x,y+.52+(s-a)*slope,-s),Vector3(.067,1.20,.068),WOOD,false)
	var middle=Vector3(x,y+(b-a)*.5*slope,-(a+b)*.5)
	for h in [.49,1.11]:
		box(middle+Vector3.UP*h,Vector3(.082,.071,b-a),WOOD,false,slope)
	var solid=CollisionShape3D.new()
	var shape=ConvexPolygonShape3D.new()
	var corners=PackedVector3Array()
	for dx in [-.04,.04]:
		for height in [0.,1.145]:
			for s in [a,b]:
				corners.append(Vector3(x+dx,y+height+(s-a)*slope,-s))
	shape.points=corners
	solid.shape=shape
	add_child(solid)

func build():
	name="BrickStairs"
	collision_layer=8
	collision_mask=0
	set_meta("source","switchback")
	transform=Transform3D(Basis(Vector3(.96,0,.28),Vector3.UP,Vector3(-.28,0,.96)),Vector3(8.98,0,.13))
	for lane in 3:
		var x=LANES[lane]
		var base=START+lane*18*RISE
		var direction=-1. if lane==1 else 1.
		for k in 18:
			var d=REST if k==8 else RUN
			var travel=RUN*k+(EXTRA if k>8 else 0.)+d*.5
			var s=(UPPER if lane==1 else LOWER)+direction*travel
			var y=base+RISE*(k+1)
			var dye=Color("9a604a").lightened(.026*((7*k+lane)%4))
			box(Vector3(x,y-.145,-s),Vector3(1.42,.29,d),dye)
			# The visual nose wraps the riser with a small crown. The physical
			# tread below remains at the surveyed elevation.
			box(Vector3(x,y-.022,-s+direction*(d*.5-.029)),Vector3(1.417,.05,.063),COPING,false)
			if lane<2:
				var footing=START-.56
				box(Vector3(x,(y+footing-.29)*.5,-s),Vector3(1.42,y-footing-.29,d),MASONRY)
		# Catch both returns precisely. Keep the top rail level across the rest.
		var mid=base+9*RISE
		var a=LOWER+(9 if lane==1 else 8)*RUN
		var b=a+REST
		var low=base+(18 if lane==1 else 1)*RISE
		var high=base+(1 if lane==1 else 18)*RISE
		for edge in [-.66,.66]:
			rail(x+edge,low,LOWER,a,(mid-low)/(a-LOWER))
			rail(x+edge,mid,a,b,0.,true)
			rail(x+edge,mid,b,UPPER,(high-mid)/(UPPER-b),true)
	deck(-.51,START,.53,1.42,1.32)
	deck(.2,START+18*RISE,8.18,2.84,1.38)
	deck(.2,START+36*RISE,.53,2.84,1.32)
	deck(-.51,END,8.30,1.42,1.62)
	# Return guards. At the hill end the upper pavement closes the lower gallery.
	for x in [-1.17,1.57]:
		rail(x,START+18*RISE,UPPER,8.86)
		rail(x,START+36*RISE,-.10,LOWER)
	rail(.18,END,UPPER,9.16)
	rail(-1.17,END,UPPER,9.10)
	for i in 5:
		box(Vector3(-1.17+i*.685,START+36*RISE+.56,.052),Vector3(.08,1.14,.08),WOOD,false)
	for dy in [.44,1.1]:
		box(Vector3(.2,START+36*RISE+dy,.052),Vector3(2.82,.08,.08),WOOD)
	box(Vector3(.20,START+36*RISE,-8.93),Vector3(2.84,36*RISE,.15),MASONRY)
	box(Vector3(.90,START+27*RISE,-8.67),Vector3(.25,18*RISE,.28),WOOD)
	# End pier carries the turn above the public street.
	box(Vector3(.94,START+18*RISE-.25,-.55),Vector3(1.32,36*RISE+.1,1.25),MASONRY)
	for j in 18:
		for k in 2:
			var tint=MASONRY.lightened(.025*((j+3*k)%6))
			box(Vector3(.61+.66*k,START+(2*j+1)*RISE-.19,.076),Vector3(.645,RISE*2-.017,.041),tint,false)
			box(Vector3(1.61,START+(2*j+1)*RISE-.19,-.245-.63*k),Vector3(.035,RISE*2-.017,.618),tint,false)
	# Wings retain the two banks along the original incline.
	for i in 18:
		var s=LOWER+.35*(i+.5)
		var height=RISE*(i+1)*3.
		for x in [-1.245,1.645]:
			box(Vector3(x,START+height*.5-.24,-s),Vector3(.13,height+.48,.35),MASONRY)
			box(Vector3(x,START+height,-s),Vector3(.183,.06,.35),COPING,false)
			for j in floori(height/.39):
				var tint=MASONRY.lightened(.022*((j+i*3)%5))
				box(Vector3(x+sign(x)*.074,START+j*.39+.186,-s),Vector3(.036,.375,.341),tint,false)
	var mesh=BoxMesh.new()
	var mat=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.roughness=.97
	mesh.material=mat
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_colors=true
	mm.mesh=mesh
	mm.instance_count=boxes.size()
	for i in boxes.size():
		mm.set_instance_transform(i,boxes[i][0])
		mm.set_instance_color(i,boxes[i][1])
	var node=MultiMeshInstance3D.new()
	node.multimesh=mm
	add_child(node)
	boxes.clear()
