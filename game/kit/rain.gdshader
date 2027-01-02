shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform float field_width = 48.;
uniform vec2 storm_drift = vec2(0.);
uniform float elapsed = 0.;
uniform float ground_y = 0.;
uniform bool runoff = false;
uniform bool has_terrain = false;
uniform sampler2D terrain : repeat_disable, filter_linear;
uniform vec4 bounds = vec4(0., 0., 1., 1.);
uniform bool has_shore = false;
uniform float shore_z = 0.;
uniform float strength : hint_range(0., 1.) = 1.;
uniform float daylight : hint_range(0., 1.) = 1.;
uniform sampler2D roofs : repeat_disable, filter_nearest;
uniform int cover_count = 0;
varying flat float coverage;
varying flat float effect;
varying flat float age;

vec2 surface_at(vec2 p) {
	vec2 uv = (p - bounds.xy) / bounds.zw;
	if (has_terrain && all(greaterThanEqual(uv, vec2(0.))) && all(lessThanEqual(uv, vec2(1.)))) {
		vec2 h = textureLod(terrain, uv, 0.).rg;
		return vec2(h.x + max(0., h.y), smoothstep(.001, .018, h.y));
	}
	return vec2(ground_y, 0.);
}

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
	vec2 jitter;
	vec2 target;
	vec2 drift;
	vec2 surface;
	float impact;
	float span;
	vec3 tip;
	float opacity = 1.;
	float width_scale = 1.;
	bool thread = runoff && VERTEX.z > 1.5;
	if (runoff) {
		// The transformed instance origin is the lip of the eave. Slow beads
		// stretch under gravity into brief strings on the wetter sections.
		vec3 start = MODEL_MATRIX[3].xyz;
		vec2 outwards = normalize(MODEL_MATRIX[2].xz) * (2. * seed.a - 1.);
		vec2 along = normalize(MODEL_MATRIX[0].xz);
		float period = 1.33 + .91 * seed.z;
		float clock = elapsed + seed.x * period;
		float drop_time = mod(clock, period);
		jitter = pair_hash(seed.xy * 247. + floor(clock / period));
		vec2 runoff_offset = outwards * (.088 + .128 * jitter.x) + along * (jitter.y - .5) * .069;
		target = start.xz + runoff_offset;
		surface = surface_at(target);
		float fall_height = max(0., start.y - surface.x);
		float duration = max(.001, sqrt(fall_height / 4.905));
		float fraction = min(drop_time / duration, 1.);
		float chain = smoothstep(.77, .96, seed.y) * smoothstep(.32, .86, strength);
		float flow = .11 + .89 * seed.y;
		opacity = smoothstep(.0, .11, drop_time) * smoothstep(.0, .028, fall_height);
		opacity *= smoothstep(flow - .22, flow, strength);
		float y = fall_height * (1. - fraction * fraction);
		tip = vec3(start.x, surface.x + y, start.z);
		tip.xz += runoff_offset * fraction;
		drift = runoff_offset / max(.5, 2. * fraction * fall_height);
		span = min(.031 + drop_time * (.21 + chain * 1.2), .016 + fall_height - y);
		width_scale = 1.53 + chain * .41;
		impact = drop_time - duration;
		if (thread) {
			// A few seams collect a heavier flow. The feeder thread thins and
			// breaks off instead of extending from roof to ground like a curtain.
			float surge = smoothstep(.0, .32, drop_time) * (1. - smoothstep(.47, .84, drop_time));
			span = min(fall_height, (.037 + chain * .59) * surge);
			drift = runoff_offset * .31;
			tip = start + normalize(vec3(drift.x, -1., drift.y)) * span;
			width_scale = 1.22;
			opacity *= chain * surge;
			impact = -1.;
		}
	} else {
		float period = 2.39 + seed.a * .51;
		float clock = elapsed + seed.z * period;
		float fall = mod(clock, period);
		float flight = period - .36;
		float speed = mix(7.6, 10.6, seed.a);
		// Wrap in world space. Panning doesn't drag the drops across a building.
		jitter = pair_hash(seed.xy * 173. + floor(clock / period));
		target = seed.xy * field_width + (jitter - .5) * 3.2;
		target = cam + mod(target - cam + .5 * field_width, field_width) - .5 * field_width;
		float gust = sin(.14 * target.x + .073 * target.y - .95 * elapsed);
		drift = vec2(.084 + .037 * gust, .031) + (jitter - .5) * vec2(.045, .026);
		if (length(storm_drift) > 0.) drift = storm_drift*(1.+.05*gust);
		float bottom = has_shore && target.y < shore_z ? -1.6 : 0.;
		surface = surface_at(target);
		float y = (flight - fall) * speed + bottom;
		tip = vec3(target.x - y * drift.x, surface.x + y, target.y - y * drift.y);
		impact = fall - flight;
		span = (.155 + .17 * jitter.y) * (.71 + .34 * strength);
		opacity = smoothstep(0., .17, fall);
	}
	bool storm = length(storm_drift) > 0.;
	if (storm && !runoff) span *= 1. + .62 * strength;
	float dist = length(tip - CAMERA_POSITION_WORLD);
	float fade = (1. - smoothstep(16., 23., length(cam - target))) * smoothstep(.65, 2.45, dist);
	vec3 pos = tip;
	effect = 0.;
	age = 0.;
	coverage = 0.;
	if (impact < 0.) {
		// Keep a thin continuous streak even below the physical pixel width.
		float depth = max(.001, -(VIEW_MATRIX * vec4(tip, 1.)).z);
		float texel = 2. * depth / (VIEWPORT_SIZE.y * abs(PROJECTION_MATRIX[1][1]));
		float physical = clamp(.006 + .00064 * dist, .007, .022) * width_scale;
		float width = clamp(max(physical, 1.06 * texel), .007, .093);
		if ((VERTEX.z < .5 || thread) && fade > 0. && (runoff || !blocked(tip, drift, width))) {
			vec3 up = normalize(vec3(-drift.x, 1., -drift.y));
			vec3 across = cross(up, INV_VIEW_MATRIX[2].xyz);
			across = length(across) > .001 ? normalize(across) : INV_VIEW_MATRIX[0].xyz;
			pos += across * (uv.x * width) + up * (UV.y * span);
			coverage = (runoff ? .86 : .31 + .31 * jitter.x) * fade;
			if (thread) {
				effect = -1.;
			}
			coverage *= pow(physical / width, .79) * (storm && !runoff ? 1.45 : 1.);
		}
	} else if (impact < .36 && (!has_shore || target.y > shore_z + .24) && fade > 0.) {
		age = clamp(impact / .36, 0., 1.);
		pos = vec3(target.x, surface.x + .009, target.y);
		float size = (.108 + .033 * jitter.x) * (1. + .34 * surface.y + (runoff ? .3 : 0.));
		if (storm) size=.055;
		if (runoff || !blocked(pos, drift, size)) {
			float shore = has_shore ? smoothstep(.24, .84, target.y - shore_z) : 1.;
			if (VERTEX.z > .5) {
				effect = 1.;
				pos.xz += uv * size;
				pos.y = surface_at(pos.xz).x + .009;
				coverage = fade * shore * (.38 + .45 * surface.y) * (1. - age * age);
			} else if (age < .59) {
				effect = 2.;
				pos += INV_VIEW_MATRIX[0].xyz * uv.x * size;
				pos.y += UV.y * size;
				coverage = fade * shore * .79 * (1. - smoothstep(.13, .59, age));
			}
		}
	}
	coverage *= opacity * mix(.32, 1., sqrt(strength));
	POSITION = coverage > .001 ? PROJECTION_MATRIX * VIEW_MATRIX * vec4(pos, 1.) : vec4(2., 2., 2., 1.);
}

void fragment() {
	vec2 uv = UV * 2. - 1.;
	float alpha;
	if (effect < -.5) {
		alpha = (1. - smoothstep(.07, .92, abs(uv.x))) * smoothstep(0., .61, UV.y);
	} else if (effect < .5) {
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
	if (length(storm_drift)>0.) tint = vec3(.859,.91,.965);
	ALBEDO = OUTPUT_IS_SRGB ? tint : pow(tint, vec3(2.2));
	ALPHA = coverage * alpha;
	if (length(storm_drift)>0. && effect<.5) ALPHA=min(.27,ALPHA);
}
