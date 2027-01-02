extends Node3D
## #740 垃圾总收集站. Preserve the supplied 23 meshes, their own LODs,
## finished elevations and material colours. In particular dirt is drawn once.
const DIR:="res://terrain/power/waste/"
const SHARED:="res://terrain/power/dam/material/"
const ORIGIN:=Vector3(13660.,70.,6600.)
const SHAPES:=["road","slab","dirt","earth","cap","conc","stripe","soil","stuff","board","steel","skip","bale","mach","glassy","line","grate","glow","liner","water","foam","fire","net"]
const SHADERS:={"road":"road","slab":"road","dirt":"road","earth":"stone","cap":"stone","conc":"stone","soil":"soil","bale":"soil","net":"net","glow":"glow","fire":"glow","water":"water"}
const TINT:={"earth":Vector3(1.10,.93,.70),"cap":Vector3(1.08,.93,.72),"conc":Vector3(1.55,1.46,1.32)}
const PAINT:={"stripe":["e2b53a","d3a32c",.1],"steel":["7d8689","8f979a",.3],"line":["efe9d8","ddd5c0",0.],"grate":["4a4f52","5b6063",.25],"liner":["2f3336","3d4246",.35],"foam":["a9a88a","8f8f70",.1],"glassy":["3f5f6c","5b8190",.9]}
const Site=preload("res://terrain/power/waste/site.gd")
var site:=Site.new()
var host
var quality:=preload("res://quality/access.gd").current()
var active:Node3D
var lights:=[]
var materials:={}
var textures:={}
var detail:=[]
var last_dark:=-1.

func setup(world):
	host=world
	site.setup(world)

func texture(key:String)->Texture2D:
	if not textures.has(key):
		var image=quality.fit_texture(Image.load_from_file(SHARED+key+".png"))
		if not image.has_mipmaps():image.generate_mipmaps()
		textures[key]=ImageTexture.create_from_image(image)
	return textures[key]

func material(key:String)->ShaderMaterial:
	var kind:String=SHADERS.get(key,"metal")
	var m:=ShaderMaterial.new()
	m.shader=load((SHARED if kind in ["metal","glow","stone"] else DIR+"material/")+kind+".gdshader")
	if kind=="stone":
		var t:="stone" if key=="earth" else "dress"
		m.set_shader_parameter("col",texture(t+"_col"))
		m.set_shader_parameter("nor",texture(t+"_nor"))
		m.set_shader_parameter("size",6. if key=="earth" else 2.)
		m.set_shader_parameter("bump",.2 if key=="conc" else .5)
		m.set_shader_parameter("tint",TINT[key])
	elif kind=="metal":
		var c:Array=PAINT.get(key,["ffffff","dcd6cc",.12])
		m.set_shader_parameter("paint",Color(c[0]))
		m.set_shader_parameter("paint2",Color(c[1]))
		m.set_shader_parameter("shine",c[2])
		m.set_shader_parameter("kind",0.)
	elif key=="slab" or key=="dirt":
		m.set_shader_parameter("base",Vector3(.47,.43,.36) if key=="slab" else Vector3(.72,.56,.34))
		m.set_shader_parameter("joint",1. if key=="slab" else 0.)
		m.set_shader_parameter("dust",.3 if key=="slab" else .2)
	materials[key]=m
	return m

func open():
	active=Node3D.new()
	active.name="RecoveryYard"
	add_child(active)
	for key in SHAPES:
		var piece:=MeshInstance3D.new()
		piece.name="yard_"+key
		piece.mesh=load(DIR+"mesh/"+key+".res")
		if key=="road":piece.mesh=Site.join_roads(piece.mesh)
		piece.position=ORIGIN
		piece.material_override=material(key)
		piece.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if key in ["road","slab","dirt","line","water","foam","fire","glow","net"] else GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		active.add_child(piece)
		if key=="road":Site.shoulders(piece)
		if key in ["stuff","steel"]:detail.append(piece)
	preload("res://terrain/power/waste/walk.gd").new().build(active,materials.steel)
	for point in [Site.point(412.,89.,-20.),Site.point(263.25,78.,-131.),Site.point(275.,78.,-131.)]:
		var lamp:=OmniLight3D.new()
		lamp.position=point
		lamp.light_color=Color("ff9935" if lights.is_empty() else "ffde9f")
		lamp.omni_range=10. if lights.is_empty() else 4.
		active.add_child(lamp)
		quality.lamp(lamp,false)
		lights.append(lamp)
	preload("res://terrain/power/waste/life.gd").new().build(active)

func tick(eye:Vector3,t:float):
	var d:=eye.distance_to(ORIGIN)
	var reach:float=quality.reach("horizon",1450.)
	if not active:
		if d>reach:return
		open()
	elif d>reach+160.:
		active.queue_free()
		active=null
		materials.clear()
		textures.clear()
		lights.clear()
		detail.clear()
		last_dark=-1.
		return
	var low:bool=quality.level.scenery==0
	for part in detail:
		var box:AABB=part.get_aabb()
		part.visible=not low or eye.distance_to(ORIGIN+box.get_center())<=120.
	var dark:float=clampf(1.-host.sky.day+.16*host.sky.rain,0.,1.) if host.sky else 0.
	materials.water.set_shader_parameter("t",t)
	if absf(dark-last_dark)>.001:
		last_dark=dark
		for key in materials:
			var m:ShaderMaterial=materials[key]
			m.set_shader_parameter("fill",lerpf(.76,.11,dark))
			m.set_shader_parameter("sky_c",Vector3(.60,.66,.86).lerp(Vector3(.18,.27,.49),dark))
			m.set_shader_parameter("ground_c",Vector3(.72,.64,.59).lerp(Vector3(.19,.22,.29),dark))
		materials.glow.set_shader_parameter("power",lerpf(.39,1.45,dark))
	var flame:=.95+sin(t*11.)*.077+sin(t*15.83)*.056
	materials.fire.set_shader_parameter("power",(.86+dark*2.1)*flame)
	for i in lights.size():
		var lamp:OmniLight3D=lights[i]
		var gain:=dark*(1.-smoothstep(37.,62.,eye.distance_to(lamp.position)))
		lamp.visible=gain>.01 and (i==0 or quality.amount("lamps")>.32)
		if lamp.visible:lamp.light_energy=gain*(flame*2.5 if i==0 else .52)

# Only recover the local load-bearing deck when entering first-person view.
func floor_near(foot:Vector3):
	if not active or foot.distance_squared_to(ORIGIN)>270.*270.:return null
	var q:=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*.95,foot-Vector3.UP*.8,8)
	q.hit_back_faces=true
	var hit:=get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or hit.collider!=active.get_node("Walk") or hit.normal.y<.7:return null
	return hit.position.y
