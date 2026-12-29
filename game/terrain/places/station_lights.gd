extends RefCounted
## Use the actual jamb frames and lamp survey. The twelve shop IDs are
## shared with the hinge geometry. Lights reuse the climate/quality budget.
const Doors=preload("res://terrain/places/station_door.gd")

static func tag_windows(geometry:Array):
	# Facade panes are paired triangles. Store local coordinates and a
	# single occupancy sample per pane; otherwise the room splits at a grid edge.
	var v:PackedVector3Array=geometry[0].to_vector3_array()
	var c:PackedColorArray=geometry[2].to_color_array()
	for i in range(0,v.size()-5,6):
		var lo:=v[i]
		var hi:=lo
		for j in range(i+1,i+6):
			lo=lo.min(v[j])
			hi=hi.max(v[j])
		var ext:=hi-lo
		if ext.y<.05 or ext.y>4. or ext.length()>6.:continue
		var mid:Vector3=(lo+hi)*.5
		var room:=posmod(roundi(mid.x*1.17)+roundi(mid.z*2.32)+roundi(mid.y*3.73),11)
		var side:=0 if ext.x>ext.z else 2
		if ext[side]<.05:continue
		for j in range(i,i+6):
			c[j]=Color((v[j][side]-lo[side])/ext[side],(v[j].y-lo.y)/ext.y,(room+1.)/12.,.5)
	geometry[2]=c.to_byte_array()

static func part(parent,mesh:Mesh,pos:Vector3,mat:Material):
	var instance:=MeshInstance3D.new()
	instance.mesh=mesh
	instance.position=pos
	instance.material_override=mat
	instance.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(instance)
	parent.get_node("/root/Quality").distance(instance,"scenery",0.,94.,5.)
	return instance

static func shade(parent,mat,y:float,bottom:float,top:float,height:float,sides:int):
	var glass:=CylinderMesh.new()
	glass.radial_segments=sides
	glass.rings=1
	glass.top_radius=top
	glass.bottom_radius=bottom
	glass.height=height
	return part(parent,glass,Vector3.UP*y,mat)

static func light(sky,base:Node3D,street:bool):
	var lamp:=OmniLight3D.new()
	lamp.light_color=Color("ffcf89" if street else "ffddac")
	lamp.omni_range=6.9 if street else 2.85
	lamp.omni_attenuation=1.25
	lamp.light_size=.18
	lamp.distance_fade_enabled=true
	lamp.distance_fade_begin=42.
	lamp.distance_fade_length=14.
	lamp.position=Vector3.DOWN*(.37 if street else .14)
	base.add_child(lamp)
	sky.register_light(lamp,2.05 if street else .64)

static func install(sky):
	var glow:=StandardMaterial3D.new()
	glow.albedo_color=Color("e5cea5")
	glow.emission=Color("ffc773")
	sky.register_glass(glow,1.24)
	var metal:=StandardMaterial3D.new()
	metal.albedo_color=Color("63412c")
	metal.metallic=.32
	metal.roughness=.47
	var fp:=FileAccess.open("res://terrain/places/entries/leaf.bin",FileAccess.READ)
	var doors=JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())[0]
	var area:=Rect2()
	var first:=true
	for d in doors:
		if not Doors.WOOD.has(d[0]):continue
		var across:=Vector3(d[4],0,d[5]).normalized()
		var outward:=across.cross(Vector3.UP)
		var foot:=Vector3(d[1],d[2],d[3])
		var point:=Vector2(foot.x,foot.z)
		area=Rect2(point,Vector2.ZERO) if first else area.expand(point)
		first=false
		var base:=Node3D.new()
		base.position=foot+across*(d[6]*.5+.095)+outward*.205+Vector3.UP*1.94
		base.basis=Basis(across,Vector3.UP,outward)
		sky.add_child(base)
		var arm:=BoxMesh.new()
		arm.size=Vector3(.05,.04,.26)
		part(base,arm,Vector3(0,.106,-.105),metal)
		shade(base,glow,0.,.069,.095,.184,10)
		shade(base,metal,.119,.128,.044,.064,10)
		shade(base,metal,-.101,.043,.083,.034,10)
		light(sky,base,false)
	var survey=JSON.parse_string(FileAccess.get_file_as_string("res://town/leaf/town_traffic.json"))
	for p in survey.lamps:
		if not area.grow(10.).has_point(Vector2(p[0],p[1])):continue
		var base:=Node3D.new()
		base.position=Vector3(p[0],p[2],p[1])
		sky.add_child(base)
		# Follow the taper between existing metal ribs and beneath the cap.
		var pane=shade(base,glow,0.,.204,.294,.464,6)
		pane.rotation.y=PI/6.
		light(sky,base,true)
