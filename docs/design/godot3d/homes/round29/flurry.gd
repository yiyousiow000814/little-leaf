extends MultiMeshInstance3D
## Local QA visibility overlay. No scene registration or weather hooks.
const EXTENT := Vector3(34.0, 22.0, 34.0)
const COUNT := 2048
const SNOW := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 span;
uniform float seconds;
varying float strength;
varying float softness;

void vertex() {
    vec3 seed = INSTANCE_CUSTOM.xyz;
    float r = INSTANCE_CUSTOM.w;
    float phase = seed.y*6.283185 + seconds*(0.87 + r*0.64);
    float drift = seconds*(0.26 + 0.16*seed.z);
    vec3 fall = vec3(drift+0.19*sin(phase), -seconds*(0.74+0.58*r), 0.14*cos(phase*0.73)+drift*0.17);
    // Camera follows the sample volume. Each flake still has a world trajectory.
    vec3 delta = mod(seed*span + fall - INV_VIEW_MATRIX[3].xyz + 0.5*span, span) - 0.5*span;
    vec3 eye = mat3(VIEW_MATRIX)*delta;
    float d = length(delta);
    float envelope = smoothstep(0.95,2.4,d)*(1.0-smoothstep(11.0,16.75,d));
    envelope *= 1.0-smoothstep(8.5,10.95,abs(delta.y));
    softness = 0.4*(1.0-smoothstep(2.0,4.2,d)) + 0.22*smoothstep(9.0,15.0,d);
    float diameter = (0.012+0.017*r)*(1.0+0.07*sin(phase*2.2)) + d*0.00085;
    strength = envelope*(0.37+0.31*r)*(1.0-0.65*softness);
    vec2 grain = VERTEX.xy;
    grain.y *= 1.18;
    grain.x -= grain.y*0.13;
    VERTEX = eye + vec3(grain*diameter*(1.0+softness),0.0);
}
void fragment() {
    float radial = length(UV*2.0-1.0);
    ALBEDO = vec3(0.77,0.88,1.0);
    ALPHA = strength*(1.0-smoothstep(0.52-softness,1.0,radial));
}
"""
var camera: Camera3D
var seconds := 0.0

func setup(view: Camera3D) -> void:
	camera = view
	global_position = camera.global_position
	var effect := Shader.new()
	effect.code = SNOW
	var mat := ShaderMaterial.new()
	mat.shader = effect
	mat.set_shader_parameter("span", EXTENT)
	material_override = mat
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	ignore_occlusion_culling = true
	custom_aabb = AABB(-EXTENT * 0.5, EXTENT)
	var cloud := MultiMesh.new()
	cloud.transform_format = MultiMesh.TRANSFORM_3D
	cloud.use_custom_data = true
	cloud.mesh = QuadMesh.new()
	cloud.instance_count = COUNT
	var rng := RandomNumberGenerator.new()
	rng.seed = 74029
	for i in COUNT:
		cloud.set_instance_transform(i, Transform3D.IDENTITY)
		cloud.set_instance_custom_data(i, Color(rng.randf(),rng.randf(),rng.randf(),rng.randf()))
	multimesh = cloud

func _process(delta: float) -> void:
	if not is_visible_in_tree() or not is_instance_valid(camera):
		return
	global_position = camera.global_position
	seconds += delta
	material_override.set_shader_parameter("seconds", seconds)
