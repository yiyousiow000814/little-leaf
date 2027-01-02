extends Node3D
var _scene_quality=preload("res://quality/access.gd").current()
# Original map metres (east, south, elevation), shifted to Café 12.
const OX = 8952.1
const OZ = 7078.9
const OH = 62.3
const FPS = 30
var walk=preload("res://station/walk.gd").new()
var sun=DirectionalLight3D.new()
var camera = Camera3D.new()
var meta
var meshes = {}
var fleet = []
var route = []
var running = false
var elapsed = 0.0
var traffic_time = 0.
var manual = false
var survey = false
var focus_x = OX
var orbit_angle = .18
var orbit_pitch = .65
var orbit_size = 65.
var probe = false
var simple = StandardMaterial3D.new()
var materials = {}
func finish(key):
	if key=="kit_glassdoor":return materials["glass"]
	if key.begins_with("inside_"):return materials["inside"]
	var part=key.get_slice("_",0)
	if part in materials:return materials[part]
	return materials["base"]
var rng = RandomNumberGenerator.new()

func load_bank(bank):
	var src = FileAccess.open("res://station/"+bank+".bin", FileAccess.READ)
	var size = src.get_32()
	var f = StreamPeerBuffer.new()
	f.data_array = src.get_buffer(src.get_length()-4).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	for j in f.get_u32():
		var key = f.get_utf8_string(f.get_u32())
		var n = f.get_u32()
		var m = f.get_u32()
		var data = []
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX] = f.get_data(n*12)[1].to_vector3_array()
		data[Mesh.ARRAY_NORMAL] = f.get_data(n*12)[1].to_vector3_array()
		data[Mesh.ARRAY_COLOR] = f.get_data(n*16)[1].to_color_array()
		data[Mesh.ARRAY_INDEX] = f.get_data(m*4)[1].to_int32_array()
		var mesh = ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		mesh.surface_set_material(0,finish(key) if bank!="willow" else simple)
		meshes[key] = mesh
		if bank != "willow" and not key.begins_with("kit_"):
			place(key,self)

func place(key,parent):
	var node = MeshInstance3D.new()
	node.mesh = meshes[key]
	node.name = key
	if key.begins_with("pave") or key.begins_with("lawn") or key.begins_with("asphalt"):
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node

func _street_detail(_keys:Array):
	for part in ["pave","asphalt","lawn"]:
		materials[part].set_shader_parameter("ground_layers",_scene_quality.number("scenery","ground"))

func _ready():
	survey = OS.get_cmdline_user_args().has("--survey")
	probe = OS.get_cmdline_user_args().has("--probe")
	_scene_quality.screen(get_viewport())
	add_child(camera)
	camera.keep_aspect = Camera3D.KEEP_WIDTH
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.far = 550
	camera.current = true
	var env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sky=ProceduralSkyMaterial.new()
	sky.sky_top_color=Color("519ace")
	sky.sky_horizon_color=Color("ffefcf")
	sky.sky_curve=.226
	sky.ground_horizon_color=Color("ffefcf")
	env.sky.sky_material=sky
	env.background_color = Color("d2e9dc")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("d7e4ff")
	var enhanced = RenderingServer.get_current_rendering_method() == "forward_plus"
	env.ambient_light_energy = .697 if enhanced else .60
	_scene_quality.air(env, enhanced, enhanced)
	env.ssao_radius = 1.62
	env.ssao_power = 1.55
	env.ssao_intensity = 2.77
	if enhanced:
		env.glow_intensity = .52
		env.glow_bloom = .074
		env.adjustment_enabled = true
		env.adjustment_saturation = 1.082
		env.adjustment_contrast = 1.053
		env.fog_enabled = true
		env.fog_mode = Environment.FOG_MODE_DEPTH
		env.fog_depth_begin = 152.
		env.fog_depth_end = 269.
		env.fog_density = .32
		env.fog_light_color = Color("ffe4c1")
	camera.environment = env
	add_child(sun)
	sun.light_energy = 1.27 if enhanced else .153
	sun.light_color = Color("ffe1ae")
	sun.shadow_enabled = true
	sun.shadow_opacity = .87
	sun.light_angular_distance = 1.85 if enhanced else 0.
	_scene_quality.sun(sun, 240.)
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.shadow_bias = .029
	sun.shadow_normal_bias = .81
	sun.look_at_from_position(Vector3(-64,72,43),Vector3.ZERO)
	simple.vertex_color_use_as_albedo = true
	simple.vertex_color_is_srgb = true
	simple.cull_mode = BaseMaterial3D.CULL_DISABLED
	simple.roughness = .93
	simple.metallic_specular = .17
	var shader=Shader.new()
	shader.code=FileAccess.get_file_as_string("res://station/street.gdshader")
	for part in ["base","pave","asphalt","lawn","stream","foliage","inside"]:
		var mat=ShaderMaterial.new()
		mat.shader=shader
		mat.set_shader_parameter("kind",materials.size())
		materials[part]=mat
	_scene_quality.changed.connect(_street_detail)
	_street_detail([])
	var glaze=ShaderMaterial.new()
	glaze.shader=Shader.new()
	glaze.shader.code=FileAccess.get_file_as_string("res://station/glass.gdshader")
	materials["glass"]=glaze
	meta = JSON.parse_string(FileAccess.get_file_as_string("res://station/street.json"))
	route = meta.street["线形"].duplicate()
	route.reverse()
	load_bank("street")
	load_bank("rooms")
	load_bank("willow")
	add_child(walk)
	walk.build(self)
	if OS.get_cmdline_user_args().has("--walktest"):
		get_tree().quit(walk.test())
		return
	for p in meta.props:
		var obj = place(p[0],self)
		obj.position = Vector3(p[1],p[3],p[2])
		obj.rotation.y = p[4]
		obj.scale = Vector3.ONE*p[5]
	var font = SystemFont.new()
	font.font_names = PackedStringArray(["Georgia","Microsoft YaHei"])
	font.font_weight = 700
	var zh = SystemFont.new()
	zh.font_names = PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC"])
	zh.font_weight = 700
	for p in meta.labels:
		var label = Label3D.new()
		label.font = zh if p[4].unicode_at(0)>256 else font
		label.text = p[4]
		label.font_size = 96
		label.pixel_size = p[5]/96.
		label.outline_size = 0
		label.modulate = Color(p[6])
		label.position = Vector3(p[0],p[2],p[1])
		label.rotation.y = p[3]
		add_child(label)
	rng.seed = 740
	var types = ["bus1","car3","car52","car20","car5","car11","car18","car31","car1","car8","bus3"]
	for dir in [1,-1]:
		var rank := 0
		for j in 22:
			var key = types[(j+(0 if dir==1 else 4))%types.size()]
			var body = Node3D.new()
			add_child(body)
			var wheels = []
			place(key+"_body",body)
			for i in 4:
				var k = key+"_w"+str(i)
				var wh = place(k,body)
				var at = meta.vehicles[k]
				wh.position = Vector3(at[0],at[1],at[2])
				wheels.append(wh)
			var sc = 1.5 if key.begins_with("bus") else 1.78
			# Keep buses and both directions on their exact schedules. A
			# coprime stride interleaves the decorative cars on each lane.
			var priority := -1
			if not key.begins_with("bus"):
				priority = (rank*7 + (0 if dir>0 else 3))%18
				rank += 1
			fleet.append([body,wheels,dir,8806.+j*47.+rng.randf_range(-8.,8.)+dir*8.,sc,priority])
	var args=OS.get_cmdline_user_args()
	if args.has("--fronts"):
		fronts.call_deferred()
		return
	if args.has("--visit") or args.has("--doors") or args.has("--sample") or args.has("--sampledoors"):
		walk.route(args.has("--doors") or args.has("--sampledoors"))
		probe=args.has("--sample") or args.has("--sampledoors")
	if survey or probe or walk.visits or args.has("--record"):
		capture.call_deferred()
	else:
		running = true
		pose(0.)

func lane(x):
	var i = clampi(floori((x-route[0][0])/10.),0,route.size()-2)
	while i<route.size()-2 and x>route[i+1][0]:i+=1
	while i>0 and x<route[i][0]:i-=1
	var a = route[i]
	var b = route[i+1]
	var t = (x-a[0])/(b[0]-a[0])
	return Vector3(x-OX,lerp(a[2],b[2],t)-OH,lerp(a[1],b[1],t)-OZ)

func traffic(t):
	var limit := ceili(18*_scene_quality.amount("crowd"))
	for car in fleet:
		var dir = car[2]
		var speed = 7.35 if dir>0 else 6.65
		var x = 8211.+fposmod(car[3]+dir*t*speed-8211.,1074.)
		# No route wrap in the continuous aerial take or in the station close-up.
		var start = 8211.+fposmod(car[3]-8211.,1074.)
		var end = start+dir*speed*(64. if survey else 5.)
		car[0].visible = car[5] < limit and not survey and (t>=5. or (end>8211. and end<9285.))
		if not car[0].visible:continue
		var f = (lane(x+2.45)-lane(x-2.45)).normalized()*dir
		var pos = lane(x)+f.cross(Vector3.UP).normalized()*-3.94
		pos.y = lane(pos.x+OX).y+.025
		car[0].transform = Transform3D(Basis.looking_at(f,Vector3.UP).scaled(Vector3.ONE*car[4]),pos)
		for wh in car[1]:
			wh.rotation.x = -speed*t/max(.12,wh.position.y*car[4])

# Seconds, initial and final camera aims (map x,y,elevation, yaw, pitch, width).
const TOUR = [
	[5,[9281,7109,74,-63,32,82],[9296,7114,74,-86,24,44]],
	[5,[9165,7111,73,161,37,56],[9143,7110,72,174,38,48]],
	[6,[9058,7130,72,211,31,44],[9030,7110,69,192,36,47]],
	[5,[9006,7108,66,194,34,43],[8985,7109,65,172,34,40]],
	[5,[8772,7124,61,42,42,75],[8803,7124,62,28,37,65]],
	[5,[8886,7118,62,198,26,33],[8896,7121,61.5,169,18,23]],
	[8,[8896,7108,63,-23,39,56],[8952,7093,66,-9,33,42]],
	[5,[8952,7092,65.4,-19,12,23],[8954,7092,65.1,8,9,16]],
	[6,[8952,7091,67,14,37,48],[8952,7099,67,31,40,88]],
]
func pose(t):
	traffic(traffic_time if running else t)
	if survey:
		orbit_size = 157.
		orbit_angle = .09
		orbit_pitch = .982
		focus_x = lerpf(9262.,8246.,t/64.)
		frame_street()
		return
	for shot in TOUR:
		if t >= shot[0]:
			t-=shot[0]
			continue
		var u = t/shot[0]
		var a = []
		for i in 6:a.append(lerpf(shot[1][i],shot[2][i],u))
		var center = Vector3(a[0]-OX,a[2]-OH,a[1]-OZ)
		var yaw = deg_to_rad(a[3])
		var pitch = deg_to_rad(a[4])
		var off = Vector3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch))
		camera.size = a[5]
		if shot == TOUR[7] or shot == TOUR[5]:
			camera.projection = Camera3D.PROJECTION_PERSPECTIVE
			camera.near = .2
			var dist = 18.5 if shot == TOUR[7] else 14.
			camera.fov = rad_to_deg(2.*atan(a[5]*.5/dist))
			camera.look_at_from_position(center+off*dist,center)
		else:
			camera.projection = Camera3D.PROJECTION_ORTHOGONAL
			camera.near = 2.
			camera.look_at_from_position(center+off*142.,center)
		return

func frame_street():
	var c = lane(focus_x)+Vector3.UP*4.3
	var off = Vector3(sin(orbit_angle)*cos(orbit_pitch),sin(orbit_pitch),cos(orbit_angle)*cos(orbit_pitch))
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.near = 1.
	camera.size = orbit_size
	camera.look_at_from_position(c+off*142.,c)

func _unhandled_input(ev):
	if not running:return
	if walk.input(ev):return
	if ev is InputEventKey and ev.pressed and not ev.echo:
		if ev.keycode == KEY_SPACE:manual = not manual
		if ev.keycode == KEY_HOME:
			manual = true
			focus_x = OX
			orbit_angle = .18
			orbit_pitch = .65
			orbit_size = 65.
		if ev.keycode == KEY_ESCAPE:get_tree().quit()
	if manual and ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:orbit_size = maxf(25.,orbit_size*.88)
		if ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:orbit_size = minf(164.,orbit_size*1.13)
	if manual and ev is InputEventMouseMotion and ev.button_mask & MOUSE_BUTTON_MASK_LEFT:
		orbit_angle -= ev.relative.x*.006
		orbit_pitch = clampf(orbit_pitch+ev.relative.y*.003,.52,1.38)

func _process(delta):
	if running:
		traffic_time += delta
		elapsed = fposmod(elapsed+delta,50.)
		if walk.active:
			traffic(traffic_time)
			walk.process(delta)
		elif manual:
			focus_x = clampf(focus_x+Input.get_axis("ui_left","ui_right")*delta*orbit_size*.5,8210.,9287.)
			traffic(traffic_time)
			frame_street()
		else:pose(elapsed)
func fronts():
	for car in fleet:car[0].visible=false
	# Elevation sheet isolates the street façades from rear-alley scenery.
	for obj in get_children():
		if str(obj.name).begins_with("town_"):obj.visible=false
	var out=OS.get_environment("CAFE_OUT")
	for h in meta.houses:
		if h.street!="站前街":continue
		var p=walk.buildings[int(h.id)]
		camera.size=maxf(p.width*1.312,42.25)
		var center=p.root.to_global(Vector3(0,7.818,p.depth*.5-2.8))
		var v=p.root.global_basis*Vector3(.153,.304,1.).normalized()
		camera.look_at_from_position(center+v*32.,center)
		camera.near=15.
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_jpg(out+"/shop%02d.jpg"%int(h.number),.965)
	get_tree().quit()

func capture():
	var out = OS.get_environment("CAFE_OUT")
	var frames = []
	var fi=0
	for shot in TOUR:
		var n=shot[0]*FPS
		if probe:frames.append_array([fi,fi+n/2,fi+n-1])
		else:frames.append_array(range(fi,fi+n))
		fi+=n
	if walk.visits:
		fi=0
		frames.clear()
		for seq in walk.scenes:
			var n=int(walk.duration_of(seq[1])*FPS)
			if probe:
				frames.append_array(range(fi+n-1,fi+n) if walk.all_doors else range(fi,fi+n,45))
			else:frames.append_array(range(fi,fi+n))
			fi+=n
	if survey:frames = range(64*FPS) if not probe else range(0,64*FPS,120)
	var last=-1
	for i in frames:
		if walk.visits:
			if probe:
				for t in range(last+1,i):walk.shot(float(t)/FPS)
				last=i
			traffic(float(i)/FPS)
			walk.shot(float(i)/FPS)
		else:pose(float(i)/FPS)
		await RenderingServer.frame_post_draw
		var img = get_viewport().get_texture().get_image()
		var prefix=("d" if walk.all_doors else "w") if walk.visits else ("r" if survey else "")
		var err=img.save_jpg(out+"/"+prefix+"%05d.jpg"%i,.969)
		if err!=OK:
			get_tree().quit(1)
			return
		if i%150==0:print("frame ",i," ",img.get_size())
	print("recorded ",frames.size()," blocked ",walk.failed," duration frames ",fi)
	get_tree().quit()
