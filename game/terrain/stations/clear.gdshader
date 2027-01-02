shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, blend_mix, depth_draw_never, shadows_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 透明玻璃：看得到后面；斜着看反光多；两道斜的亮光说明这里有玻璃
uniform vec3 low = vec3(.83, .92, .97);
uniform vec3 high = vec3(.53, .72, .90);
uniform vec3 warm : source_color = vec3(1., .80, .52);
uniform float daylight = 1.;
varying vec3 at;
varying vec3 face;
varying vec3 wp;
void vertex() {
	at = VERTEX;
	face = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 v = normalize(wp - CAMERA_POSITION_WORLD), n = normalize(face);
	n *= -sign(dot(n, v) + 1e-5);
	vec3 r = reflect(v, n);
	float f = pow(1. - abs(dot(n, v)), 3.);
	vec3 c = hex_lin(mix(low, high, smoothstep(0., .7, r.y)));
	float u = abs(n.y) > .5 ? dot(at, vec3(.55, 0., .55)) : (at.x + at.z) * .62 + at.y * .75;
	float k = fract(u * .36 + v.x * .05), w = max(fwidth(k), .004);
	float band = smoothstep(.10 - w, .10 + w, k) * (1. - smoothstep(.25 - w, .25 + w, k)) + .6 * smoothstep(.31 - w, .31 + w, k) * (1. - smoothstep(.35 - w, .35 + w, k));
	vec3 x = before_tonemap(mix(warm * .5, c * .94, daylight));
	EMISSION = OUTPUT_IS_SRGB ? lin_hex(x) : x;
	ALBEDO = vec3(0.);
	ALPHA = clamp(.15 + .55 * f + .17 * band, 0., .85) * mix(.6, 1., daylight);
}
