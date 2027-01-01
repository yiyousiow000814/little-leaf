shader_type spatial;
render_mode unshaded, cull_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 窗玻璃：灰蓝，上浅下深，一宽一窄两道斜的反光；晚上透出暖光
uniform vec3 top : source_color = vec3(.60, .70, .73);
uniform vec3 low : source_color = vec3(.37, .43, .51);
uniform vec3 gleam : source_color = vec3(.70, .79, .82);
uniform vec3 warm : source_color = vec3(1., .80, .52);
uniform float daylight = 1.;
varying vec3 at;
varying vec3 face;
void vertex() {
	at = VERTEX;
	face = NORMAL;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	float u = dot(at.xz, vec2(-face.z, face.x));
	float k = fract((u * .8 + at.y + dot(INV_VIEW_MATRIX[3].xz, vec2(-face.z, face.x)) * .05) * .42);
	float w = max(fwidth(k), .002);
	float band = smoothstep(.10 - w, .10 + w, k) * (1. - smoothstep(.27 - w, .27 + w, k));
	band += .7 * smoothstep(.33 - w, .33 + w, k) * (1. - smoothstep(.375 - w, .375 + w, k));
	vec3 c = mix(low, top, clamp(UV.y, 0., 1.));
	c = mix(c, gleam, band * .55);
	vec3 x = before_tonemap(mix(warm * .92, c, daylight));
	ALBEDO = OUTPUT_IS_SRGB ? lin_hex(x) : x;
}
