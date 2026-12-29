extends RefCounted
var _scene_quality=preload("res://quality/access.gd").current()

var sun
var lights=[]
var paints=[]
var sky=ShaderMaterial.new()
var spray=ShaderMaterial.new()
var drops=MultiMeshInstance3D.new()
var film=0.
var puddles=0.
var dark=1.
var rain=0.
var elapsed=0.
var lamps=1.

func setup(scene):
	var grates=PackedVector2Array()
	for entry in scene.survey.positions:
		if entry[0]=="lamp":
			var bulb=OmniLight3D.new()
			bulb.position=Vector3(entry[1],entry[3]+(1.98 if absf(entry[1]-5860.66)<.05 else 2.90),entry[2])
			bulb.light_color=Color("ffbd73")
			bulb.omni_range=7.6
			bulb.light_energy=0.
			bulb.distance_fade_enabled=true
			bulb.distance_fade_begin=52.
			bulb.distance_fade_length=14.
			lights.append(bulb)
			scene.add_child(bulb)
			scene.street_lamps.append(bulb)
		if entry[0]=="grate":
			grates.append(Vector2(entry[1]-5680.,entry[2]-15780.))
	scene.lamp_eye=Vector3.INF
	print("Storm drains ",grates.size()," lamps ",lights.size())
	for node in scene.get_children():
		if node is DirectionalLight3D:sun=node
		if node is MeshInstance3D:
			var mat=node.material_override
			if mat is ShaderMaterial and mat.shader==scene.PAINT and not paints.has(mat):
				paints.append(mat)
				mat.set_shader_parameter("drains",grates)
				mat.set_shader_parameter("dynamic_sun",true)
	sky.shader=preload("res://shell/coastal_sky.gdshader")
	sky.set_shader_parameter("grain",scene.fields[5])
	scene.cam.environment.sky.sky_material=sky
	_scene_quality.changed.connect(_cloud_detail)
	_cloud_detail([])
	scene.cam.environment.sky.process_mode=Sky.PROCESS_MODE_REALTIME
	_scene_quality.air(scene.cam.environment,true,true,true)
	var m=MultiMesh.new()
	m.transform_format=MultiMesh.TRANSFORM_3D
	m.use_custom_data=true
	m.mesh=QuadMesh.new()
	m.instance_count=17800
	var random=RandomNumberGenerator.new()
	random.seed=1188
	for i in m.instance_count:
		m.set_instance_transform(i,Transform3D(Basis(),24.*Vector3(random.randf(),random.randf(),random.randf())))
		m.set_instance_custom_data(i,Color(random.randf(),random.randf(),random.randf()))
	drops.multimesh=m
	drops.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drops.custom_aabb=AABB(Vector3(5400.,-10.,15700.),Vector3(800.,90.,650.))
	spray.shader=preload("res://shell/shower.gdshader")
	drops.material_override=spray
	_scene_quality.scatter(drops,"weather")
	scene.add_child(drops)

func _cloud_detail(_keys:Array):
	sky.set_shader_parameter("cloud_layers",_scene_quality.number("weather","clouds"))

func advance(dt,amount):
	elapsed+=dt
	rain=move_toward(rain,amount,dt*.37)
	film=clampf(film+dt*(.43*rain-.039),0.,1.)
	puddles=clampf(puddles+dt*(.17*rain*film-.077*(1.-rain)),0.,1.)

func draw(scene,hour):
	var angle=(hour-6.)*PI/12.
	var altitude=sin(angle)
	var daylight=smoothstep(-.16,.30,altitude)
	dark=1.-daylight
	if scene.pearl:scene.pearl.illuminate(dark)
	var gold=1.-smoothstep(.0,.48,absf(altitude))
	var direction=Vector3(cos(angle),altitude,.44).normalized()
	lamps=maxf(smoothstep(.16,.82,dark),rain*.8)
	sun.basis=Basis.looking_at(-direction if altitude>=0. else direction,Vector3.UP)
	sun.light_energy=(1.62*maxf(altitude,0.)**.42+.187*dark*smoothstep(0.,.35,-altitude))*(1.-.79*rain)
	sun.light_color=Color("84afff").lerp(Color("ffe4bc").lerp(Color("ff9c58"),gold),daylight)
	var env=scene.cam.environment
	env.ambient_light_color=Color("94b9ff").lerp(Color("e2eaff").lerp(Color("ffbfaf"),gold*.73),daylight)
	env.ambient_light_energy=lerpf(.195,.524,daylight)
	env.glow_intensity=.3+.37*dark
	env.glow_bloom=.017+.023*dark
	sky.set_shader_parameter("solar",direction)
	sky.set_shader_parameter("daylight",daylight)
	sky.set_shader_parameter("warmth",gold)
	sky.set_shader_parameter("rain",rain)
	sky.set_shader_parameter("seconds",elapsed)
	for bulb in lights:bulb.light_energy=lamps*3.3
	for mat in paints:
		mat.set_shader_parameter("twilight",dark)
		mat.set_shader_parameter("storm",Vector4(rain,film,puddles,elapsed))
	scene.tide.set_shader_parameter("twilight",dark)
	drops.visible=rain>.001
	spray.set_shader_parameter("seconds",elapsed)
	spray.set_shader_parameter("rain",rain)
	scene.weather(elapsed)
