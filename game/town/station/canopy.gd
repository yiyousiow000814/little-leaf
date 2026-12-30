extends Node
## Only attached to the 23 authored trees on the first two blocks. The
## camera and the sun use the same pair of meshes throughout a handover.
const START := 40.
const END := 58.
var pairs := []
var shaders := {}
var scale_now := 0.
var scale_wanted := 0.
var previous := Vector3.INF

static func install(street:Node3D, near_mesh:MeshInstance3D, key:String):
	var group=street.get_node_or_null("CanopyLOD")
	if not group:
		group=new()
		group.name="CanopyLOD"
		street.add_child(group)
	group._bind(street,near_mesh,key)

func _ready():
	var quality=get_node("/root/Quality")
	quality.changed.connect(_refresh)
	_refresh([])
	scale_now=scale_wanted
	# Run after camera movement, including the first frame of a street load.
	process_priority=50

func _refresh(_keys:Array):
	scale_wanted=get_node("/root/Quality").reach("scenery",1.)
	previous=Vector3.INF

func _bind(street,near_mesh:MeshInstance3D,key:String):
	var slim:Mesh=street.mesh(key+"_far")
	if not slim:return
	var base:ShaderMaterial=near_mesh.material_override
	var far_mesh:=MeshInstance3D.new()
	far_mesh.name=key+"_far"
	far_mesh.mesh=slim
	far_mesh.material_override=base
	far_mesh.transform=near_mesh.transform
	far_mesh.cast_shadow=near_mesh.cast_shadow
	far_mesh.visible=false
	near_mesh.get_parent().add_child(far_mesh)
	var variant:=key.get_slice("_",1)
	if not shaders.has(variant):
		# The original materials are used unchanged both before and after
		# the transition. The two intermediate materials share the original
		# light, wind and alpha mask code, even in the shadow pass.
		var s:=Shader.new()
		var code:=base.shader.code
		assert(code.contains("void vertex(){") and code.contains("void fragment(){"))
		s.code=code.replace("void vertex(){",VERT).replace("void fragment(){",FRAG)
		shaders[variant]=[]
		for reduced in [false,true]:
			var m:ShaderMaterial=base.duplicate()
			m.shader=s
			if variant=="leaf":m.set_shader_parameter("tex",base.get_shader_parameter("tex"))
			m.set_shader_parameter("reduced",reduced)
			m.set_shader_parameter("limits",Vector2(START,END)*scale_now)
			shaders[variant].append(m)
			street.shared["stand_"+variant+str(reduced)]=m
	pairs.append([near_mesh,far_mesh,base,shaders[variant],-1])

func _process(delta:float):
	var cam=get_viewport().get_camera_3d()
	if cam:focus(cam.global_position,delta)

func focus(eye:Vector3,delta:float):
	if scale_now!=scale_wanted:
		# Preset changes animate the distance itself; nothing blinks off
		# when players change detail while standing next to the tree.
		scale_now=move_toward(scale_now,scale_wanted,delta*1.45)
		for pair in shaders.values():
			for m in pair:m.set_shader_parameter("limits",Vector2(START,END)*scale_now)
	elif eye==previous:return
	previous=eye
	for row in pairs:
		var high:MeshInstance3D=row[0]
		var low:MeshInstance3D=row[1]
		var d:=eye.distance_to(high.global_position+Vector3.UP*3.4)
		var mode:=0 if d<=START*scale_now else (2 if d>=END*scale_now else 1)
		if row[4]==mode:continue
		row[4]=mode
		high.material_override=row[3][0] if mode==1 else row[2]
		low.material_override=row[3][1] if mode==1 else row[2]
		high.visible=mode!=2
		low.visible=mode!=0

# Complementary masks in raster space. No frame or world seed, no alpha
# blending, no double darkening of overlapping foliage or shadow samples.
const VERT := """
uniform vec2 limits;
uniform bool reduced;
varying flat float amount;
void vertex(){
 amount=smoothstep(limits.x,limits.y,distance(MAIN_CAM_INV_VIEW_MATRIX[3].xyz,MODEL_MATRIX[3].xyz+vec3(0.,3.4,0.)));
"""
const FRAG := """
void fragment(){
 float pick=fract(52.9829189*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));
 if ((pick < amount) != reduced) discard;
"""
