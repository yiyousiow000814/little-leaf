extends RefCounted
## Isolated orthographic character layer. The cafe renderer still owns ordering.
# Match the 3D cast across all roles. Keep world contacts in authoring units.
const AUTHOR_SCALE := .91
const PREVIOUS_SCALE := AUTHOR_SCALE * 1.15
const CHARACTER_SCALE := PREVIOUS_SCALE * 1.15
# Reserve headroom for raised ears without changing the ground origin.
const FRAME := 144.0
const PIVOT := Vector2(FRAME*.5,122)
const REGION := Rect2(-PIVOT,Vector2.ONE*FRAME)
const BASE_SIZE := 256
const MAX_SIZE := 2304
const BUCKET := 256
var pickup_surface := -1
var view := SubViewport.new()
var actor:Node3D
var cast_role:String
var skeleton:Skeleton3D
var brush:MeshInstance3D
var tray:Node3D
var cup:Node3D
var pose := {}
var breathing_ready:=false
var body_index:=-1
var head_index:=-1
var joint_names:Array[String]=[]
var clear_brush:=false
var previous := {}
var last_clip := ""
var stepping_off := false
var switched := 0.0
var last_time := -1.0
var angle := 0.0

const CREW := "res://assets/furniture/kitchen/crew/"
const SPECIES := ["rabbit","fox","bear"]
var last_seen := 0
var props := {}
var overlay:SubViewport

var held:Node3D
var item := ""
var pool_key:=""
var uniform:MeshInstance3D

# Per-rig visual clocks only. Never advance service RNG or store visual events in saves.
var face:MeshInstance3D
var _random=RandomNumberGenerator.new()
var _blink_at=-1.0
var _next_glance=0.0
func glance_due(now:float)->bool:
	if now<_next_glance:return false
	_next_glance=now+_random.randf_range(3.6,7.4)
	return true

var _look_at=0.0
var _look_side=1.0
var _look_hold=0.0
var _look_strength=0.0
var _attending=false
var _in_chair=false
var _tail_at=0.0
var _tail_speed=1.0
var _tail_amplitude=0.0
var _tip_only=false
var _last_lift=-10.0

func _look(now:float,side:float,strength:float):
	_look_at=now
	_look_side=side
	_look_strength=strength
	_look_hold=_random.randf_range(.76,1.36)

func expression(joints:Dictionary,now:float,rest:float,watch:float,reduced:bool,standing:=false):
	if _blink_at<0 or now>=_blink_at+.15:
		_blink_at=now+_random.randf_range(1.75,5.4)
	var dt=now-_blink_at
	var closed=smoothstep(-.075,0.0,dt)*(1.0-smoothstep(.024,.14,dt))
	var sitting=rest>.96 and not reduced
	if sitting and watch!=0.0 and not _attending:
		_look(now,signf(watch),clampf(absf(watch),.14,.52))
	elif sitting and not _in_chair:
		_look(now+.38,1.0 if _random.randf()>.5 else -1.0,.25)
	elif sitting and now>_look_at+_look_hold+1.0:
		_look(now+_random.randf_range(.45,2.9),-_look_side,_random.randf_range(.13,.40))
	_attending=sitting and watch!=0.0
	_in_chair=sitting
	var t=now-_look_at
	var ear=(smoothstep(0,.16,t)-smoothstep(.2,.55,t)) if sitting else 0.0
	var echo=(smoothstep(.12,.33,t)-smoothstep(.34,.70,t)) if sitting else 0.0
	face.set_blend_shape_value(0,closed)
	face.set_blend_shape_value(1,ear if _look_side>0 else echo*.39)
	face.set_blend_shape_value(2,ear if _look_side<0 else echo*.39)
	if rest>0 and not reduced:
		var focus=smoothstep(.10,.53,t)-smoothstep(_look_hold,_look_hold+.53,t)
		var head:Transform3D=joints.Head
		var yaw=_look_strength*_look_side*focus*rest*(1.0-smoothstep(.0,.18,absf(_gaze)))
		var pitch=(.095-.16*focus)*rest
		if standing:
			var chest:Transform3D=joints.Body
			var follow=.18*yaw*smoothstep(.22,.68,t)
			chest.basis=Basis(Vector3.UP,follow)*chest.basis
			joints.Body=chest
			yaw-=follow
		head.basis=Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,pitch)*Basis(Vector3.BACK,-.12*yaw)*head.basis
		joints.Head=head

func _arc(shapes:Array,index:int,angle:float,weight:float):
	shapes[index]=sin(angle)*weight
	shapes[index+1]=(1.0-cos(angle))*weight

func rest_brush(shapes:Array,weight:float,now:float,reduced:bool):
	# Keep the native 14 walking targets and fade to the seated centreline.
	shapes.resize(21)
	for i in 14:shapes[i]=float(shapes[i] if shapes[i]!=null else 0)*(1.0-weight)
	shapes[14]=weight
	if now>_tail_at+1.95*_tail_speed:
		_tail_at=now+_random.randf_range(.42,2.72)
		_tail_speed=_random.randf_range(.75,1.24)
		_tip_only=_random.randf()<.38
		var stretch=not _tip_only and now-_last_lift>7 and _random.randf()<.62
		if stretch:_last_lift=now
		_tail_amplitude=_random.randf_range(.53,.71) if stretch else _random.randf_range(.14,.31)
		if not stretch and _random.randf()<.35:_tail_amplitude*=-.67
	var t=(now-_tail_at)/_tail_speed
	var a=0.0 if reduced else _tail_amplitude
	var lift=0.0 if _tip_only else absf(a)*.28*(smoothstep(0,.54,t)-smoothstep(.84,1.51,t))
	var swing=0.0 if _tip_only else a*(smoothstep(.17,.81,t)-smoothstep(.87,1.52,t)-.12*(smoothstep(1.28,1.5,t)-smoothstep(1.51,1.89,t)))
	var tip=a*(smoothstep(0,.24,t)-smoothstep(.25,.69,t)) if _tip_only else a*(.52*(smoothstep(.63,1.12,t)-smoothstep(1.12,1.68,t))-.31*(smoothstep(.13,.50,t)-smoothstep(.5,.81,t)))
	_arc(shapes,15,lift,weight)
	_arc(shapes,17,swing,weight)
	_arc(shapes,19,tip,weight)

static func species(id:int,role:String)->int:
	match role:
		"chef","cashier":return 0
		"waiter":return 1
		"cleaner":return 2
	return posmod(id-1,3)

# Pack once per cafe. Packed instances own their pose and share immutable mesh data.
static func load_model(kind:int) -> Node3D:
	var path=CREW+SPECIES[kind]+".glb.bin"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(path),path.get_base_dir(),state)!=OK:
		return null
	return doc.generate_scene(state)

# Each imported species has a single uniform surface. Keep its final colours
# alive alongside the scene, never mutate a material after instantiation.
class Model:
	var scene:=PackedScene.new()
	var uniforms:Array[StandardMaterial3D]=[]

const TINTS:=["e7d1c3","d4e8fb","ede3bf","c5e6dd","c28ca3"]

static func tint_uniform(material:StandardMaterial3D,tint:Color):
	# Bare arms share this palette. Tint only the shirt and cuffs.
	var palette=material.albedo_texture.get_image()
	for x in [0,24]:
		palette.fill_rect(Rect2i(x,8,8,8),palette.get_pixel(x,8)*tint)
	if palette.has_mipmaps():palette.generate_mipmaps()
	material.albedo_texture=ImageTexture.create_from_image(palette)

static func finish_material(material:StandardMaterial3D):
	material.emission_enabled=false
	material.roughness=.94
	material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

static func build_models() -> Array[Model]:
	var models:Array[Model]=[]
	for kind in SPECIES.size():
		var root=load_model(kind)
		if root==null:return []
		var model=Model.new()
		for part in root.find_children("*","MeshInstance3D",true,false):
			var material=part.mesh.surface_get_material(0)
			if not material is StandardMaterial3D:continue
			finish_material(material)
			material.get_rid()
			if part.name=="Uniform":
				for tint in TINTS:
					var variant=material.duplicate()
					tint_uniform(variant,Color(tint))
					variant.get_rid()
					model.uniforms.append(variant)
		var status=model.scene.pack(root)
		root.free()
		if status!=OK:return []
		models.append(model)
	return models

func setup(parent, id:int, role:String, models:Array[Model]=[]):
	var kind=species(id,role)
	var model:Model=null if models.is_empty() else models[kind]
	actor=load_model(kind) if model==null else model.scene.instantiate()
	if actor==null:
		view.free()
		return false
	if model!=null:pool_key=role+":"+SPECIES[kind]
	bind_actor(id,role,model)
	view.size=Vector2i(BASE_SIZE,BASE_SIZE)
	view.own_world_3d=true
	view.transparent_bg=true
	view.msaa_3d=Viewport.MSAA_4X
	view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	# Keep rendering infrastructure out of the cafe's ordered canvas children.
	parent.add_child(view,false,Node.INTERNAL_MODE_BACK)
	view.add_child(actor)
	actor.scale=Vector3.ONE*CHARACTER_SCALE
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=FRAME
	camera.far=500
	var center:=Vector3(0,(PIVOT.y-FRAME*.5)/.8660254,0)
	view.add_child(camera)
	camera.look_at_from_position(center+Vector3(146.969385,120,146.969385),center)
	var env:=Environment.new()
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("fffaf6")
	env.ambient_light_energy=.89
	camera.environment=env
	var light:=DirectionalLight3D.new()
	light.light_energy=.54
	light.layers=3 # Both the actor and the foreground paw camera see this light.
	view.add_child(light)
	light.look_at_from_position(Vector3(-30,85,50),Vector3.ZERO)
	if role=="waiter":
		tray=Node3D.new()
		view.add_child(tray)
		_disc(tray,8.25,8.25,.58,.12,"b4c6cf")
		_disc(tray,8.46,8.21,.52,.56,"e7f0ef")
		_disc(tray,7.92,7.92,.11,.80,"a0b4be")
		cup=Node3D.new()
		tray.add_child(cup)
		cup.position.y=.88
		_disc(cup,2.91,2.47,7.7,3.95,"8cb1b8")
		_disc(cup,3.04,3.04,.29,7.84,"b9d8da")
		_glass_wall()
		_rim(3.26,.215,10.21,"dfefee",.68)
		_rim(2.66,.17,.34,"8bb2b2")
	held=Node3D.new()
	view.add_child(held)
	return true

func bind_actor(id:int,role:String,model:Model):
	var guest=role=="guest"
	skeleton = actor.find_children("*","Skeleton3D",true,false)[0]
	brush = skeleton.get_node_or_null("Brush")
	cast_role=role
	face=skeleton.get_node("Expression")
	_random.seed=hash([id,role])
	_blink_at=-1.0
	_look_at=0.0
	_look_hold=0.0
	_look_side=1.0
	_look_strength=0.0
	_attending=false
	_in_chair=false
	_tail_at=0.0
	_tail_speed=1.0
	_tail_amplitude=0.0
	_tip_only=false
	_last_lift=-10.0
	_turn_start=-1.0
	_gaze=0.0
	_shoulders=0.0
	body_index=skeleton.find_bone("Body")
	head_index=skeleton.find_bone("Head")
	breathing_ready=false
	clear_brush=false
	joint_names.clear()
	for j in skeleton.get_bone_count():joint_names.append(skeleton.get_bone_name(j))
	for part in actor.find_children("*","MeshInstance3D",true,false):
		if part.name in ["ForeLayer","Paw_L","Paw_R"]:part.layers=2
		if part.name=="PadSkin" or (part.name=="Hat" and role!="chef") or (guest and part.name in ["Pad","Sling"]):part.hide()
		var tinted=part.name=="Uniform" and (guest or role=="cashier")
		var color_index=id%4 if guest else 4
		if model!=null:
			if tinted and not model.uniforms.is_empty():
				uniform=part
				uniform.material_override=model.uniforms[color_index]
			continue
		# Standalone staff portraits and fallback imports have private resources.
		var material=part.mesh.surface_get_material(0)
		if material is StandardMaterial3D:
			if tinted:
				material=material.duplicate()
				part.material_override=material
				tint_uniform(material,Color(TINTS[color_index]))
			finish_material(material)

# Reuse the viewport, lighting, camera and tools, but start with fresh skinned
# nodes. Resetting the old skeleton alone left a different first rendered pose.
func reuse(id:int,role:String,model:Model):
	pickup_surface=-1
	pose.clear()
	previous.clear()
	last_clip=""
	stepping_off=false
	switched=0.0
	last_time=-1.0
	angle=0.0
	actor.free()
	actor=model.scene.instantiate()
	bind_actor(id,role,model)
	view.add_child(actor)
	actor.scale=Vector3.ONE*CHARACTER_SCALE
	if props.has(item):props[item].hide()
	item=""

func _disc(parent,top,bottom,height,y,tint):
	var part:=MeshInstance3D.new()
	var mesh:=CylinderMesh.new()
	mesh.top_radius=top
	mesh.bottom_radius=bottom
	mesh.height=height
	mesh.radial_segments=32
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color(tint)
	mesh.material=mat
	part.mesh=mesh
	parent.add_child(part)
	part.position.y=y
	return part

# Match the open, rolled lip of the baked glass. The grazing angles
# need more contrast than the translucent centre against a pale floor.
func _glass_wall():
	var piece:=MeshInstance3D.new()
	var wall:=CylinderMesh.new()
	wall.top_radius=3.25
	wall.bottom_radius=2.72
	wall.height=10.2
	wall.radial_segments=64
	wall.cap_top=false
	wall.cap_bottom=false
	var mat:=ShaderMaterial.new()
	mat.shader=Shader.new()
	mat.shader.code="""
shader_type spatial;
render_mode unshaded, cull_back;
void fragment() {
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = mix(vec3(.74,.88,.88),vec3(.34,.57,.59),edge);
	ALPHA = .38 + .60 * edge;
}
"""
	wall.material=mat
	piece.mesh=wall
	piece.position.y=5.12
	cup.add_child(piece)

func _rim(radius:float,thickness:float,y:float,tint:String,alpha:=1.0):
	var part:=MeshInstance3D.new()
	var torus:=TorusMesh.new()
	torus.inner_radius=radius-thickness
	torus.outer_radius=radius+thickness
	torus.rings=64
	torus.ring_segments=12
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color(tint,alpha)
	if alpha<1.0:
		mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.render_priority=1
	mat.roughness=.30
	torus.material=mat
	part.mesh=torus
	cup.add_child(part)
	part.position.y=y

# Grow in discrete steps. Delay shrinking near a threshold to avoid
# reallocating the render target repeatedly during pinch zoom.
func fit_to_screen(unit:float):
	var pixels=ceili(FRAME*unit)
	var target=clampi(ceili(pixels/float(BUCKET))*BUCKET,BASE_SIZE,MAX_SIZE)
	if target<view.size.x and pixels>target-40 and target!=BASE_SIZE:return
	if view.size.x!=target:view.size=Vector2i(target,target)

# A glance changes the upper body only. For a larger change of heading,
# move each shoe to its new heading while the other remains in world space.
var _turn_start := -1.0
var _turn_from := 0.0
var _turn_span := 0.0
var _gaze := 0.0
var _shoulders := 0.0

func _step(j:Dictionary, side:String, relative:float, lift:float, shift:Vector3):
	var hip:Transform3D=j["Thigh."+side]
	var knee:Transform3D=j["Calf."+side]
	var shoe:Transform3D=j["Foot."+side]
	var rest:=hip*knee*shoe
	var turn:=Basis(Vector3.UP,relative)
	var reach:=turn*rest.origin+Vector3.UP*lift-shift-hip.origin
	_solve_foot(j,side,reach,turn*rest.basis,turn*(hip.basis*knee.origin))

static func _solve_foot(j,side,reach:Vector3,sole:Basis,forward:Vector3):
	var hip:Transform3D=j["Thigh."+side]
	var knee:Transform3D=j["Calf."+side]
	var shoe:Transform3D=j["Foot."+side]
	var axis:=reach.normalized()
	var a:=knee.origin.length()
	var b:=shoe.origin.length()
	var span:=minf(reach.length(),a+b-.001)
	var along:=(a*a-b*b+span*span)/(2*span)
	var pole:=forward.slide(axis).normalized()
	var bend:=axis*along+pole*sqrt(maxf(0,a*a-along*along))
	hip.basis=Basis(Quaternion(hip.basis.y.normalized(),bend.normalized()))*hip.basis
	var lower:=hip.basis*knee.basis
	lower=Basis(Quaternion(lower.y.normalized(),(reach-bend).normalized()))*lower
	knee.basis=hip.basis.inverse()*lower
	shoe.basis=lower.inverse()*sole
	j["Thigh."+side]=hip
	j["Calf."+side]=knee
	j["Foot."+side]=shoe

func orient(j:Dictionary, target:float, now:float, resting:bool, walking:bool)->float:
	var dt:=now-last_time
	if last_time<0 or dt<0 or dt>.25 or not (resting or walking):
		_turn_start=-1
		_gaze=0
		_shoulders=0
		return target
	var error:=wrapf(target-angle,-PI,PI)
	var facing:=angle
	if walking:
		_turn_start=-1
		facing=rotate_toward(angle,target,5.6*dt)
	else:
		if _turn_start<0 and absf(error)>deg_to_rad(50):
			_turn_start=now
			_turn_from=angle
			_turn_span=clampf(error,-PI/2,PI/2)
		if _turn_start>=0:
			var t:=clampf((now-_turn_start)/(.43+.14*absf(_turn_span)),0,1)
			var first:=smoothstep(.12,.49,t)
			var second:=smoothstep(.53,.91,t)
			var hips:=smoothstep(.15,.87,t)
			facing=_turn_from+hips*_turn_span
			var weight:=sin(PI*t)
			var shift:=Vector3(-signf(_turn_span)*1.35*sin(TAU*t),-.85*weight,0)
			var root:Transform3D=j.Root
			root.origin+=shift
			j.Root=root
			var lead:="L" if _turn_span>0 else "R"
			_step(j,lead,(first-hips)*_turn_span,2.25*sin(PI*first),shift)
			_step(j,"R" if lead=="L" else "L",(second-hips)*_turn_span,1.95*sin(PI*second),shift)
			if t>=1:_turn_start=-1
	var look:=wrapf(target-facing,-PI,PI)
	_gaze=lerpf(_gaze,clampf(look,-.56,.56),1-exp(-13*dt))
	_shoulders=lerpf(_shoulders,clampf(look*.28,-.24,.24),1-exp(-7*dt))
	var head:Transform3D=j.Head
	var body:Transform3D=j.Body
	head.basis=Basis(Vector3.UP,_gaze)*head.basis
	body.basis=Basis(Vector3.UP,_shoulders)*body.basis
	j.Head=head
	j.Body=body
	return facing

func next_angle(yaw:float,now:float)->float:
	return yaw if last_time<0 else rotate_toward(angle,yaw,8.6*maxf(0,now-last_time))

func apply(clip:String, sample:Dictionary, yaw:float, now:float, size:float, filled:bool, twist:float, shapes:Array, breathing:=false):
	if last_clip!=clip:
		breathing_ready=false
		stepping_off=clip in ["walk","carry0","riseL","riseR"]
		previous=pose.duplicate()
		switched=now
		last_clip=clip
	var mix:=smoothstep(0.0,.15,now-switched)
	angle=next_angle(yaw,now)
	last_time=now
	actor.rotation.y=angle
	# Rest clips only animate the torso and head once the entire blend is done.
	# Always submit the full pose at action boundaries, including the first settled frame.
	if breathing and breathing_ready:
		pose.Body=sample.Body
		pose.Head=sample.Head
		skeleton.set_bone_pose(body_index,sample.Body)
		skeleton.set_bone_pose(head_index,sample.Head)
	else:
		for j in skeleton.get_bone_count():
			var key=joint_names[j]
			if not sample.has(key):continue
			var joint:Transform3D=sample[key]
			# Blend the root with the carrying pose so the first walking frame
			# cannot drop both palms by the difference in hip height.
			var walking_leg=stepping_off and ((key=="Root" and item not in ["covered_plate","dishes"]) or key=="Lower" or key.begins_with("Thigh.") or key.begins_with("Calf.") or key.begins_with("Foot."))
			if not walking_leg and previous.has(key) and mix<1:
				joint=previous[key].interpolate_with(joint,mix)
			pose[key]=joint
			skeleton.set_bone_pose(j,joint)
	breathing_ready=breathing and mix==1.0 and body_index>=0 and head_index>=0
	if brush and (not clear_brush or not shapes.is_empty()):
		clear_brush=shapes.is_empty()
		for i in brush.get_blend_shape_count():
			brush.set_blend_shape_value(i,shapes[i] if i<shapes.size() else 0.0)
	if tray:
		tray.visible=size>.00001
		cup.visible=filled
		if tray.visible:
			var palm=skeleton.get_bone_global_pose(skeleton.find_bone("Paw.L")).origin
			tray.position=actor.global_transform*palm+Vector3(2.2*size,5.2+.3*size,4.2*size).rotated(Vector3.UP,angle+twist)
			tray.scale=Vector3.ONE*size
			for disc in tray.get_children():
				if disc==cup:continue
				var metal:StandardMaterial3D=disc.mesh.material
				metal.emission_enabled=size<.999
				metal.emission=Color(1,.85,.5)*(1.0-size)
	view.render_target_update_mode=SubViewport.UPDATE_ONCE

func _box(parent, dims:Vector3, offset:Vector3, tint:String):
	var piece:=MeshInstance3D.new()
	var box:=BoxMesh.new()
	box.size=dims
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color(tint)
	mat.roughness=.88
	box.material=mat
	piece.mesh=box
	piece.position=offset
	parent.add_child(piece)

# Both assets come from the same orthographic Blender scene. Cache the
# geometry and fixed camera view once, independently of each waiter.
const DISH_SCALE := 1.12
static var dish_mesh:Mesh
static var dish_view

static func plate_view():
	if dish_view==null:
		var image=Image.new()
		var error=image.load_png_from_buffer(FileAccess.get_file_as_bytes(CREW+"cloche.png.bin"))
		if error!=OK:push_error("Cannot load covered meal")
		image.fix_alpha_edges()
		image.generate_mipmaps()
		dish_view=preload("res://scripts/rendering/asset_frames.gd").Cell.new()
		dish_view.texture=ImageTexture.create_from_image(image)
		dish_view.region=Rect2(Vector2.ZERO,image.get_size())
		dish_view.bounds=Rect2(Vector2(-24,-24)*DISH_SCALE,Vector2(48,48)*DISH_SCALE)
	return dish_view

static func covered_meal()->Mesh:
	if dish_mesh==null:
		var doc=GLTFDocument.new()
		var state=GLTFState.new()
		var error=doc.append_from_buffer(FileAccess.get_file_as_bytes(CREW+"cloche.glb.bin"),CREW,state)
		if error!=OK:push_error("Cannot load covered meal mesh")
		var source=doc.generate_scene(state)
		dish_mesh=source.find_child("CoveredDish",true,false).mesh
		var glaze=StandardMaterial3D.new()
		glaze.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		glaze.albedo_texture=plate_view().texture
		glaze.cull_mode=BaseMaterial3D.CULL_DISABLED
		dish_mesh.surface_set_material(0,glaze)
		source.free()
	return dish_mesh

func _make_prop(kind:String):
	var node:=Node3D.new()
	held.add_child(node)
	match kind:
		"covered_plate":
			var dish=MeshInstance3D.new()
			dish.mesh=covered_meal()
			dish.scale=Vector3.ONE*DISH_SCALE
			node.add_child(dish)
		"plate":
			_disc(node,11.8,9,1.45,1.92,"f0e6cf")
			_disc(node,10,10.6,.48,2.75,"e8ddbf")
			_disc(node,5.7,6,2.1,3.6,"d78c46")
			_disc(node,2.3,2.8,1.5,5.1,"94ad68")
		"dishes":
			# Match the cafe's fixed-view dirty plate, including its painted
			# shadows. The solid rim still occludes the paws in the 3D pass.
			_disc(node,14,13.4,1.0,-.58,"d4c7a7")
			_disc(node,14,14,.14,-.04,"e3d7b8")
			_disc(node,13.45,13.45,.08,.08,"faf0d8")
			_disc(node,11.2,11.2,.08,.16,"eee3c7")
			for spot in [Vector2(2,-.6),Vector2(-4,1),Vector2(5,1),Vector2(-1,-2)]:
				var stain=spot.x==2
				var radius=3.5 if stain else .9
				_disc(node,radius,radius,.08,.26,"cbbb93" if stain else "b4a376")
				var crumb=node.get_child(-1)
				crumb.position.x=(spot.x+2*spot.y)*.707107
				crumb.position.z=(2*spot.y-spot.x)*.707107
				crumb.rotation.y=PI*.25
				crumb.scale.z=.64 if stain else 1.18
			for part in node.get_children():
				part.mesh.material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		"pad":
			_box(node,Vector3(10,1,12),Vector3(0,2,0),"775746")
			_box(node,Vector3(8.8,.4,10.3),Vector3(0,2.7,0),"fff2cd")
			for z in [-2,0,2]:_box(node,Vector3(5,.16,.46),Vector3(0,3,z),"988068")
		"broom","mop":
			_disc(node,.82,.82,36,-7,"a67950")
			_box(node,Vector3(11,2.1,3),Vector3(0,-24,0),"936344")
			_box(node,Vector3(12,5,4),Vector3(0,-27,0),"d7af70" if kind=="broom" else "c0dcd8")
		"cloth":
			_disc(node,4.2,4.55,1.25,-3.55,"a0c9b1")
			_disc(node,4.55,4.25,.55,-4.42,"e3edd5")
		"trash":_disc(node,5,4,5,1,"8f8060")
		"coin":_disc(node,2.7,2.7,1,1.8,"eab051")
		"pencil":_box(node,Vector3(.96,.92,10),Vector3(0,0,2),"b98042")
	for part in node.get_children():part.layers=2
	return node

func prop(kind:String, left:bool, tilt:float, scale_factor:float, lift:=1.0):
	if item!=kind:
		if props.has(item):props[item].hide()
		item=kind
		if item!="":
			if not props.has(kind):props[kind]=_make_prop(kind)
			props[kind].show()
	if kind=="":return
	if kind in ["covered_plate","dishes","cloth","broom"]:
		# The cafe applies the pose during canvas draw, after the queued skin
		# pass. Submit this carried pose before sampling its wrists.
		skeleton.notification(Skeleton3D.NOTIFICATION_UPDATE_SKELETON)
	var palm=skeleton.get_bone_global_pose(skeleton.find_bone("Paw.L" if left else "Paw.R"))
	var center=palm.origin
	if kind in ["plate","covered_plate","dishes"]:
		center=(skeleton.get_bone_global_pose(skeleton.find_bone("Paw.R")).origin+skeleton.get_bone_global_pose(skeleton.find_bone("Paw.L")).origin)*.5
	held.position=actor.global_transform*center
	if kind=="plate":
		held.position+=Basis(Vector3.UP,angle)*Vector3(0,-1,4.3)
	held.basis=Basis(Vector3.UP,angle)*Basis(Vector3.RIGHT,tilt)
	if kind in ["covered_plate","dishes"]:
		# Keep the painted reflection camera-facing as the animal turns.
		held.basis=Basis.IDENTITY
		# Use the yaw of the carrier, not the changing line between the two
		# wrist bones. Keep the porcelain level as the paws roll underneath.
		var grip=Basis(Vector3.UP,angle)
		var span=grip.inverse()*(actor.global_basis*(center-palm.origin))
		var radius=14.0+3.3*cos(lift*1.70) if kind=="dishes" else 21.4+3.95*cos(lift*1.98)
		var rise=1.05+(3.85 if kind=="dishes" else 4.12)*sin(lift*PI*.5)
		var forward=sqrt(maxf(0.0,radius*radius-span.x*span.x))
		held.position+=grip*Vector3(0,rise,forward)
	held.scale=Vector3.ONE*maxf(.001,scale_factor)
	if kind in ["broom","mop"]:
		# Anchor the bristles to the floor as the grip changes height.
		held.scale.y=maxf(.001,(held.position.y-.25)/maxf(1,29.0*cos(tilt)))

# Keep the standard floor contact (29 units below the grip) over the litter.
func sweep_to(target:Vector3):
	var side=Basis(Vector3.UP,angle).x
	var shaft=held.position-Vector3(target.x,.25,target.z)
	var up=shaft.normalized()
	var forward=side.cross(up).normalized()
	var width=held.scale.x
	held.basis=Basis(up.cross(forward)*width,shaft/29.0,forward*width)

# The shared world renders just the reaching meshes into the existing worktop
# slot. This preserves the depth of the torso, table, chair and tap.
const PAWS_REGION=Rect2(-36,-29.5,72,72)

func foreground(paws_only:bool):
	if overlay==null:
		overlay=SubViewport.new()
		overlay.world_3d=view.world_3d
		overlay.transparent_bg=true
		overlay.msaa_3d=view.msaa_3d
		view.add_child(overlay)
		var camera=view.get_camera_3d().duplicate()
		camera.cull_mask=2
		overlay.add_child(camera)
	# Keep the native pixel density. The seated hands use one quarter of
	# the render target. Start at tabletop height so the far forearm
	# never gets composited on top of the lowered face.
	var source=view.get_camera_3d()
	var active=overlay.get_camera_3d()
	active.transform=source.transform
	active.size=FRAME
	if paws_only:
		active.size=PAWS_REGION.size.y
		active.translate_object_local(Vector3.UP*(REGION.get_center().y-PAWS_REGION.get_center().y))
	overlay.size=view.size/2 if paws_only else view.size
	overlay.render_target_update_mode=SubViewport.UPDATE_ONCE
	return overlay.get_texture()
