extends RefCounted
## #740 Station Street, mid-block crossing (8850.1, 7118.1). These two
## paired lights are separate from either junction at the ends of the street.
## The source stream already carries the posts, hoods and unlit lenses.
## Preserve the surveyed phase from the omitted signallight stream 1078253.
const AXIS:=Vector3(.9873,0.,-.1598)
const CROSS:=Vector3(.1598,0.,.9873)
# Centre height at the amber lens (vehicles) or the divider (walk).
const CAR_N:=Vector3(8845.6,63.08562,7110.)
const CAR_S:=Vector3(8854.6,63.16357,7126.3)
const WALK_N:=Vector3(8846.7,61.81344,7109.7)
const WALK_S:=Vector3(8853.5,61.86114,7126.6)

static func turn_heads(raw:Array):
	# The old bake aligned both vehicle heads to the same lane, and
	# both pedestrian heads to the same side. The 54 post vertices stay.
	var v:PackedVector3Array=raw[0].to_vector3_array()
	var n:PackedVector3Array=raw[1].to_vector3_array()
	if v.size()!=5172 or n.size()!=v.size():
		push_error("Recheck Station Street signal offsets after traffic bake")
		return
	for head in [[1734,1932,CAR_N],[2412,2532,WALK_S]]:
		var centre:Vector3=head[2]
		for i in range(head[0],head[1]):
			if absf(v[i].x-centre.x)>.65 or absf(v[i].z-centre.z)>.65:
				push_error("Station Street signal outside its surveyed post")
				return
		for i in range(head[0],head[1]):
			v[i]=centre+(v[i]-centre)*Vector3(-1.,1.,-1.)
			n[i]*=Vector3(-1.,1.,-1.)
	raw[0]=v.to_byte_array()
	raw[1]=n.to_byte_array()

static func install(sky:Node3D):
	# Batch the curved lenses into a single draw. Alpha carries only the
	# intensity of the live centre; the metal and dark glass receive light.
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for spec in [[CAR_N,-AXIS,false],[CAR_S,AXIS,false],[WALK_N,CROSS,true],[WALK_S,-CROSS,true]]:
		var origin:Vector3=spec[0]
		var face:Vector3=spec[1].normalized()
		var walk:bool=spec[2]
		for slot in 3:
			if walk and slot==1:continue
			var centre:Vector3=origin+Vector3.UP*(1-slot)*(.192 if walk else .391)
			var lit:=slot==(2 if walk else 0)
			var tint:Color=[Color("f93621"),Color("e5ad37"),Color("08dc47")][slot]
			var bezel:=Color("596363")
			bezel.a=0.
			var glass:Color=tint if lit else tint.darkened(.57)
			glass.a=.74 if lit else 0.
			var core:Color=tint.lightened(.045) if lit else tint.darkened(.64)
			core.a=1. if lit else 0.
			ring(st,centre,face,.158,.293,.158,.34,bezel,bezel)
			ring(st,centre,face,.158,.34,.139,.347,bezel,bezel)
			ring(st,centre,face,.139,.347,.117,.355,glass,glass)
			ring(st,centre,face,.117,.355,0.,.364,glass,core)
	var lens:=MeshInstance3D.new()
	lens.name="StationCrossing"
	lens.position=Vector3(8850.,62.,7118.)
	lens.mesh=st.commit()
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://terrain/places/station_signals.gdshader")
	lens.material_override=mat
	lens.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sky.add_child(lens)
	sky.get_node("/root/Quality").distance(lens,"scenery",0.,94.,5.)

static func ring(st:SurfaceTool,centre:Vector3,face:Vector3,r0:float,d0:float,r1:float,d1:float,c0:Color,c1:Color):
	var side:=Vector3.UP.cross(face)
	var base:=centre-Vector3(8850.,62.,7118.)
	for j in 20:
		var a:=TAU*j/20.
		var b:=TAU*(j+1)/20.
		var r:=side*cos(a)+Vector3.UP*sin(a)
		var s:=side*cos(b)+Vector3.UP*sin(b)
		for i in ([0,2,1] if r1==0. else [0,2,1,0,3,2]):
			var unit:=r if i==0 or i==3 else s
			var normal:Vector3=(unit*(d1-d0)+face*(r0-r1)).normalized()
			if r1==0. and i>=2:normal=face
			st.set_normal(normal)
			st.set_color(c0 if i<2 else c1)
			st.add_vertex(base+unit*(r0 if i<2 else r1)+face*(d0 if i<2 else d1))
