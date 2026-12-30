extends Node3D
var _climate_quality := preload("res://quality/access.gd").current()
## A single rig per loaded world. Time is in game hours, independent of rendering fps.
var legacy_sun := OS.get_cmdline_user_args().has("--legacy-look")
var hour := 14.0
var rate := 0.0
var target_rain := 0.0
var rain := 0.0
var env := Environment.new()
var sky_mat := ShaderMaterial.new()
var sun := DirectionalLight3D.new()
var moon := DirectionalLight3D.new()
var receivers := []
var lights := []
var panes := []
# XZ heading times force. One unit is fine weather, two is gale force.
var wind := Vector2(.85,.53)
var wind_time := 0.
var wind_manual := false
var storm_wind := Vector2.ZERO
var drops = preload("res://kit/rain.gd").new()
var camera:Camera3D
var day := 1.
var dusk := 0.

var weather_calendar
var _cloud_tile: ImageTexture
var _cloud_cells: ImageTexture
var _lamp_count := -1
var _lamp_eye := Vector3.INF
var _muted := {}

# Bake once on first use, then drift the maps with the original sky clock.
func configure_clouds():
	var detail := int(_climate_quality.number("weather","clouds"))
	sky_mat.set_shader_parameter("cloud_detail",detail)
	if detail!=0:return
	if not _cloud_tile:
		var noise := FastNoiseLite.new()
		noise.frequency=.022
		noise.fractal_octaves=4
		var image := noise.get_seamless_image(256,256)
		image.generate_mipmaps()
		_cloud_tile=ImageTexture.create_from_image(image)
		noise.noise_type=FastNoiseLite.TYPE_CELLULAR
		noise.cellular_return_type=FastNoiseLite.RETURN_DISTANCE
		noise.fractal_type=FastNoiseLite.FRACTAL_NONE
		noise.frequency=.034
		image=noise.get_seamless_image(256,256)
		image.generate_mipmaps()
		_cloud_cells=ImageTexture.create_from_image(image)
	sky_mat.set_shader_parameter("cloud_tile",_cloud_tile)
	sky_mat.set_shader_parameter("cloud_cells",_cloud_cells)

func _climate_setting(keys: Array):
	if "weather" in keys:configure_clouds()
	if "lamps" in keys:
		_lamp_count=-1
		_rank_lights()
		for row in lights:
			if is_instance_valid(row[0]):row[0].visible=row[0].light_energy>.01 and lamp_allowed(row[0])

func lamp_allowed(light:Light3D)->bool:
	return light.get_meta("town_pool_active",true) and not _muted.has(light)

# Keep every bulb and emissive window. Only cull illumination on the ground.
func _rank_lights():
	var fraction := float(_climate_quality.amount("lamps"))
	if fraction>=1.:
		_muted.clear()
		return
	if _lamp_count==lights.size() and _lamp_eye.distance_squared_to(camera.global_position)<.25:return
	_lamp_eye=camera.global_position
	_lamp_count=lights.size()
	_muted.clear()
	var nearest := []
	for row in lights:
		if is_instance_valid(row[0]) and row[0].is_inside_tree() and not row[0].has_meta("town_pool_active"):
			nearest.append([row[0].global_position.distance_squared_to(_lamp_eye),row[0]])
	nearest.sort_custom(func(a,b):return a[0]<b[0])
	for i in range(ceili(nearest.size()*fraction),nearest.size()):_muted[nearest[i][1]]=true


func _connect_weather():
	var world=get_parent()
	# Both district.gd and village.gd initialise info and preview after
	# setup(). The shared studio and the dedicated storm review run their
	# own weather and do not have the same district lifecycle.
	if not is_instance_valid(world) or world.get("sky")!=self:return
	if world.get("info")==null or world.get("preview")==null:return
	var args=OS.get_cmdline_user_args()
	if args.has("--shots") or args.has("--lapse"):return
	var calendar=preload("res://kit/thunder/calendar.gd").new()
	var review=world.preview or world!=get_tree().current_scene or args.has("--survey")
	if not calendar.configure(world.info,args,review):return
	weather_calendar=calendar
	weather_calendar.advance(world,hour,0.)

# Keep the wind clock independent of the accelerated sun and the rain timeline.
# Manual samples are absolute seconds so that a still camera can replay a gust.
func advance_wind(seconds:float):
	wind_time = seconds
	var flow := wind * (1. + rain)
	if not storm_wind.is_zero_approx():
		flow = storm_wind
	var detail := float(_climate_quality.level.weather > 0)
	RenderingServer.global_shader_parameter_set("leaf_breeze",Vector4(flow.x,flow.y,seconds,detail))

func tick_wind(delta:float):
	if not wind_manual:advance_wind(wind_time + delta)

func setup(view:Camera3D):
	advance_wind(0.)
	camera=view
	env.background_mode=Environment.BG_SKY
	env.sky=Sky.new()
	env.sky.process_mode=Sky.PROCESS_MODE_REALTIME
	env.tonemap_exposure=.85
	sky_mat.shader=preload("res://kit/sky.gdshader")
	configure_clouds()
	_climate_quality.changed.connect(_climate_setting)
	env.sky.sky_material=sky_mat
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode=Environment.TONE_MAPPER_ACES
	_climate_quality.air(env,true,true)
	env.ssao_radius=.81
	env.ssao_intensity=1.55
	env.glow_intensity=.21
	env.glow_hdr_threshold=1.18
	env.fog_enabled=true
	env.fog_density=.002
	env.fog_sky_affect=0.
	for light in [sun,moon]:
		add_child(light)
		_climate_quality.sun(light,80.)
		light.shadow_bias=.032
		light.shadow_normal_bias=.53
		light.light_angular_distance=.55
	add_child(drops)
	camera.environment=env
	receivers.append(sky_mat)
	_connect_weather.call_deferred()
	advance(0.)

func register_glass(mat:Material, power:float, offset:float=0.):
	if mat is StandardMaterial3D:mat.emission_enabled=true
	panes.append([mat,power,offset])

func register_light(light:Light3D,power:float,offset:float=0.):
	if not light.has_meta("quality_lamp"):_climate_quality.lamp(light,light.shadow_enabled,lights.is_empty())
	lights.append([light,power,offset])

func _process(delta):
	tick_wind(delta)
	advance(delta)

func advance(delta:float):
	if not is_instance_valid(camera):return
	if weather_calendar and delta>0.:weather_calendar.advance(get_parent(),hour,delta*rate)
	hour=fposmod(hour+delta*rate,24.)
	rain=move_toward(rain,target_rain,delta*.24)
	var phase=(hour-6.)*PI/12.
	# Keep azimuth continuous at noon, with a southerly arc.
	var v=Vector3(cos(phase)*(-.86 if legacy_sun else .86),sin(phase)*.84,sin(phase)*.44+cos(phase)*(.48 if legacy_sun else .30)).normalized()
	day=smoothstep(-.19,.18,v.y)
	dusk=smoothstep(-.25,-.02,v.y)*(1.-smoothstep(.015,.39,v.y))
	sun.look_at(sun.global_position-v,Vector3.UP)
	moon.look_at(moon.global_position+v,Vector3.UP)
	sun.light_energy=1.85*smoothstep(-.035,.33,v.y)*(1.-rain*.94)
	sun.light_color=Color("ffdfa7").lerp(Color("fff0d3"),day).lerp(Color("ff9454"),dusk)
	moon.light_color=Color("aacbfa")
	moon.light_energy=.34*(1.-smoothstep(-.37,-.008,v.y))*(1.-rain*.72)
	sun.visible=sun.light_energy>.002
	moon.visible=moon.light_energy>.002
	env.ambient_light_color=Color("99b6f5").lerp(Color("f5f6ff"),day).lerp(Color("ffcebd"),dusk*.57).lerp(Color("b6c9de"),rain*.54)
	env.ambient_light_energy=lerpf(.172,.39,day)-.06*rain
	env.fog_light_color=Color("54648c").lerp(Color("d6efff"),day).lerp(Color("ffa46a"),dusk*.52)
	env.fog_density=.0015+.007*rain
	env.fog_light_energy=lerpf(.22,1.,day)
	for m in receivers:
		m.set_shader_parameter("sun_dir",v)
		m.set_shader_parameter("daylight",day)
		m.set_shader_parameter("dusk",dusk)
		m.set_shader_parameter("rain",rain)
	var fade=clampf(1.-day+.18*dusk+rain*.19,0.,1.)
	for row in panes:
		var power=row[1]*smoothstep(.12+row[2],.62+row[2],fade)
		if row[0] is ShaderMaterial:row[0].set_shader_parameter("glow",power)
		else:row[0].emission_energy_multiplier=power
	_rank_lights()
	for row in lights:
		if not is_instance_valid(row[0]):continue
		row[0].light_energy=row[1]*smoothstep(.12+row[2],.62+row[2],fade)
		row[0].visible=row[0].light_energy>.01 and lamp_allowed(row[0])
	drops.set_weather(camera,rain,day,delta)
