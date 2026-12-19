extends RefCounted
## Isolated orthographic character layer. The cafe renderer still owns ordering.
const FRAME := 112.0
const BASE_SIZE := 448
const MAX_SIZE := 2016
const BUCKET := 224
var view := SubViewport.new()
var actor:Node3D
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

func setup(parent, path:String, guest:bool):
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_buffer(FileAccess.get_file_as_bytes(path),path.get_base_dir(),state)!=OK:
		view.free()
		return false
	actor = doc.generate_scene(state)
	skeleton = actor.find_children("*","Skeleton3D",true,false)[0]
	brush = skeleton.get_node_or_null("Brush")
	for part in actor.find_children("*","MeshInstance3D",true,false):
		if part.name in ["PadSkin","Hat"]:part.hide()
		var material=part.mesh.surface_get_material(0)
		if material is StandardMaterial3D:
			material.emission_enabled=false
			material.roughness=.94
			material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	view.size=Vector2i(BASE_SIZE,BASE_SIZE)
	view.own_world_3d=true
	view.transparent_bg=true
	view.msaa_3d=Viewport.MSAA_4X
	view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	parent.add_child(view)
	view.add_child(actor)
	actor.scale=Vector3.ONE*(.82 if guest else .91)
	var camera:=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=FRAME
	camera.far=500
	var center:=Vector3(0,31/.8660254,0)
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
	if not guest:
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
	print("LIVE_RIG ",actor.name," bones=",skeleton.get_bone_count()," meshes=",skeleton.get_child_count())
	return true

func _disc(parent,top,bottom,height,y,tint):
	var part:=MeshInstance3D.new()
	var mesh:=CylinderMesh.new()
	mesh.top_radius=top
	mesh.bottom_radius=bottom
	mesh.height=height
	mesh.radial_segments=64
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color(tint)
	mesh.material=mat
	part.mesh=mesh
	parent.add_child(part)
	part.position.y=y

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
		stepping_off=last_clip=="take0" and clip=="carry0"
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
