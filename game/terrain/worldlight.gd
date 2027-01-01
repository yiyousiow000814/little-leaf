extends "res://kit/climate.gd"
## One weather rig for the entire map. The camera's position, not which pages
## happen to be in memory, controls how much local colour is visible.
class Palette extends "res://look/style.gd":
	const OUTER := 160.
	const INNER := 120.
	var zones := {}
	var neighbours := {}
	var local := ""
	var strength := 0.

	func signed_gap(here: Vector2, area: Rect2) -> float:
		var d := (here-area.get_center()).abs()-area.size*.5
		return d.max(Vector2.ZERO).length()+minf(0.,maxf(d.x,d.y))

	func follow(eye: Vector3, sky: ShaderMaterial):
		var here := Vector2(eye.x,eye.z)
		var weight := 0.
		var target := ""
		for key in zones:
			var area: Rect2 = zones[key]
			var amount := 1.-smoothstep(-INNER,OUTER,signed_gap(here,area))
			if amount <= 0.:
				continue
			# Nearby towns can be entirely inside a larger atlas rectangle.
			# Preserve their neutral cores without a seam at the survey edge.
			for neighbour in neighbours[key]:
				amount *= smoothstep(-115.,85.,signed_gap(here,neighbour))
			if amount > weight:
				weight = amount
				target = key
		if target == local and strength == weight:
			return
		local = target
		strength = weight
		last_hour = -1.
		var cover := 1.
		if local != "":
			cover = lerpf(1.,PLACES[local][13],strength)
		sky.set_shader_parameter("amount",cover)

	func at(time: float) -> Array:
		place = ""
		var baseline := super.at(time)
		if local.is_empty():
			return baseline
		place = local
		var regional := super.at(time)
		# Only fog and rain use the full green-grey harbour grade.
		if local=="fogport":
			var clear_day=smoothstep(6.,9.,time)*(1.-smoothstep(16.,19.,time))*(1.-smoothstep(.0,.35,maxf(last_rain,0.)))
			for j in [0,1,2,3,4,6,7,8,9,10,11]:
				regional[j]=lerp(regional[j],baseline[j],clear_day)
		for i in baseline.size():
			baseline[i] = lerp(baseline[i],regional[i],strength)
		return baseline


var palette := Palette.new()
var leaf_region:=Rect2()
var lane_paint:ShaderMaterial
var configured := false
var chart_active:=false
var chart_light:=OS.get_cmdline_user_args().has("--mai-light")
var world_lamps
var station_survey=preload("res://terrain/stations/trim.gd").enabled()
var last_eye := Vector3.INF
var weather

func install(world, places):
	setup(world.cam)
	palette.setup(self,"")
	leaf_region=places.regions.get("leaf",Rect2())
	for foliage in palette.foliage:
		foliage.set_shader_parameter("directional_gain",.47)
	for key in palette.PLACES:
		if places.regions.has(key):
			palette.zones[key] = places.regions[key]
			palette.neighbours[key] = []
			for other in places.regions:
				if palette.PLACES.has(other):
					continue
				if places.regions[key].grow(Palette.OUTER+85.).intersects(places.regions[other]):
					palette.neighbours[key].append(places.regions[other])
	# The atlas reserves batch 1 for glazing only. Share one evening uniform
	# across all subsequent page loads instead of retaining individual houses.
	places.materials[1] = palette.glass()
	lane_paint=places.materials[places.stone_lane.slot]
	palette.panes.append(lane_paint)
	var shop_glass := palette.glass()
	shop_glass.set_shader_parameter("shop_clarity",.46)
	places.materials[places.shop_start+4] = shop_glass
	world_lamps=preload("res://terrain/places/world_lamps.gd").new()
	add_child(world_lamps)
	world_lamps.install()
	preload("res://terrain/places/station_lights.gd").install(self)
	for slot in [0,1,2,3,5,6,7]:palette.bounce_targets.append(places.materials[places.shop_start+slot])
	for coat in places.materials:
		if coat is ShaderMaterial and coat.shader==places.SHELL_PAINT.SHELL and not coat in palette.bounce_targets:
			palette.bounce_targets.append(coat)
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	for source in [sun,moon]:
		source.directional_shadow_split_1 = .055
		source.directional_shadow_split_2 = .167
		source.directional_shadow_split_3 = .405
		# Interpolate adjacent sun/moon maps as the camera crosses a split.
		# A shop front can otherwise change shadow resolution in one frame.
		source.directional_shadow_blend_splits = true
		# Hold a consistent depth offset on oblique walls at world coordinates.
		source.shadow_bias = .16
		# The compatibility path needs its native normal offset to avoid banding.
		source.shadow_normal_bias = 2. if RenderingServer.get_current_rendering_method() == "gl_compatibility" else 1.15
		# PCSS loses contact on displaced terrain at world-map distances.
		# Keep filtered cascade edges, not the angular penumbra pass.
		source.light_angular_distance = 0.
		source.shadow_blur = 1.35
		get_node("/root/Quality").sun(source, 152.)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--hour="):hour = fposmod(arg.get_slice("=",1).to_float(),24.)
		if arg.begins_with("--rate="):rate = arg.get_slice("=",1).to_float()
		if arg.begins_with("--rain="):
			target_rain = clampf(arg.get_slice("=",1).to_float(),0.,1.)
			rain = target_rain
	var climate=preload("res://terrain/weather/calendar.gd").new()
	if climate.install(places,OS.get_cmdline_user_args()):weather=climate
	configured = true
	advance(0.)

func _process(delta):
	if weather:weather.advance(get_parent(),hour,rate*delta)
	tick_wind(delta)
	if ((weather and is_instance_valid(weather.storm) and weather.storm._raining) or camera.global_position != last_eye or hour != palette.last_hour or rate != 0.
			or rain > 0. or target_rain != rain or rain != palette.last_rain):
		advance(delta)

func advance(delta: float):
	if not configured:
		super.advance(delta)
		return
	var world = get_parent()
	last_eye = camera.global_position
	var floor_y: float = world.height_at(last_eye.x,last_eye.z,true)
	drops.ground_y = floor_y
	super.advance(delta)
	world_lamps.update(last_eye,hour)
	var altitude := maxf(0.,last_eye.y-floor_y)
	palette.follow(last_eye,sky_mat)
	palette.apply(self,altitude)
	if leaf_region.has_area():
		# Use the same solar direction on geometry, ground, clouds and water.
		# Ease into the southern arc over the town's survey margin.
		var gap=palette.signed_gap(Vector2(last_eye.x,last_eye.z),leaf_region)
		var clear=(1.-smoothstep(-120.,160.,gap))*smoothstep(7.,10.,hour)*(1.-smoothstep(15.,18.,hour))*(1.-smoothstep(.0,.5,rain))
		lane_paint.set_shader_parameter("afternoon",clear)
		if clear>0.:
			var ray=sun.global_basis.z
			ray=(ray+Vector3(ray.x*.78,0.,.16)*clear).normalized()
			sun.look_at(sun.global_position-ray,Vector3.UP)
			for receiver in receivers:receiver.set_shader_parameter("sun_dir",ray)
			sun.light_energy*=1.+1.33*clear
			env.ambient_light_color=env.ambient_light_color.lerp(Color("bba6c3"),.54*clear)
			env.tonemap_exposure*=1.+.053*clear
	# Dongcha afternoon. Match the southwest sun on the stalls, street and sky.
	var bazaar=(1.-smoothstep(32.,54.,Vector2(last_eye.x-10699.,last_eye.z-6871.).length()))*smoothstep(12.,15.4,hour)*(1.-smoothstep(15.8,18.,hour))*(1.-smoothstep(.0,.5,rain))
	if bazaar>0.:
		var west=sun.global_basis.z.lerp(Vector3(-.324,.515,.794),bazaar).normalized()
		sun.look_at(sun.global_position-west,Vector3.UP)
		for receiver in receivers:receiver.set_shader_parameter("sun_dir",west)
		lane_paint.set_shader_parameter("afternoon",bazaar)
		env.ambient_light_color=env.ambient_light_color.lerp(Color("b7b5e2"),.64*bazaar)
		env.tonemap_exposure*=1.+.096*bazaar
	var tea=(1.-smoothstep(42.,115.,Vector2(last_eye.x-7762.,last_eye.z-5035.).length()))*smoothstep(12.,15.4,hour)*(1.-smoothstep(15.8,18.,hour))*(1.-smoothstep(.0,.5,rain))
	if tea>0.:
		lane_paint.set_shader_parameter("afternoon",tea)
		var beam=sun.global_basis.z.lerp(Vector3(-.816,.54,-.208),tea).normalized()
		sun.look_at(sun.global_position-beam,Vector3.UP)
		for receiver in receivers:receiver.set_shader_parameter("sun_dir",beam)
		env.ambient_light_color=env.ambient_light_color.lerp(Color("b8b3d4"),tea*.58)
	var lake=(1.-smoothstep(46.,102.,Vector2(last_eye.x-5895.,last_eye.z-5864.).length()))*smoothstep(6.6,8.9,hour)*(1.-smoothstep(10.,13.,hour))*(1.-smoothstep(.0,.5,rain))
	if lake>0.:
		lane_paint.set_shader_parameter("afternoon",lake)
		var beam=sun.global_basis.z.lerp(Vector3(.646,.739,-.15),lake).normalized()
		sun.look_at(sun.global_position-beam,Vector3.UP)
		for receiver in receivers:receiver.set_shader_parameter("sun_dir",beam)
		env.ambient_light_color=env.ambient_light_color.lerp(Color("dfd9e8"),lake*.73)
	var landing=(1.-smoothstep(50.,106.,Vector2(last_eye.x-10096.,last_eye.z-8630.).length()))*smoothstep(7.,9.8,hour)*(1.-smoothstep(11.,14.,hour))*(1.-smoothstep(.0,.5,rain))
	if landing>0.:
		lane_paint.set_shader_parameter("afternoon",landing)
		var beam=sun.global_basis.z.lerp(Vector3(.482,.672,.562),landing).normalized()
		sun.look_at(sun.global_position-beam,Vector3.UP)
		for receiver in receivers:receiver.set_shader_parameter("sun_dir",beam)
		env.ambient_light_color=env.ambient_light_color.lerp(Color("ddd4e9"),landing*.71)
	# Fog fades at camera height above *local* terrain, keeping the mountain
	# streets in their own air. Atlas views must still show the archipelago.
	var survey := smoothstep(180.,1850.,altitude)
	# Use the same cooler air column for relief and architecture. Preserve
	# the regional fog in weather, at dusk and at night.
	var clear_day=smoothstep(6.8,9.,hour)*(1.-smoothstep(15.8,18.,hour))*(1.-smoothstep(0.,.35,rain))
	env.fog_light_color=env.fog_light_color.lerp(Color("aec1de"),.85*clear_day)
	env.fog_density *= (1.-survey)*lerpf(1.,.52,clear_day)
	if station_survey:preload("res://terrain/stations/daylight.gd").apply(self,last_eye,altitude,clear_day)
	if chart_light:
		# #740 A11. Validation launch only, never change normal daylight.
		chart_active=Vector2(last_eye.x,last_eye.z).distance_to(Vector2(7290.,8531.))<28. and absf(hour-14.)<.01 and rain==0.
		var pilot:=chart_active
		env.tonemap_mode=Environment.TONE_MAPPER_LINEAR if pilot else Environment.TONE_MAPPER_ACES
		env.adjustment_enabled=not pilot
		env.glow_hdr_threshold=.93 if pilot else .95
		if pilot:
			env.tonemap_exposure=1.
			env.ambient_light_color=Color("a69fb1")
			env.ambient_light_energy=1.
			sun.light_color=Color("fffeb2")
			sun.light_energy=.15
			env.fog_light_color=Color("dfe9f5")
			env.fog_density=1./620.
			env.glow_intensity=.45
	repaint_ground()

func repaint_ground():
	var world=get_parent()
	# Painted terrain and water already have sun baked into their pigment.
	# Keep the extra noon exposure of sun-facing facades off this pass.
	var direct := sun.light_color.srgb_to_linear()*palette.painted_sun_energy
	var fill := env.ambient_light_color.srgb_to_linear()*env.ambient_light_energy
	var night := moon.light_color.srgb_to_linear()*moon.light_energy
	# Painted surfaces carry their own light. Do not lose diffuse sky
	# when the thunder front turns off the sun.
	var overcast := rain*day
	var grade := fill.lerp(Color(fill.g,fill.g,fill.g),overcast*.62)*lerpf(.52,.635,overcast) + direct*.32 + night*.42
	var direction := sun.global_basis.z
	# Fade hill relief out at twilight before it switches to moonlight.
	var over := absf(day*2.-1.)
	direction = Vector3.UP.lerp(direction if day>.5 else -direction,over).normalized()
	for material in world.mats:
		paint_ground(material,direction,grade)
	for i in world.loaded:
		paint_ground(world.tiles[i].material_override,direction,grade)

func paint_ground(material, direction: Vector3, grade: Color):
	if chart_light:material.set_shader_parameter("chart_active",chart_active)
	material.set_shader_parameter("lightdir",direction)
	material.set_shader_parameter("sun_share",1.-rain*day)
	material.set_shader_parameter("world_tint",Vector3(grade.r,grade.g,grade.b))
	material.set_shader_parameter("world_mist",env.fog_light_color)
	material.set_shader_parameter("world_density",env.fog_density)
