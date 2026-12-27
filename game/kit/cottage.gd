extends Node3D
## Freestanding construction sample. The anchor is the centre of the ground floor.
const Finishes=preload("res://kit/surfaces.gd")
const Joinery=preload("res://kit/joinery.gd")
const Outdoor=preload("res://kit/outdoors.gd")
var hinge:Node3D
var address:StringName
var mats:Dictionary
var floor_body=StaticBody3D.new()

static func enamel(hex:String,roughness:=.78):
	var m=StandardMaterial3D.new()
	m.albedo_color=Color(hex)
	m.roughness=roughness
	return m

static func palette(s):
	var m={"wood":s.material("oak"), "trim":enamel("ffe8b2"),"paint":enamel("337d7f"),"metal":enamel("37444b",.47),"brass":enamel("be8841",.39),"stone":s.material("stone"),"plaster":s.material("plaster"),"lantern":enamel("e8c991",.41),"glass":ShaderMaterial.new()}
	m.brass.metallic=.54
	m.glass.shader=preload("res://kit/glass.gdshader")
	m.lantern.emission=Color("ffcc79")
	return m

func solid(parent,at,size):
	var col=CollisionShape3D.new()
	col.shape=BoxShape3D.new()
	col.shape.size=size
	col.position=at
	parent.add_child(col)

func block(at:Vector3,size:Vector3,mat,collide:=true):
	var b=MeshInstance3D.new()
	b.mesh=BoxMesh.new()
	b.mesh.size=size
	b.position=at
	b.material_override=mat
	add_child(b)
	if collide:solid(floor_body,at,size)
	return b

func build(key:StringName,kind:String,climate,plants,s):
	address=key
	name=key
	add_child(floor_body)
	mats=palette(s)
	var clay=kind=="tiles"
	var wall=mats.plaster if clay else mats.stone
	var trim=mats.stone if clay else mats.wood
	if not clay:mats.paint=enamel("89533b")
	var join=Joinery.new()
	var outside=Outdoor.new()
	var rise=1.75 if clay else 2.12
	var height=2.98+rise*(1.-5./6.2)
	var delay=.0 if clay else .12
	climate.register_glass(mats.glass,.83,delay)
	climate.drops.shelter(self,Vector2(8.6,6.2),3.+rise)
	porch_light(climate,delay)
	climate.drops.eaves(self,2.98,4.3,3.1)
	block(Vector3(0,-.039,0),Vector3(7.73,.132,5.02),mats.wood)
	block(Vector3(0,height*.5,-2.37),Vector3(7.7,height,.26),wall)
	for i in [-1,1]:
		block(Vector3(i*3.72,height*.5,0),Vector3(.26,height,5.),wall)
		var gable=MeshInstance3D.new()
		gable.mesh=PrismMesh.new()
		gable.mesh.size=Vector3(5.,rise*5./6.2+.04,.247)
		gable.rotation.y=PI/2.
		gable.position=Vector3(i*3.72,(height+2.98+rise)*.5,0)
		gable.material_override=wall
		add_child(gable)
		block(Vector3(i*3.727,.21,0),Vector3(.286,.42,5.),trim,false)
		block(Vector3(i*3.72,height-.074,0),Vector3(.294,.164,5.03),mats.wood,false)
		for ends in [-1,1]:block(Vector3(i*3.75,height*.5,ends*2.39),Vector3(.245,height,.268),mats.wood,false)
		# Walls are built around the measured openings, not behind the glass.
		for span in [[.7,1.525],[3.075,3.85]]:
			block(Vector3(i*(span[0]+span[1])*.5,height*.5,2.37),Vector3(span[1]-span[0],height,.26),wall)
		block(Vector3(i*2.3,.5,2.37),Vector3(1.55,1.,.26),wall)
		block(Vector3(i*2.3,(height+2.47)*.5,2.37),Vector3(1.55,height-2.47,.26),wall)
		block(Vector3(i*2.29,.209,2.374),Vector3(3.14,.418,.291),trim,false)
		var sill=Vector3(i*2.3,1.,2.5)
		var window_mats=mats.duplicate()
		window_mats.glass=mats.glass.duplicate()
		climate.register_glass(window_mats.glass,.67 if i<0 else .87,delay+.07*i)
		join.window(self,sill,0.,window_mats)
		for j in range(4):
			plants.flowers(self,sill+Joinery.PLANTING_CENTER+Vector3((j-1.5)*.28,0,cos(j)*.043),hash(key)+j*i)
		var warm=OmniLight3D.new()
		warm.position=sill+Vector3(0,.52,.43)
		warm.omni_range=3.65
		warm.light_color=Color("ffba6d")
		add_child(warm)
		climate.register_light(warm,.16,delay+.07*i)
	block(Vector3(0,(height+2.38)*.5,2.37),Vector3(1.4,height-2.38,.26),wall)
	block(Vector3(0,height-.06,2.373),Vector3(7.78,.175,.33),mats.wood,false)
	hinge=join.door(self,Vector3(0,0,2.5),0.,mats)
	var panel=StaticBody3D.new()
	hinge.add_child(panel)
	solid(panel,Vector3(.63,1.137,.05),Vector3(1.26,2.27,.092))
	block(Vector3(0,.009,2.8),Vector3(1.865,.109,.612),trim)
	s.roof(self,Vector3.UP*2.98,8.6,6.2,rise,kind)
	outside.chimney(self,Vector3(-2.56 if clay else 2.18,3.55,-.55),2.44 if clay else 2.83,mats)

	preload("res://kit/porch.gd").new().dress(self,clay,mats,plants,climate)

func porch_light(climate,delay:float):
	var metal=Outdoor.Joinery.new()
	var pin=Vector3(0,.0,-.235)
	metal.board("wood",pin+Vector3.UP*.022,pin+Vector3.UP*.449,.127,.063,.015)
	metal.spindle("metal",pin+Vector3.UP*.4,Vector3(0,.4,.047),.021,.017)
	metal.spindle("metal",pin+Vector3.UP*.196,Vector3(0,.395,-.019),.016,.011)
	metal.turn("brass",.329,.408,.024,.017)
	metal.turn("metal",.266,.345,.17,.034,8)
	metal.turn("brass",.25,.266,.165,.165,8)
	metal.turn("lantern",.038,.253,.091,.123,8)
	metal.turn("metal",.013,.043,.084,.119,8)
	metal.turn("brass",-.021,.016,.032,.053,8)
	for i in 4:
		var v=Vector3.RIGHT.rotated(Vector3.UP,(i+.5)*PI/2.)
		metal.spindle("metal",v*.092+Vector3.UP*.031,v*.129+Vector3.UP*.254,.009,.011,7)
	var mount=Vector3(0,2.515,2.753)
	metal.install(self,"PorchLight",mount,mats)
	climate.register_glass(mats.lantern,2.31,delay)
	var light=OmniLight3D.new()
	light.light_color=Color("ffc987")
	light.omni_range=3.42
	light.position=mount+Vector3(0,.045,.14)
	add_child(light)
	climate.register_light(light,.78,delay)
