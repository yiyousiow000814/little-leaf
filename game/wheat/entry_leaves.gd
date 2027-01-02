extends RefCounted

const Crafted=preload("res://terrain/entries/crafted/doors.gd")

# One cached draw per leaf. The hinge pins, door and latch move together.
var rows := []
var cache := {}
var wood := StandardMaterial3D.new()
var cube := BoxMesh.new()
var pin := CylinderMesh.new()
var wreath := TorusMesh.new()

func _init():
	wood.vertex_color_use_as_albedo = true
	wood.vertex_color_is_srgb = true
	wood.roughness = .81
	cube.size = Vector3.ONE
	pin.radial_segments = 8
	pin.rings = 0
	pin.height = 1.
	wreath.inner_radius = .151
	wreath.outer_radius = .213
	wreath.rings = 18
	wreath.ring_segments = 6

func part(st,mesh,color,p,size:Vector3,basis=Basis.IDENTITY):
	var xform := Transform3D(basis.scaled_local(size),p)
	st.set_color(color)
	for point in mesh.get_faces():
		st.add_vertex(xform*point)

func panel(width,height,paint,ring):
	var key = [width,height,paint,ring]
	if cache.has(key):return cache[key]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var stain = Color(paint)
	var metal = Color("6e5542")
	var brass = Color("d3a35d")
	var n = maxi(4,roundi(width/.165))
	# Keep the 3 mm joints, but back them with an inset tongue. Daylight
	# between the original slats blinked on/off with subpixel camera motion.
	part(st,cube,stain.darkened(.31),Vector3(width*.5,height*.5,0),Vector3(width-.016,height-.014,.032))
	for i in n:
		part(st,cube,stain.darkened(.024*(i%3)),Vector3((i+.5)*width/n,height*.5,0),Vector3(width/n-.003,height,.054))
	for y in [.125,height-.125]:
		part(st,cube,stain.darkened(.13),Vector3(width*.5,y,0),Vector3(width,.12,.082))
		part(st,pin,metal,Vector3(0,y,-.026),Vector3(.024,.135,.024))
	var grip = minf(.98,height*.74)
	part(st,cube,metal,Vector3(width-.091,grip,0),Vector3(.055,.164,.085))
	for side in [-1.,1.]:
		part(st,cube,brass,Vector3(width-.141,grip,side*.077),Vector3(.145,.032,.044))
		part(st,cube,brass,Vector3(width-.09,grip,side*.051),Vector3(.026,.034,.081))
	if ring:
		part(st,wreath,Color("c49b4d"),Vector3(width*.5,height*.71,.064),Vector3.ONE,Basis(Vector3.RIGHT,PI/2.))
	st.generate_normals()
	st.set_material(wood)
	var mesh=st.commit()
	cache[key]=mesh
	return mesh

func setup(scene):
	for key in scene.info.entries:
		var house=scene.homes["2307" if key=="230701" else key]
		for row in scene.info.entries[key]:
			var pivot=Node3D.new()
			house.add_child(pivot)
			pivot.global_transform=Transform3D(Basis(Vector3.UP,-row[3]),Vector3(row[0],row[1],row[2]))
			if key in Crafted.LUOYU or key in Crafted.QIAOTOU:
				var leaf=Crafted.house_panel(pivot,key)
				rows.append([pivot,[leaf],row[4],row[5],0.])
				continue
			if key in Crafted.HAND:
				var leaf=Crafted.outside(pivot,key,row)
				rows.append([pivot,[leaf],row[4],row[5],0.,true])
				continue
			var blades=[]
			var pair=row[4]>1.53
			for i in (2 if pair else 1):
				var width=row[4]/(2 if pair else 1)-(.047 if pair else .082)
				var height=1.05 if row[7] else row[5]-.09
				var blade=MeshInstance3D.new()
				var sign_x=1. if i==0 else -1.
				blade.mesh=panel(width,height,row[6],row[8])
				blade.position=Vector3(-sign_x*(row[4]/2.-.041),.019,-.411)
				# These two half doors hang on the street jamb, ahead of the
				# indoor stairs. Clear the higher edge of the sloped paving.
				if row[7] and key in ["11059","11063"]:
					# The shop paint is specified directly, without the village wood stain.
					var paint = wood.duplicate()
					paint.albedo_color = Color.WHITE
					blade.material_override = paint
					blade.position.z=-.045
					blade.position.y=.09 if key=="11059" else .186
				if i==1:blade.rotation.y=PI
				pivot.add_child(blade)
				blades.append(blade)
			rows.append([pivot,blades,row[4],row[5],0.])

func focus(eye:Vector3,dt:float):
	for row in rows:
		var pivot:Node3D=row[0]
		if pivot.global_position.distance_squared_to(eye)>24. and row[4]==0.:continue
		var pos=pivot.to_local(eye)
		var entering=abs(pos.z+.19)<2.47 and abs(pos.x)<row[2]*.5+.41 and pos.y>-.17 and pos.y<row[3]+.1
		row[4]=move_toward(row[4],1. if entering else 0.,dt*2.72)
		var angle=smoothstep(0.,1.,row[4])*PI*.5
		row[1][0].rotation.y=-angle if row.size()>5 else angle
		if row[1].size()==2:row[1][1].rotation.y=PI-angle
