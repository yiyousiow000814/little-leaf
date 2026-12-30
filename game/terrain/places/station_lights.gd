extends RefCounted
## Both street segments use the same lamp survey and climate/quality budget.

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

static func light(sky,base:Node3D):
	var lamp:=OmniLight3D.new()
	lamp.light_color=Color("ffcf89")
	lamp.omni_range=6.9
	lamp.omni_attenuation=1.25
	lamp.light_size=.18
	lamp.distance_fade_enabled=true
	lamp.distance_fade_begin=42.
	lamp.distance_fade_length=14.
	lamp.position=Vector3.DOWN*.37
	base.add_child(lamp)
	sky.register_light(lamp,2.05)

static func install(sky):
	var glow:=StandardMaterial3D.new()
	glow.albedo_color=Color("e5cea5")
	glow.emission=Color("ffc773")
	sky.register_glass(glow,1.24)
	preload("res://terrain/places/station_signals.gd").install(sky)
	var plans=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	var area:=Rect2()
	var first:=true
	for shop in plans["房子"]:
		var xy:Array=shop["门面正中"]
		var point:=Vector2(xy[0],xy[1])
		area=Rect2(point,Vector2.ZERO) if first else area.expand(point)
		first=false
	var survey=JSON.parse_string(FileAccess.get_file_as_string("res://town/leaf/town_traffic.json"))
	for p in survey.lamps:
		if not area.grow(10.).has_point(Vector2(p[0],p[1])):continue
		var base:=Node3D.new()
		base.position=Vector3(p[0],p[2],p[1])
		sky.add_child(base)
		# Follow the taper between existing metal ribs and beneath the cap.
		var pane=shade(base,glow,0.,.204,.294,.464,6)
		pane.rotation.y=PI/6.
		light(sky,base)

# Match the six metal ribs in #740 facade.py. The canopy and bracket
# already exist in the supplied mesh. One shared pane per sky survives
# unloading the street, without registering the lights again on each visit.
const PORCH := {
	"17652":2.45, "17651":2.45, "17656":.74, "17448":2.19, "17449":-.21,
	"17451":-.42, "17452":-.36, "17376":3.25, "17374":.75, "17375":-1.51,
	"17373":2.16, "17372":2.17, "17370":.99, "17645":.99, "17647":-1.4,
	"17401":-1.49, "17403":3.15,
}

static func porches(street,sky):
	if not sky:return
	if not sky.has_meta("station_panes"):
		var pane:=StandardMaterial3D.new()
		pane.albedo_color=Color("dac6a3")
		pane.emission=Color("ffc778")
		pane.emission_energy_multiplier=0.
		sky.register_glass(pane,1.16)
		sky.set_meta("station_panes",pane)
	var glass:=CylinderMesh.new()
	glass.radial_segments=6
	glass.rings=1
	glass.top_radius=.084
	glass.bottom_radius=.054
	glass.height=.229
	for id in PORCH:
		var shop=street.get_node("shop_"+id)
		var lens=part(shop,glass,Vector3(PORCH[id],2.244,.20),sky.get_meta("station_panes"))
		lens.name="PorchGlass"
