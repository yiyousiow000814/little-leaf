shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/anime_color.gdshaderinc"
// 车站的灰泥、石头、木头、漆。顶点颜色 = 材质本身的颜色（线性），顶点的 A = 角落有多亮（烘好的）
uniform sampler2D grain_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float grained = 0.;          // 1 = 木纹贴图
uniform float mottle = .05;          // 灰泥、石头上很淡的深浅
uniform vec3 tint = vec3(1.);        // 没有顶点颜色的材料用：sRGB 色号
uniform float painted = 1.;          // 1 = 用顶点颜色，0 = 用 tint
uniform float glow = 0.;             // 灯罩、楼层字
uniform float daylight = 1.;
uniform float indoor = 0.;           // 1 = 屋里：窗光和灯光，比外面的影子亮、暖，晚上也亮着
uniform float kind = 0.;
varying vec3 wpos;
varying vec3 at;
varying vec3 face;
float h2(vec2 p) {
	vec3 q = fract(p.xyx * vec3(.1031, .11369, .13787));
	q += dot(q, q.yzx + 19.19);
	return fract((q.x + q.y) * q.z);
}
float soft(vec2 p) {
	vec2 a = floor(p), b = fract(p);
	b = b * b * b * (b * (b * 6. - 15.) + 10.);
	return mix(mix(h2(a), h2(a + vec2(1, 0)), b.x), mix(h2(a + vec2(0, 1)), h2(a + vec2(1)), b.x), b.y) - .5;
}
void vertex() {
	at = VERTEX;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	face = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz;
	q_w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 n = normalize(face), f = abs(n);
	vec2 p = f.y > max(f.x, f.z) ? at.xz : (f.x > f.z ? at.zy : at.xy);
	vec3 a = mix(hex_lin(tint), COLOR.rgb, painted);
	float near = 1. - smoothstep(25., 80., length(VERTEX));
	if (kind > .5) {          // 铺石板
		vec2 q = wpos.xz / vec2(.62, .95); q.x += .0; float r = floor(q.x); q.y += .5 * mod(r, 2.); vec2 c = floor(q), w = abs(fract(q) - .5);
		a *= .95 + .12 * h2(c + 3.); vec2 fw = fwidth(q);
		a *= mix(1., .70, max(smoothstep(.5 - .012 - fw.x, .5 - .012, w.x), smoothstep(.5 - .008 - fw.y, .5 - .008, w.y)) * near);
	}
	float ao = mix(1., COLOR.a, painted);
	a *= mix(vec3(1.), hex_lin(texture(grain_tex, UV).rgb), grained * q_detail * (1. - q_fade * (1. - exp(-length(VERTEX) / 14.))));
	// 手刷的深浅：大块的慢，小块的轻；深的地方偏暖
	float s = soft(p * .33 + 7.) * 1.1 + soft(p * .9) * .8 + soft(p * vec2(2.9, 2.1)) * .45 * near;
	a *= vec3(1.) + mottle * q_detail * (1. - q_fade * (1. - exp(-length(VERTEX) / 14.))) * s * vec3(1.7, 2.0, 2.5);
	a *= mix(vec3(.80, .74, .70), vec3(1.), smoothstep(.25, .95, ao));          // 角落积的灰，晒到太阳也看得到
	// 暗面：朝天的偏紫蓝，朝下、靠地的偏暖
	vec3 sh = mix(shade_sky * vec3(1.05, 1.02, 1.12), shade_low, clamp(.18 - n.y * .55, 0., .75));
	sh = mix(sh, shade_side, q_side * (1. - indoor) * (1. - smoothstep(.15, .75, n.y)));
	sh *= 1. + .12 * max(n.y, 0.) - .16 * max(-n.y, 0.);
	sh *= mix(vec3(.68, .66, .76), vec3(1.07), ao);
	sh = mix(sh, mix(vec3(.58, .51, .50), vec3(.94, .885, .82), smoothstep(.1, .95, ao)) * (1. + .07 * n.y), indoor) / mix(vec3(1.), max(day_sky, vec3(.01)) / vec3(.86, .74, .58) * mix(1., .86, daylight), indoor * (1. - daylight));
	vec3 e, al;
	anime_q(a, sh, length(VERTEX), max(n.y, 0.), e, al);
	float lamp = glow * mix(1., .72, daylight);
	EMISSION = mix(e, OUTPUT_IS_SRGB ? lin_hex(before_tonemap(a)) : before_tonemap(a), lamp);
	ALBEDO = lamp_albedo(a) * (1. - lamp);
	sun_over = over(al, a);
	ROUGHNESS = 1.;
}
void light() {
	DIFFUSE_LIGHT += (LIGHT_IS_DIRECTIONAL ? q_shade(q_w, normalize(face).y) : 1.) * (LIGHT_IS_DIRECTIONAL ? sun_over : vec3(1.)) * sun_part(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, 0.);
}
