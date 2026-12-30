shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, depth_test_disabled, cull_front, fog_disabled;
uniform sampler2D scene_depth : hint_depth_texture, filter_nearest, repeat_disable;
varying vec3 base;
varying float weight;

void vertex() {
	base = MODEL_MATRIX[3].xyz;
	weight = INSTANCE_CUSTOM.r;
}

void fragment() {
	// Project onto the actual road, including kerbs and inclines. Reconstruct
	// in eye space before subtracting the origin to preserve distant detail.
	vec3 ndc = vec3(SCREEN_UV * 2. - 1., textureLod(scene_depth, SCREEN_UV, 0.).r);
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	ndc.z = ndc.z * 2. - 1.;
	#endif
	vec4 q = INV_PROJECTION_MATRIX * vec4(ndc,1.);
	vec3 p = mat3(INV_VIEW_MATRIX) * (q.xyz / max(q.w,.00001)) - (base - CAMERA_POSITION_WORLD);
	vec3 n = cross(dFdx(p),dFdy(p));
	float up = abs(n.y) * inversesqrt(max(dot(n,n),1.e-12));
	float height = 1. - smoothstep(.42,1.42,abs(p.y));
	float r = dot(p.xz,p.xz) / 29.16;
	float spot = max(0.,1. - r);
	ALBEDO = vec3(1.,.65,.33);
	ALPHA = .20 * weight * smoothstep(.54,.84,up) * height * spot * spot;
}
