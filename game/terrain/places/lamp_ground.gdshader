shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, depth_test_disabled, cull_front, fog_disabled;
uniform sampler2D scene_depth : hint_depth_texture, filter_nearest, repeat_disable;
varying vec3 base;
varying float weight;
varying vec3 patch_color;
varying float radius_sq;
varying float lamp_height;
varying vec3 wall;

void vertex() {
	base = MODEL_MATRIX[3].xyz;
	weight = INSTANCE_CUSTOM.r;
	radius_sq = 29.16 * dot(MODEL_MATRIX[0].xyz,MODEL_MATRIX[0].xyz);
	lamp_height = INSTANCE_CUSTOM.a < .5 ? INSTANCE_CUSTOM.a * 20. : 0.;
	patch_color = INSTANCE_CUSTOM.a >= .5 ? vec3(1.,.65,.33) : vec3(1.,INSTANCE_CUSTOM.gb);
	wall = vec3(INSTANCE_CUSTOM.gb * 2. - 1., (INSTANCE_CUSTOM.a - .5) * 12.);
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
	float radial_sq = dot(p.xz,p.xz);
	float spot = max(0.,1. - radial_sq / radius_sq);
	float fade = spot * spot;
	if (lamp_height > 0.) {
		// Mirror the smooth range cutoff and approximate incidence times
		// inverse-distance falloff. The centre has already been attenuated.
		float h2 = lamp_height * lamp_height;
		float distance_sq = radial_sq + h2;
		float ratio = distance_sq / (radius_sq + h2);
		float edge = max(0.,1. - ratio * ratio);
		fade = edge * edge * h2 / distance_sq;
	}
	// The patch origin projects the beam toward the street. Never paint the
	// opposite side of this facade, even across an open window or door.
	if (wall.z > .5) {
		float side = smoothstep(.02, .84, dot(p.xz, wall.xy) + wall.z);
		fade *= side * side;
	}
	ALBEDO = patch_color;
	ALPHA = .20 * weight * smoothstep(.54,.84,up) * height * fade;
}
