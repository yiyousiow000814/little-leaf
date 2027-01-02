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
var wheat_region:=Rect2()
var day_regions:={}
var wheat_base:Array
var wheat_shadow:=false
var world_lamps
var station_survey=preload("res://terrain/stations/trim.gd").enabled()
var last_eye := Vector3.INF
var weather

func install(world, places):
	setup(world.cam)
	palette.setup(self,"")
	wheat_region=places.regions.get("wheat",Rect2())
	day_regions=places.regions
	wheat_base=palette.at(14.)
	get_node("/root/Quality").changed.connect(wheat_quality)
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
	palette.panes.append(places.materials[places.granary_slot])
	palette.panes.append(places.materials[places.granary_slot+1])
	var shop_glass := palette.glass()
	shop_glass.set_shader_parameter("shop_clarity",.46)
	places.materials[places.shop_start+4] = shop_glass
	world_lamps=preload("res://terrain/places/world_lamps.gd").new()
	add_child(world_lamps)
	world_lamps.preflight_b20_ground(world.get("oasis_b20_canyon_edge_clear")==true)
	world_lamps.install()
	if world_lamps.compat_slits:
		places.b20_shell=world_lamps.bind_b20_receiver(places.materials[0])
		palette.bounce_targets.append(places.b20_shell)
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
			or rain > 0. or target_rain != rain or rain != palette.last_rain or day_busy):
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
	var oasis_station=world.get_node_or_null("OasisStation")
	if oasis_station and oasis_station.station:world_lamps.bind_b20_station(oasis_station.station)
	world_lamps.update(last_eye,hour)
	var altitude := maxf(0.,last_eye.y-floor_y)
	palette.follow(last_eye,sky_mat)
	palette.apply(self,altitude)
	var station_gap:=palette.signed_gap(Vector2(last_eye.x,last_eye.z),Rect2(9279,7055,112,151))
	var station_weight:=1.-smoothstep(0.,85.,station_gap)
	var town:=0.
	if leaf_region.has_area():
		# Use the same solar direction on geometry, ground, clouds and water.
		# Ease into the southern arc over the town's survey margin.
		var gap=palette.signed_gap(Vector2(last_eye.x,last_eye.z),leaf_region)
		town=1.-smoothstep(0.,125.,gap)
		var clear=(1.-smoothstep(-120.,160.,gap))*smoothstep(7.,10.,hour)*(1.-smoothstep(15.,18.,hour))*(1.-smoothstep(.0,.5,rain))
		clear*=1.-town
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
	if wheat_region.has_area():
		wheat_light(station_weight,town)
	if station_weight>0.:
		# B36 north-west sun at 14:00, preserving dawn, dusk and weather.
		var high=station_weight*smoothstep(8.,14.,hour)*(1.-smoothstep(14.,17.,hour))
		var ray=sun.global_basis.z.lerp(Vector3(-.48,.695,-.535),high).normalized()
		sun.look_at(sun.global_position-ray,Vector3.UP)
		for receiver in receivers:receiver.set_shader_parameter("sun_dir",ray)
	day_colour(town)
	var grove=preload("res://look/grove.gd")
	var fronds=grove.fronds()
	fronds.set_shader_parameter("rain",rain)
	for leaves in [grove.material(),fronds,world.wilds.material if world.get("wilds") else null]:
		if leaves==null:continue
		leaves.set_shader_parameter("day_sky",wheat_fill())
		leaves.set_shader_parameter("sun_k",wheat_sun())
		leaves.set_shader_parameter("aces",env.tonemap_mode==Environment.TONE_MAPPER_ACES)
		leaves.set_shader_parameter("exposure",env.tonemap_exposure)
	repaint_ground()

# Scale the original time/weather curves by their clear 14:00 values.
# Re-evaluate after the palette resets the environment, even on region exit.
func wheat_light(station_weight:float,town:float):
	var gap:=palette.signed_gap(Vector2(last_eye.x,last_eye.z),wheat_region)
	var village:=1.-smoothstep(0.,100.,gap)
	# B36 shares the A11 daylight specification. Keep the village material
	# switches confined to wheat, and ease back to the town at the edge.
	var weight:=maxf(village,town)
	if weight==0. and not chart_active:return
	chart_active=weight>0.
	RenderingServer.global_shader_parameter_set("leaf_town",town)
	RenderingServer.global_shader_parameter_set("mai_cycle",Vector4(village,wheat_night(),dusk,rain))
	var quality=get_node("/root/Quality")
	env.ssao_enabled=station_weight<.99 and bool(quality.number("corners","on")) and quality.supported("corners")
	var fine:bool=chart_active and int(quality.number("shadows","atlas"))>=4096
	if fine!=wheat_shadow:
		wheat_shadow=fine
		RenderingServer.directional_soft_shadow_filter_set_quality(4 if fine else int(quality.number("shadows","soft")))
	env.tonemap_mode=Environment.TONE_MAPPER_LINEAR if village>0. else Environment.TONE_MAPPER_ACES
	env.adjustment_enabled=true
	env.adjustment_saturation=lerpf(1.10,1.,weight)
	env.adjustment_contrast=lerpf(1.03,1.,weight)
	env.glow_hdr_threshold=lerpf(.95,.93,weight)
	for source in [sun,moon]:
		var compact:=int(quality.number("shadows","cascades"))==2
		if compact:
			var detail:bool=fine and source==sun
			source.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if detail else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
			if not detail:source.directional_shadow_split_1=lerpf(.18,.075,weight)
		if source.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS:
			source.directional_shadow_split_1=lerpf(.055,.047,weight)
			source.directional_shadow_split_2=lerpf(.167,.100,weight)
			source.directional_shadow_split_3=lerpf(.405,.26,weight)
		if source==sun:
			# The connected world overrides kit/climate for distant terrain.
			var base_bias:=2. if RenderingServer.get_current_rendering_method()=="gl_compatibility" else 1.15
			source.shadow_normal_bias=lerpf(base_bias,1.6,weight)
		source.shadow_blur=lerpf(1.35,1.85,weight)
	# The sky palette caches by time. Restore the original sky at the
	# regional edge even when the clock is paused.
	var night:=weight*wheat_night()*(1.-rain)
	sky_mat.set_shader_parameter("top_col",palette.row[0].lerp(Color("0e1f55"),night))
	sky_mat.set_shader_parameter("rim_col",palette.row[2].lerp(Color("46629f"),night))
	if not chart_active:return
	env.tonemap_exposure*=lerpf(1.,1./wheat_base[12],weight)
	env.ambient_light_color*=Color.WHITE.lerp(Color("a69fb1")/wheat_base[8],weight)
	env.ambient_light_energy*=lerpf(1.,1./wheat_base[9],weight)
	sun.light_color*=Color.WHITE.lerp(Color("fffeb2")/wheat_base[6],weight)
	sun.light_energy*=lerpf(1.,.15/wheat_base[7],weight)
	env.fog_light_color=env.fog_light_color.lerp(Color("c9dcf0"),weight*day*(1.-rain))
	env.fog_density=lerpf(env.fog_density,.00038,weight*day*(1.-rain))
	env.glow_intensity*=lerpf(1.,.45/wheat_base[14],weight)
	env.tonemap_exposure=lerpf(env.tonemap_exposure,1.,night)
	env.ambient_light_color=env.ambient_light_color.lerp(Color("454f78"),night)
	env.ambient_light_energy=lerpf(env.ambient_light_energy,1.,night)
	moon.light_color=moon.light_color.lerp(Color("cfe0ff"),night)
	moon.light_energy=lerpf(moon.light_energy,.03,night)
	env.glow_intensity=lerpf(env.glow_intensity,.45,night)
	# The B36 materials and shot.gd both use ACES with 0.725 exposure.
	# Unlike A11, they undo that curve in before_tonemap().
	env.tonemap_exposure=lerpf(env.tonemap_exposure,.725,town)

# A11 的白天颜色，只在这几个地方、只在白天开。检查好一个地方就加一行。
# x 开多少（0 = 完全是旧的算法），y 曝光，z 是不是 ACES，w 傍晚
const DAY_COLOUR:=["fogport","dukou","huwei","qiaotou","dongcha","crane","cherry"]
# 原来没有 light() 的五个着色器。开着时加 DD_LIT，关了半秒（30 帧）就拿掉，变回 Godot 自己的光。一帧只换一个
const DAY_SWITCHED:Array[Shader]=[
	preload("res://town/shell.gdshader"),preload("res://terrain/places/street_stone.gdshader"),
	preload("res://terrain/places/distant.gdshader"),preload("res://terrain/hand/lime.gdshader"),
	preload("res://terrain/hand/snowgate.gdshader")]
const DAY_MARK:="#define DD_LIT\n"
var day_lit:=0
var day_shut:=0
var day_busy:=false # 还没换完，镜头不动也要继续走
func day_switch(on:bool)->bool:
	day_shut=0 if on else mini(day_shut+1,31)
	if on and day_lit<DAY_SWITCHED.size():
		var shader:=DAY_SWITCHED[day_lit]
		if not shader.code.begins_with(DAY_MARK):shader.code=DAY_MARK+shader.code
		day_lit+=1
	elif not on and day_shut>30 and day_lit>0:
		day_lit-=1
		DAY_SWITCHED[day_lit].code=DAY_SWITCHED[day_lit].code.trim_prefix(DAY_MARK)
	day_busy=day_lit<DAY_SWITCHED.size() if on else day_lit>0
	return day_lit==DAY_SWITCHED.size()

func day_off():
	for shader in DAY_SWITCHED:
		if shader.code.begins_with(DAY_MARK):shader.code=shader.code.trim_prefix(DAY_MARK)
	day_lit=0
	RenderingServer.global_shader_parameter_set("dd_look",Vector4(0.,.8,1.,0.))
	RenderingServer.global_shader_parameter_set("dd_grass",Vector3.ONE)
	RenderingServer.global_shader_parameter_set("dd_night",0.)

func day_colour(town:float):
	var here:=Vector2(last_eye.x,last_eye.z)
	var open:=0.
	var cherry:=0.
	for key in DAY_COLOUR:
		if day_regions.has(key):open=maxf(open,1.-smoothstep(0.,125.,palette.signed_gap(here,day_regions[key])))
	open*=smoothstep(7.,8.5,hour)*(1.-smoothstep(16.5,18.,hour))*(1.-smoothstep(0.,.35,rain))*(1.-town)
	if wheat_region.has_area():open*=smoothstep(0.,100.,palette.signed_gap(here,wheat_region))
	if not day_switch(open>0.):open=0.
	RenderingServer.global_shader_parameter_set("dd_look",Vector4(open,env.tonemap_exposure,1. if env.tonemap_mode==Environment.TONE_MAPPER_ACES else 0.,dusk))
	# 樱花小镇的草比别处浅，偏黄绿（设计图的草 #a9cb6c #c3da83 #8fb95f）
	if day_regions.has("cherry"):cherry=open*(1.-smoothstep(0.,125.,palette.signed_gap(here,day_regions["cherry"])))
	RenderingServer.global_shader_parameter_set("dd_grass",Vector3.ONE.lerp(Vector3(1.40,1.26,1.20),cherry))
	# 晚上墙和屋顶自己的底光。小叶镇和麦丘村已经有自己的，这里不加
	var own:=town
	if wheat_region.has_area():own=maxf(own,1.-smoothstep(0.,100.,palette.signed_gap(here,wheat_region)))
	RenderingServer.global_shader_parameter_set("dd_night",wheat_night()*(1.-own))

func wheat_night()->float:
	return 1.-smoothstep(5.,7.,hour)+smoothstep(17.,20.,hour)

func wheat_lamps()->float:
	return wheat_night()*smoothstep(4.5,5.,hour)*(1.-smoothstep(22.75,23.25,hour))

func wheat_fill()->Vector3:
	return Vector3(.115,.19,.40).lerp(Vector3.ONE,1.-wheat_night())

func wheat_sun()->Vector3:
	return Vector3.ONE.lerp(Vector3(1.,.72,.45),dusk).lerp(Vector3(.15,.22,.43),wheat_night())*(1.-rain)

func wheat_quality(_keys=[]):
	# The quality menu restores its filter before signalling a change.
	wheat_shadow=false
	if chart_active:advance(0.)

func _exit_tree():
	day_off()
	if chart_active:
		RenderingServer.global_shader_parameter_set("mai_cycle",Vector4.ZERO)
		RenderingServer.global_shader_parameter_set("leaf_town",0.)
	if wheat_shadow:
		var quality=get_node_or_null("/root/Quality")
		if quality:RenderingServer.directional_soft_shadow_filter_set_quality(int(quality.number("shadows","soft")))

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
	material.set_shader_parameter("chart_active",env.tonemap_mode==Environment.TONE_MAPPER_LINEAR)
	material.set_shader_parameter("lightdir",direction)
	material.set_shader_parameter("sun_share",1.-rain*day)
	material.set_shader_parameter("world_tint",Vector3(grade.r,grade.g,grade.b))
	material.set_shader_parameter("world_mist",env.fog_light_color)
	material.set_shader_parameter("world_density",env.fog_density)
