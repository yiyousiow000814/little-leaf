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
# The projected cushion shares depth with the legs. The painted chair
# underneath still supplies the silhouette, legs and ground shadow.
var cushion:MeshInstance3D
static var cushion_shader:Shader
func seat_depth(page:Texture2D, delta:Vector2):
	if page==null:
		if cushion:cushion.hide()
		return
	if not cushion:
		cushion=MeshInstance3D.new()
		var box=BoxMesh.new()
		box.size=Vector3(.45*55.15433,5.6,.45*55.15433)
		cushion.mesh=box
		view.add_child(cushion)
		if not cushion_shader:
			cushion_shader=Shader.new()
			cushion_shader.code="""
shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform sampler2D seat : source_color, filter_linear_mipmap, repeat_disable;
void vertex(){
	vec3 p=VERTEX+vec3(0.0,17.985,0.0);
	UV=(vec2(24.0,31.0)+vec2((p.x-p.z)*.70710678,(p.x+p.z)*.35355339-p.y*.8660254))/48.0;
}
void fragment(){
	vec4 c=texture(seat,UV);
	if(c.a<.50)discard;
	ALBEDO=c.rgb;
}
"""
		var mat=ShaderMaterial.new()
		mat.shader=cushion_shader
		cushion.material_override=mat
	cushion.material_override.set_shader_parameter("seat",page)
	cushion.position=Vector3(delta.x*55.15433,17.985,delta.y*55.15433)
	cushion.show()

var view := SubViewport.new()
var actor:Node3D
var cast_role:String
var skeleton:Skeleton3D
var brush:MeshInstance3D
var tray:Node3D
var cup:Node3D
var pose := {}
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

static func species(id:int,role:String)->int:
	match role:
		"chef","cashier":return 0
		"waiter":return 1
		"cleaner":return 2
	return posmod(id-1,3)

func setup(parent, id:int, role:String):
	cast_role=role
	var guest=role=="guest"
	var path=CREW+SPECIES[species(id,role)]+".glb.bin"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(path),path.get_base_dir(),state)!=OK:
		view.free()
		return false
	actor = doc.generate_scene(state)
	skeleton = actor.find_children("*","Skeleton3D",true,false)[0]
	brush = skeleton.get_node_or_null("Brush")
	for part in actor.find_children("*","MeshInstance3D",true,false):
		if part.name in ["ForeLayer","Paw.L","Paw.R"]:part.layers=2
		if part.name=="PadSkin" or (part.name=="Hat" and role!="chef") or (guest and part.name in ["Pad","Sling"]):part.hide()
		var material=part.mesh.surface_get_material(0)
		if material is StandardMaterial3D:
			if part.name=="Uniform" and (guest or role=="cashier"):
				material=material.duplicate()
				part.material_override=material
				material.albedo_color=Color(["e7d1c3","d4e8fb","ede3bf","c5e6dd"][id%4] if guest else "c28ca3")
			material.emission_enabled=false
			material.roughness=.94
			material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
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

func next_angle(yaw:float,now:float)->float:
	return yaw if last_time<0 else rotate_toward(angle,yaw,8.6*maxf(0,now-last_time))

func apply(clip:String, sample:Dictionary, yaw:float, now:float, size:float, filled:bool, twist:float, shapes:Array):
	if last_clip!=clip:
		stepping_off=clip in ["walk","carry0"]
		previous=pose.duplicate()
		switched=now
		last_clip=clip
	var mix:=smoothstep(0.0,.15,now-switched)
	angle=next_angle(yaw,now)
	last_time=now
	actor.rotation.y=angle
	for j in skeleton.get_bone_count():
		var key=skeleton.get_bone_name(j)
		if not sample.has(key):continue
		var joint:Transform3D=sample[key]
		# Only the upper body needs a crossfade into the distance-driven walk.
		var walking_leg=stepping_off and (key=="Root" or key=="Lower" or key.begins_with("Thigh.") or key.begins_with("Calf.") or key.begins_with("Foot."))
		if not walking_leg and previous.has(key) and mix<1:
			joint=previous[key].interpolate_with(joint,mix)
		pose[key]=joint
		skeleton.set_bone_pose(j,joint)
	if brush:
		for i in brush.get_blend_shape_count():
			brush.set_blend_shape_value(i,shapes[i] if i<shapes.size() else 0.0)
	if tray:
		tray.visible=size>.00001
		cup.visible=filled
		if tray.visible:
			var palm=skeleton.get_bone_global_pose(skeleton.find_bone("Paw.L")).origin
			tray.position=actor.global_transform*palm+Vector3(1.85*size,2.45+.629*size,2.5*size).rotated(Vector3.UP,angle+twist)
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

func _make_prop(kind:String):
	var node:=Node3D.new()
	held.add_child(node)
	match kind:
		"plate","covered_plate","dishes":
			_disc(node,9.4,7.2,1.45,1.92,"f0e6cf")
			_disc(node,8.2,8.6,.48,2.75,"cbdace")
			if kind=="covered_plate":
				_disc(node,6.4,8.3,3.5,4.58,"779b91")
				_disc(node,1.8,1.7,1.5,7,"bd915e")
			elif kind=="plate":
				_disc(node,5.7,6,2.1,3.6,"d78c46")
				_disc(node,2.3,2.8,1.5,5.1,"94ad68")
			else:
				_disc(node,8.6,6.2,1.4,3.68,"e1d7c3")
		"pad":
			_box(node,Vector3(10,1,12),Vector3(0,2,0),"775746")
			_box(node,Vector3(8.8,.4,10.3),Vector3(0,2.7,0),"fff2cd")
			for z in [-2,0,2]:_box(node,Vector3(5,.16,.46),Vector3(0,3,z),"988068")
		"broom","mop":
			_disc(node,.82,.82,36,-7,"a67950")
			_box(node,Vector3(11,2.1,3),Vector3(0,-24,0),"936344")
			_box(node,Vector3(12,5,4),Vector3(0,-27,0),"d7af70" if kind=="broom" else "c0dcd8")
		"cloth":_box(node,Vector3(8,1,7),Vector3(0,-2,1),"d5eae6")
		"trash":_disc(node,5,4,5,1,"8f8060")
		"coin":_disc(node,2.7,2.7,1,1.8,"eab051")
		"spoon","pencil":
			var length=6
			_box(node,Vector3(.96,.92,length+4),Vector3(0,0,length*.5-1),"b98042" if kind!="spoon" else "c5dadc")
			if kind!="pencil":
				_box(node,Vector3(4,.84,4.4),Vector3(0,0,length),"d0e1dd")
	for part in node.get_children():part.layers=2
	return node

func prop(kind:String, left:bool, tilt:float, scale_factor:float):
	if item!=kind:
		if props.has(item):props[item].hide()
		item=kind
		if item!="":
			if not props.has(kind):props[kind]=_make_prop(kind)
			props[kind].show()
	if kind=="":return
	var palm=skeleton.get_bone_global_pose(skeleton.find_bone("Paw.L" if left else "Paw.R"))
	var center=palm.origin
	if kind in ["plate","covered_plate","dishes"]:
		center=(skeleton.get_bone_global_pose(skeleton.find_bone("Paw.R")).origin+skeleton.get_bone_global_pose(skeleton.find_bone("Paw.L")).origin)*.5
	held.position=actor.global_transform*center
	held.basis=Basis(Vector3.UP,angle)*Basis(Vector3.RIGHT,tilt)
	held.scale=Vector3.ONE*maxf(.001,scale_factor)

# The shared world renders just the reaching meshes into the existing worktop
# slot. This preserves the depth of the torso, table, chair and tap.
func foreground():
	if overlay==null:
		overlay=SubViewport.new()
		overlay.world_3d=view.world_3d
		overlay.transparent_bg=true
		overlay.msaa_3d=view.msaa_3d
		view.add_child(overlay)
		var camera=view.get_camera_3d().duplicate()
		camera.cull_mask=2
		overlay.add_child(camera)
	overlay.size=view.size
	overlay.render_target_update_mode=SubViewport.UPDATE_ONCE
	return overlay.get_texture()
