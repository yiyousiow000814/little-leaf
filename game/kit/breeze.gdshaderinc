// World-space, in metres. XY is the XZ wind vector, Z elapsed seconds,
// W is 0 at low weather detail. Anchors, not vertices, sample the front.
global uniform vec4 leaf_breeze;

vec2 breeze_field(vec3 ll_p, vec3 ll_eye, float ll_delay, float ll_reach_m, float ll_detail) {
	vec2 ll_air = leaf_breeze.xy;
	float ll_strength = length(ll_air);
	float ll_range_m = distance(ll_p, ll_eye);
	if (ll_range_m >= ll_reach_m || ll_strength < .001) return vec2(0.);
	vec2 ll_heading = ll_air / ll_strength;
	vec2 ll_cross_axis = vec2(-ll_heading.y, ll_heading.x);
	float ll_force = min(ll_strength, 2.);
	float ll_fade_m = 1. - smoothstep(.72 * ll_reach_m, ll_reach_m, ll_range_m);
	// Two incommensurate pulses make banks of air and gaps of varying length.
	// Their speed is independent of frame rate, season and the direction of view.
	// Standalone model viewers do not instantiate a climate rig.
	float ll_seconds = leaf_breeze.z < 0. ? TIME : leaf_breeze.z;
	float ll_passage_s = ll_seconds - ll_delay - dot(ll_p.xz, ll_heading) / 7.5;
	float ll_lane = dot(ll_p.xz, ll_cross_axis);
	float ll_magnitude = .2 * ll_force + .6 * smoothstep(1., 2., ll_force);
	if (leaf_breeze.w < .5) {
		float crest = sin(ll_passage_s * .91 + ll_lane * .05);
		return ll_heading * (smoothstep(-.25,.98,crest) * ll_fade_m * ll_magnitude);
	}
	float ll_phase = ll_passage_s + .32 * sin(.35 * ll_lane + .71 * ll_passage_s);
	float ll_bank = smoothstep(-.28, .84, .74 * sin(ll_phase * .91) + .43 * sin(.487 * ll_phase + ll_lane * .05));
	float ll_swing = .76 + .24 * sin(1.66 * ll_phase + ll_lane * .18);
	// Small branches and leaf tips respond faster than their parent bough.
	// Nearby items share a crest, not the exact phase of the return.
	float ll_echo = ll_phase * (2.65 + ll_detail * 1.71) + ll_p.x * .93 + ll_p.z * .28 + ll_p.y * .66;
	ll_swing = mix(ll_swing, .69 + .31 * sin(ll_echo), ll_detail * .21);
	float ll_side = sin(ll_echo + 1.31) * (.1 + .11 * ll_detail);
	return (ll_heading * ll_swing + ll_cross_axis * ll_side) * (ll_bank * ll_fade_m * ll_magnitude);
}

// Keep the main view's fade for shadow draws as well as colour draws.
vec2 breeze_plant(vec3 ll_p, vec3 ll_eye, float ll_detail) {
	// Broad exposure comes from the terrain. Short garden stems and sheltered
	// lower storeys apply additional response weights in their material adapters.
	float coast_or_ridge = 1. - smoothstep(3., 17., ll_p.y) + smoothstep(260., 520., ll_p.y);
	return breeze_field(ll_p, ll_eye, .0, 80., ll_detail) * (.92 + .08 * coast_or_ridge);
}

vec2 breeze_cloth(vec3 ll_p, vec3 ll_eye, float ll_delay) {
	if (leaf_breeze.w < .5) return vec2(0.);
	return breeze_field(ll_p, ll_eye, ll_delay, 30., .65);
}

// MultiMeshes are rotated and often nonuniformly scaled. Convert wind in metres
// to local displacement without making every instance lean in its own direction.
vec3 breeze_local(vec2 ll_shift, mat4 ll_model) {
	vec2 ll_x = ll_model[0].xz;
	vec2 ll_z = ll_model[2].xz;
	return vec3(dot(ll_shift,ll_x)/max(dot(ll_x,ll_x),.0001), 0., dot(ll_shift,ll_z)/max(dot(ll_z,ll_z),.0001));
}
