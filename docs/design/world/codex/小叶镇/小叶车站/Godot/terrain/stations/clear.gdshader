shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, blend_mix, depth_draw_never, shadows_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/anime_color.gdshaderinc"
// 共用的透明玻璃：车站、店铺、车窗都用这一份。正面看是清的，带一点淡青；越斜看，天空和树的倒影越清楚
// 高光只有一两道，宽而柔，用世界坐标算，横跨整面窗，不会每格重复。里面那一层 inner=1，没有高光、几乎看不见
uniform vec3 sky_low = vec3(.80, .89, .93);          // 倒影：天边
uniform vec3 sky_high = vec3(.42, .68, .88);         // 倒影：高处的天
uniform vec3 trees = vec3(.40, .57, .63);            // 倒影：天边下面的树林
uniform vec3 body = vec3(.86, .95, 1.0);             // 玻璃本身的淡青
uniform vec3 warm : source_color = vec3(1., .80, .52);
uniform float daylight = 1.;
uniform float inner = 0.;
uniform float room = 0.;             // 1 = 有人的屋子的窗：晚上从外面看是亮的，从里面看不变

uniform float facade = 0.;           // 大于 0：白天从外面看，玻璃带灰蓝、屋里看不太清；从里面看不变。门扇的玻璃（顶点色深）不算，开着的门才不会像灰板

varying vec3 at;
varying vec3 face;
varying vec3 wp;
void vertex() {
	at = VERTEX;
	face = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
float gn(float x) {float i = floor(x), f = fract(x);f = f * f * (3. - 2. * f);return mix(fract(sin(i * 91.7) * 437.5), fract(sin((i + 1.) * 91.7) * 437.5), f);}
void fragment() {
	vec3 v = normalize(wp - CAMERA_POSITION_WORLD), n = normalize(face);
	n *= -sign(dot(n, v) + 1e-5);
	vec3 r = reflect(v, n);
	float f = pow(1. - abs(dot(n, v)), 2.6);
	float az = atan(r.x, r.z) * 7.;          // 树梢高高低低
	float line = .10 + .13 * gn(az) + .05 * gn(az * 3.7 + 5.);
	vec3 c = mix(sky_low, sky_high, smoothstep(.05, .75, r.y));
	c = mix(trees * mix(.85, 1.15, smoothstep(-.1, .2, r.y)), c, smoothstep(line - .03, line + .03, r.y));
	c = hex_lin(mix(body, c, .55 + .45 * f));
	// 两道斜光：一宽一窄，浓淡顺着高度变
	float s = (wp.x + wp.z) * .58 + wp.y * .80 + dot(CAMERA_POSITION_WORLD.xz, vec2(.05));
	float k = fract(s / 5.2);
	float band = smoothstep(.20, .33, k) * (1. - smoothstep(.40, .52, k)) + .55 * smoothstep(.60, .64, k) * (1. - smoothstep(.66, .71, k));
	band *= (.35 + .65 * gn(wp.y * .9 + s * .3)) * (1. - inner) * (1. - step(.5, abs(n.y)));
	c = mix(c, vec3(1.), band * .55);
	float out_day = facade * step(.15, COLOR.g) * step(dot(normalize(face), v), 0.) * daylight * (1. - inner);
	c = mix(c, hex_lin(mix(vec3(.38, .46, .55), vec3(.60, .70, .75), clamp(.5 + r.y * .9, 0., 1.)) + band * vec3(.10, .09, .08)), out_day);
	float outside = step(dot(normalize(face), v), 0.) * (1. - daylight) * room * (1. - inner);          // 面朝外，所以从外面看时法线对着眼睛
	vec3 x = before_tonemap(mix(mix(warm * .5, vec3(1., .66, .27), outside), c * .96, daylight));
	EMISSION = OUTPUT_IS_SRGB ? lin_hex(x) : x;
	ALBEDO = vec3(0.);
	ALPHA = clamp(mix(.13 + .58 * f + .24 * band, .02 + .10 * f, inner), 0., .80) * mix(.45, 1., daylight);
	ALPHA = mix(ALPHA, max(ALPHA, .74), out_day);
	ALPHA = mix(ALPHA, .70, outside);          // 晚上里面亮，倒影变弱
}
