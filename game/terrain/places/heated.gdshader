shader_type spatial;
#ifdef PAINTED
// The village ground around it is painted light: share its sun and dusk tint.
render_mode cull_disabled, fog_disabled, ambient_light_disabled, specular_disabled;
#include "res://terrain/worldlight.gdshaderinc"
#else
render_mode cull_disabled, diffuse_burley;
#endif
// Heated slab of a crossing in the snow. UV: metres across and along the road.
// UV2.x: bar phase + 100 * number of bars. UV2.y: metres inside the melt edge.
// COLOR.r: 0 road, 0.2 tactile plate, 0.3 its ridges, 0.5 kerb, 1 pavement. On the rim g is height, b is cover.
uniform sampler2D grain : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 sky_tone : source_color = vec3(.59,.72,.86);
#include "res://town/relative.gdshaderinc"
varying vec4 part;
varying vec3 up;

void vertex() {
	part = COLOR;
	up = NORMAL;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
	// Pull straight towards the eye: same place on screen, clear of the street below.
	vec4 close = inverse(PROJECTION_MATRIX) * POSITION;
	float above = max(.5, INV_VIEW_MATRIX[3].y - (MODEL_MATRIX * vec4(VERTEX, 1.)).y);
	POSITION = PROJECTION_MATRIX * vec4(close.xyz / close.w * (1. - min(.0015, .007 / above)), 1.);
}

vec3 linear(vec3 c) { return pow(c, vec3(2.2)); }

#ifdef PAINTED
vec3 painted(vec3 c, float depth) {
	vec3 n = normalize(up);
#ifndef RIM
	n = normalize(mix(n, vec3(0., 1., 0.), .7 * smoothstep(.6, .9, n.y))); // no facets on the drape
#endif
	c *= .80 + .20 * max(0., n.y) + .48 * (dot(n, lightdir) - lightdir.y);
	return world_air(OUTPUT_IS_SRGB ? c : linear(max(c, vec3(0.))), depth);
}
#endif

void fragment() {
	float broad = texture(grain, UV / 5.3).r;
	float mid = texture(grain, UV / 1.35 + .37).r;
	float fine = texture(grain, UV / .23).r;
	float grit = texture(grain, UV / .071).r;
	float depth = length(VERTEX);
	float close = 1. - smoothstep(5., 24., depth);
#ifdef RIM
	// Fresh side white, melting side glassy and blue-grey.
	float melt = smoothstep(-.17, .06, UV2.y + (mid - .5) * .16);
	float body = part.g * .55 + .45 * smoothstep(.36, .66, mid);
	vec3 snow = mix(vec3(.735,.785,.845), vec3(.845,.875,.915), body);
	vec3 slush = mix(vec3(.40,.465,.53), vec3(.68,.74,.80), smoothstep(.36, .66, fine * .45 + mid * .55));
	vec3 c = mix(snow, slush, melt * .9) * (1. + (grit - .5) * .12 * close);
#ifdef PAINTED
	vec3 col = painted(c, depth);
	EMISSION = col * .57;
	ALBEDO = col * .43;
#else
	ALBEDO = linear(c) * .60;
	ROUGHNESS = mix(.86, .30, melt);
	SPECULAR = mix(.25, .5, melt);
#endif
	ALPHA = clamp(part.b * 1.5 + (fine - .5) * .9 * (1. - part.b) - .12 , 0., 1.) * step(.004, part.b);
#else
	float walk = step(.75, part.r);
	float kerb = step(.4, part.r) * (1. - walk);
	// Dark fine asphalt with pale chips; a stone pavement keeps its slabs.
	vec3 c = vec3(.215,.228,.248) * (.86 + .30 * broad) + (fine - .5) * .09 * close;
	c += vec3(.075,.078,.08) * smoothstep(.58, .76, grit) * close;
	vec2 slab = UV / vec2(.6,.4); slab.x += .5 * mod(floor(slab.y), 2.);
	vec2 gap = abs(fract(slab) - .5) * vec2(.6,.4);
	float px = max(fwidth(UV.x), fwidth(UV.y));
	float joint = max(smoothstep(.292 - px, .297, gap.x), smoothstep(.192 - px, .197, gap.y)) * (1. - smoothstep(.02, .09, px));
	float tone = fract(sin(dot(floor(slab), vec2(12.98,78.23))) * 437.5);
	vec3 stone = vec3(.425,.445,.47) * (.92 + .13 * tone + .12 * (broad - .5)) + (fine - .5) * .06 * close;
	c = mix(c, stone * (1. - .42 * joint), walk);
	c = mix(c, vec3(.47,.485,.50) + (fine - .5) * .06 * close, kerb);

	float pad = step(.1, part.r) * (1. - step(.4, part.r));
	c = mix(c, mix(vec3(.875,.635,.215), vec3(.955,.775,.37), step(.25, part.r)) * (.94 + .12 * (broad + fine - 1.) * close), pad);

	// Wide yellow bars: thick paint, rubbed thin on the crowns of the stones.
	float bars = floor((UV2.x + 50.) / 100.);
	float phase = UV2.x - bars * 100.;
	float w = max(fwidth(UV2.x), .002);
	float side = abs(fract(phase) - .5) + (fine - .5) * .012 * close;
	float lane = 1. - smoothstep(.272 - w, .272 + w, side);
	float wy = max(fwidth(UV.y), .002);
	float ends = 1. - smoothstep(1.6 - wy, 1.6 + wy, abs(UV.y) + (mid - .5) * .02);
	float bar = lane * ends * step(0., phase) * step(phase, bars) * (1. - walk) * (1. - pad);
	float worn = smoothstep(.60, .78, grit * .62 + mid * .38) * .55 * close;
	vec3 yellow = vec3(.965,.735,.105) * (.93 + .12 * broad) + (fine - .5) * .05 * close;
	c = mix(c, yellow, bar * (1. - worn));

	// Melt water: a dark soaked margin, thin film elsewhere, no standing pools.
	float edge = 1. - smoothstep(.0, .55, UV2.y + (mid - .5) * .32);
	float film = clamp(smoothstep(.25, .75, broad * .7 + mid * .3) * .7 + edge, 0., 1.);
	c *= mix(1., mix(.78, .90, max(bar, pad)), film);
	// Last crumbs of slush that slid in from the rim.
	float crumb = smoothstep(.60, .66, mid * .55 + fine * .45 + .16 * (1. - smoothstep(0., .26, UV2.y)) - .06);
	crumb *= 1. - smoothstep(.10, .40, UV2.y);
	c = mix(c, vec3(.66,.72,.78), crumb * .85);

	float grazing = 1. - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0., 1.);
	float mirror = (.025 + .62 * pow(grazing, 4.)) * mix(.45, 1., film) * (1. - .55 * max(bar, pad)) * (1. - crumb);
	mirror *= .8 + .5 * (fine - .5) * close;
#ifdef PAINTED
	vec3 col = painted(c * 1.04, depth) * (1. - mirror) + world_mist * mirror * .8;
	EMISSION = col * .57;
	ALBEDO = col * .43;
#else
	ALBEDO = linear(max(c, vec3(.001))) * .66 * (1. - mirror);
	EMISSION = sky_tone * mirror * .55;
	ROUGHNESS = mix(.62, .24, film);
	SPECULAR = .5;
#endif
#endif
}

#ifdef PAINTED
void light() {
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += vec3(ATTENUATION);
	else DIFFUSE_LIGHT += LIGHT_COLOR * ATTENUATION * max(0., dot(NORMAL, LIGHT)) * .35;
}
#endif
