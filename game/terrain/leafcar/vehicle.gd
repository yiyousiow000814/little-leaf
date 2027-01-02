extends Node3D
## Station Street car and its parked village variants. Per-instance controls, shared baked meshes.
const DIR:="res://terrain/leafcar/"
const COAT=preload("res://terrain/leafcar/finish.gdshader")
const WINDOW=preload("res://terrain/leafcar/pane.gdshader")
const INK=preload("res://terrain/leafcar/ink.gdshader")
const SHADE=preload("res://terrain/leafcar/source/材质/影子.gdshader")
static var catalogue:={}
static var info:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(DIR+"source/车.json"))
var parts:={}
var finishes:=[]
var tier:=-1
var openings:=Vector4.ZERO
var goal:=Vector4.ZERO
var lamps:=Vector4.ZERO
var blink:=Vector2.ZERO
var roll:=0.
var steer:=0.
var outgoing:=[]
var transition:=1.
var masks:=[]
var plaques:=[]
var lamps_auto:=true
var sky
var beams:=[]
var daylight:=-1.
var override_tier:=-1
var fixed:=false
var fleet_paint:=Color.TRANSPARENT
var registration:=3427

static func mesh_set(level:int)->Dictionary:
	if catalogue.has(level):return catalogue[level]
	var src:ArrayMesh=load(DIR+"car%d.res"%level)
	var bank:={}
	for i in src.get_surface_count():
		var piece:=ArrayMesh.new()
		piece.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,src.surface_get_arrays(i))
		bank[src.surface_get_name(i)]=piece
	catalogue[level]=bank
	return bank

func _ready():
	var initial:=override_tier
	if initial<0:
		var cam=get_viewport().get_camera_3d()
		var d=global_position.distance_to(cam.global_position) if cam else 0.
		initial=2 if d>44. else (1 if d>16. else 0)
	set_lod(initial)
	for end in [1.,-1.]:
		var plate:=Label3D.new()
		plate.layers=2
		plate.position=Vector3(0,.40,1.653 if end>0 else -1.665)
		plate.rotation.y=0 if end>0 else PI
		preload("res://quality/access.gd").current().distance(plate,"scenery",0.,20.)
		plate.font_size=64
		plate.pixel_size=.00160
		plate.outline_size=0
		plate.modulate=Color("fbf6e6")
		plate.double_sided=false
		plate.shaded=true
		add_child(plate)
		plaques.append(plate)
		var light:=SpotLight3D.new()
		light.position=Vector3(.527*end,.747,-1.67)
		light.spot_range=8.
		light.spot_angle=30.
		light.light_color=Color("ffedc9")
		light.light_energy=.68
		light.rotation.x=-.14
		light.visible=false
		add_child(light)
		beams.append(light)
	locale()
	update_lights()

func _notification(what):
	if what==NOTIFICATION_TRANSLATION_CHANGED and is_inside_tree():locale()

func locale():
	for plaque in plaques:
		plaque.text=("叶" if TranslationServer.get_locale().begins_with("zh") else "LF")+" %04d"%registration

func fade(t:float):
	transition=t
	for f in masks:f.set_shader_parameter("fade_pair",Vector2(t,0.))
	for pair in outgoing:
		pair[0].set_shader_parameter("fade_pair",Vector2(t,1.))
		if t>=1.:
			for item in pair[1]:item.queue_free()
	if t>=1.:outgoing.clear()

func set_lod(level:int):
	if tier==level:return
	tier=level
	fade(1.)
	var old=parts.values()
	for f in masks:
		outgoing.append([f,old])
		old=[]
	masks.clear()
	parts.clear()
	finishes.clear()
	daylight=-1.
	var bank:=mesh_set(level)
	var ink:=ShaderMaterial.new()
	ink.shader=INK
	if tier==0:masks.append(ink)
	ink.set_shader_parameter("w",.00028)
	var shade:=ShaderMaterial.new()
	shade.shader=SHADE
	for k in bank:
		var mi:=MeshInstance3D.new()
		mi.name=k
		mi.layers=2
		mi.mesh=bank[k]
		var a=info["件"][k.replace("钳_","轮_").trim_prefix("镜")]["轴心"]
		mi.position=Vector3(a[0],a[1],a[2])
		add_child(mi)
		parts[k]=mi
		var glass:bool=k.begins_with("玻璃")
		mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if k.begins_with("镜"):
			var mirror:=StandardMaterial3D.new()
			mirror.albedo_color=Color("e1eff2")
			mirror.roughness=.045
			mirror.metallic=1.
			mi.material_override=mirror
			continue
		var finish:=ShaderMaterial.new()
		finish.shader=WINDOW if glass else COAT
		if glass:
			finish.set_shader_parameter("part_at",mi.position)
			finish.set_shader_parameter("solid",float(level==2))
		else:
			finish.set_shader_parameter("part_at",mi.position)
			finish.set_shader_parameter("is_wheel",float(k.begins_with("轮")))
			if level==0:finish.next_pass=ink
			var occluder:=MeshInstance3D.new()
			occluder.mesh=mi.mesh
			occluder.material_override=shade
			occluder.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			mi.add_child(occluder)
		mi.material_override=finish
		finishes.append(finish)
		masks.append(finish)
	if outgoing:fade(0.)
	pose()
	update_lights()

func pose():
	for k in parts:
		var m:MeshInstance3D=parts[k]
		match k.trim_prefix("玻璃_").trim_prefix("镜"):
			"门_右":_hinge(m,1.,openings.x)
			"门_左":_hinge(m,-1.,openings.y)
			"引擎盖":m.rotation.x=openings.z*1.12
			"尾门":m.rotation.x=-openings.w*1.48
			"方向盘":m.basis=Basis(Vector3(0,.4392,.8984).normalized(),steer*6.)
		if k.begins_with("轮_") or k.begins_with("钳_"):
			var yaw:=0.
			if k.contains("前") and absf(steer)>.0001:
				var side:=.6725 if k.ends_with("右") else -.6725
				yaw=atan(2.13/(2.13/tan(steer)+side))
			m.basis=Basis(Vector3.UP,yaw)
			if k.begins_with("轮_"):m.basis*=Basis(Vector3.RIGHT,roll)

func drive(metres:float,angle:float):
	steer=clampf(angle,-.41,.41)
	roll=fposmod(roll-metres/.285,TAU)
	pose()

func update_lights():
	var sun:=float(sky.day) if sky else 1.
	daylight=sun
	if lamps_auto:
		lamps.x=1.-smoothstep(.11,.39,sun)
		lamps.y=lamps.x*.68
		lamps.w=maxf(openings.x,openings.y)
	for m in finishes:
		m.set_shader_parameter("day_sky",Vector3(.09,.14,.32).lerp(Vector3.ONE,sun))
		m.set_shader_parameter("day_ground",Vector3(.105,.085,.15).lerp(Vector3.ONE,sun))
		m.set_shader_parameter("evening",1.-sun)
		if m.shader==COAT:
			if fleet_paint.a>0.:m.set_shader_parameter("fleet_paint",fleet_paint)
			m.set_shader_parameter("lamps",lamps)
			m.set_shader_parameter("blink",blink)
	for l in beams:l.visible=lamps.x>.5 and tier==0

func _process(dt):
	if fixed:return
	if outgoing:fade(minf(1.,transition+dt*4.))
	var cam:=get_viewport().get_camera_3d()
	if cam and override_tier<0:
		var d:=cam.global_position.distance_to(global_position)
		var next:=tier
		if d<15. or openings!=Vector4.ZERO or goal!=Vector4.ZERO:next=0
		elif d>48.:next=2
		elif (tier==2 and d<41.) or (tier==0 and d>18.):next=1
		set_lod(next)
	var changed:=false
	if openings!=goal:
		for i in 4:openings[i]=move_toward(openings[i],goal[i],dt*1.6)
		pose()
		changed=true
	if changed or (sky and absf(daylight-sky.day)>.002):update_lights()

func _hinge(node:Node3D,side:float,value:float):
	var angle:=value*1.16
	node.rotation.y=side*angle
	node.position=Vector3(side*(.772-.0783*cos(angle)),.90,-1.045+.0783*sin(angle))
