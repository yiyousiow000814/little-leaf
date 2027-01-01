shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/palette.gdshaderinc"
// 车站的灰泥、石头、木头、漆：颜色在顶点里（线性），受光和暗面只有两层，边很干净
uniform sampler2D grain_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float grained = 0.;          // 1 = 木纹贴图
uniform float mottle = .05;          // 很淡的深浅，像手刷的
uniform vec3 tint = vec3(1.);        // 没有顶点颜色的材料用：sRGB 色号
uniform float painted = 1.;          // 1 = 用顶点颜色，0 = 用 tint
uniform float glow = 0.;             // 灯罩、楼层字：白天淡淡亮着，晚上是灯
uniform float daylight = 1.;
varying vec3 at;
varying vec3 face;
float h2(vec2 p) {
	vec3 q = fract(p.xyx * vec3(.1031, .11369, .13787));
	q += dot(q, q.yzx + 19.19);
	return fract((q.x + q.y) * q.z);
}
float soft(vec2 p) {
	vec2 a = floor(p), b = fract(p);
	b = b * b * (3. - 2. * b);
	return mix(mix(h2(a), h2(a + vec2(1, 0)), b.x), mix(h2(a + vec2(0, 1)), h2(a + vec2(1)), b.x), b.y) - .5;
}
void vertex() {
	at = VERTEX;
	face = NORMAL;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 f = abs(face);
	vec2 p = f.y > max(f.x, f.z) ? at.xz : (f.x > f.z ? at.zy : at.xy);
	vec3 c = mix(hex_lin(tint), COLOR.rgb, painted);
	c *= mix(vec3(1.), hex_lin(texture(grain_tex, UV).rgb), grained);
	c = lin_hex(c);
	float far = 1. - smoothstep(20., 70., length(VERTEX));
	c *= 1. + mottle * (soft(p * .7) + .7 * soft(p * 2.3) + .5 * far * soft(p * 7.));
	ALBEDO = OUTPUT_IS_SRGB ? c : hex_lin(c);
	ROUGHNESS = 1.;
	EMISSION = ALBEDO * glow * mix(1.25, .42, daylight);
}
void light() {
	DIFFUSE_LIGHT += two_tone(NORMAL, LIGHT) * ATTENUATION * LIGHT_COLOR / PI;
}
