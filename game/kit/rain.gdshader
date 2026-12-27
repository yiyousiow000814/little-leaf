shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform float field_width = 48.;
uniform float elapsed = 0.;
uniform float ground_y = 0.;
uniform bool has_shore = false;
uniform float shore_z = 0.;
uniform float strength : hint_range(0., 1.) = 1.;
uniform float daylight : hint_range(0., 1.) = 1.;
uniform sampler2D roofs : repeat_disable, filter_nearest;
uniform int cover_count = 0;
varying flat float coverage;
varying flat float effect;
varying flat float age;

vec2 pair_hash(vec2 p) {
	vec3 h = fract(p.xyx * vec3(.1031, .1030, .0973));
	h += dot(h, h.yzx + 33.33);
	return fract((h.xx + h.yz) * h.zy);
}

// Intersect the incoming line, not just its landing point. A drop stopped
// by the upwind roof edge must not reappear beneath the opposite eave.
bool blocked(vec3 tip, vec2 drift, float margin) {
	for (int i = 0; i < cover_count; i++) {
		vec4 axis = texelFetch(roofs, ivec2(1, i), 0);
		if (tip.y > axis.w) {
			continue;
		}
		vec4 rect = texelFetch(roofs, ivec2(0, i), 0);
		vec2 delta = tip.xz - rect.xy;
		vec2 side = vec2(-axis.y, axis.x);
		vec2 local = vec2(dot(delta, axis.xy), dot(delta, side));
		vec2 dir = -vec2(dot(drift, axis.xy), dot(drift, side));
		vec2 inverse_dir = mix(vec2(-1.), vec2(1.), step(vec2(0.), dir)) / max(abs(dir), vec2(.00001));
		vec2 extent = rect.zw + margin;
		vec2 a = (-extent - local) * inverse_dir;
		vec2 b = (extent - local) * inverse_dir;
		vec2 lo = min(a,b);
		vec2 hi = max(a,b);
		if (max(max(lo.x,lo.y), max(0., axis.z - tip.y)) <= min(min(hi.x,hi.y), axis.w - tip.y)) {
			return true;
		}
	}
	return false;
}

void vertex() {
	vec4 seed = INSTANCE_CUSTOM;
	vec2 cam = CAMERA_POSITION_WORLD.xz;
	vec2 uv = UV * 2. - 1.;
	float period = 2.39 + seed.a * .51;
	float clock = elapsed + seed.z * period;
	float fall = mod(clock, period);
	float flight = period - .36;
	float speed = mix(7.6, 10.6, seed.a);
	// Wrap in world space. Panning doesn't drag the drops across a building.
	vec2 jitter = pair_hash(seed.xy * 173. + floor(clock / period));
	vec2 target = (seed.xy * field_width + (jitter - .5) * 3.2);
	target = cam + mod(target - cam + .5 * field_width, field_width) - .5 * field_width;
	vec2 drift = vec2(.107, .036) + (jitter - .5) * vec2(.058, .035);
	float bottom = has_shore && target.y < shore_z ? -1.6 : 0.;
	float y = (flight - fall) * speed + bottom;
	vec3 tip = vec3(target.x - y * drift.x, ground_y + y, target.y - y * drift.y);
	float dist = length(tip - CAMERA_POSITION_WORLD);
	float fade = (1. - smoothstep(16., 23., length(cam - target))) * smoothstep(.65, 2.45, dist);
	vec3 pos = tip;
	effect = 0.;
	age = 0.;
	coverage = 0.;
	if (fall < flight) {
		// Keep a thin continuous streak even below the physical pixel width.
		float depth = max(.001, -(VIEW_MATRIX * vec4(tip, 1.)).z);
		float texel = 2. * depth / (VIEWPORT_SIZE.y * abs(PROJECTION_MATRIX[1][1]));
		float physical = clamp(.006 + .00064 * dist, .007, .022);
		float width = clamp(max(physical, 1.06 * texel), .007, .093);
		if (VERTEX.z < .5 && fade > 0. && !blocked(tip, drift, width)) {
			vec3 up = normalize(vec3(-drift.x, 1., -drift.y));
			vec3 across = cross(up, INV_VIEW_MATRIX[2].xyz);
			across = length(across) > .001 ? normalize(across) : INV_VIEW_MATRIX[0].xyz;
			float span = (.163 + .151 * jitter.y) * (.78 + .32 * strength);
			pos += across * (uv.x * width) + up * (UV.y * span);
			coverage = (.34 + .31 * jitter.x) * fade * smoothstep(0., .17, fall);
			coverage *= pow(physical / width, .79);
		}
	} else if ((!has_shore || target.y > shore_z + .18) && fade > 0.) {
		age = clamp((fall - flight) / .36, 0., 1.);
		pos = vec3(target.x, ground_y + .013, target.y);
		if (!blocked(pos, drift, .165)) {
			float size = .121 + .034 * jitter.x;
			float shore = has_shore ? smoothstep(.18, .84, target.y - shore_z) : 1.;
			if (VERTEX.z > .5) {
				effect = 1.;
				pos.xz += uv * size;
				coverage = fade * shore * .54 * (1. - age * age);
			} else if (age < .59) {
				effect = 2.;
				pos += INV_VIEW_MATRIX[0].xyz * uv.x * size;
				pos.y += UV.y * size;
				coverage = fade * shore * .79 * (1. - smoothstep(.13, .59, age));
			}
		}
	}
	coverage *= mix(.32, 1., sqrt(strength));
	POSITION = coverage > .001 ? PROJECTION_MATRIX * VIEW_MATRIX * vec4(pos, 1.) : vec4(2., 2., 2., 1.);
}

void fragment() {
	vec2 uv = UV * 2. - 1.;
	float alpha;
	if (effect < .5) {
		// A soft tapered streak, brighter at the falling tip.
		alpha = (1. - smoothstep(.12, 1., abs(uv.x))) * (1. - smoothstep(.06, 1., UV.y));
		alpha *= smoothstep(0., .14, UV.y);
	} else if (effect < 1.5) {
		float r = length(uv);
		float radius = .09 + .78 * age * (1.63 - .63 * age);
		float border = clamp(fwidth(r), .041, .26);
		alpha = 1. - smoothstep(.019, .064 + border, abs(r - radius));
		alpha *= (1. - smoothstep(.81, .99, r)) * (1. - age) / (1. + 3. * border);
	} else {
		float t = age / .59;
		vec2 bead = vec2(abs(uv.x), UV.y) - vec2(.055 + .69*t, 2.29*t*(1.-t));
		float spark = 1. - smoothstep(.035, .13, length(bead * vec2(1., 1.36)));
		float burst = 1. - smoothstep(.023, .118, length(vec2(uv.x, UV.y - 3.21*t*(1.-t))));
		alpha = max(spark, burst * .8);
	}
	vec3 tint = mix(vec3(.38, .58, .77), vec3(.82, .94, .99), daylight);
	ALBEDO = OUTPUT_IS_SRGB ? tint : pow(tint, vec3(2.2));
	ALPHA = coverage * alpha;
}
