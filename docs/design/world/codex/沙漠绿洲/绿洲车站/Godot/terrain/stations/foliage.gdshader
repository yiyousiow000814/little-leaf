shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/anime_color.gdshaderinc"
// 叶子和花：一团叶子上面亮、偏黄，下面深、偏青；跟着风轻轻动
uniform float indoor = 0.;          // 1 = 屋里的盆栽：晚上灯亮着，叶子也亮
uniform float tall = 0.;          // 1 = 大树：会弯；0 = 花、盆栽，只轻轻抖
varying vec3 face;
float night() {return 1. - smoothstep(.45, .95, max(sun_k.r, max(sun_k.g, sun_k.b)));}
varying float lamp_lit;          // 晚上灯照多亮：出模型时烘在第二套 UV
void vertex() {
	lamp_lit = UV2.x;
	float ph = dot(VERTEX.xz, vec2(.76, .63));
	VERTEX.xz += vec2(.008, .005) * sin(TIME * 1.65 + ph) * sin(TIME * .71 + VERTEX.y * 4.3);
	// 树：整棵跟着一阵阵的风轻轻弯，越高越多；每棵不同时。影子用同一步，所以地上的光斑也跟着动
	float root = dot(MODEL_MATRIX[3].xz, vec2(.045, .031)), hi = clamp(VERTEX.y / 16., 0., 1.) * tall;
	float gust = .55 + .45 * sin(TIME * .38 - root);
	VERTEX.xz += vec2(.85, .53) * hi * hi * .16 * gust * (.5 + sin(TIME * 1.15 - root * 3.));
	VERTEX.y += tall * .035 * gust * sin(TIME * 2.3 + ph * 1.7 + root * 5.) * smoothstep(1.5, 5., VERTEX.y);
	face = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz;
	q_w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 n = normalize(face), e, al;
	float u = mix(.5, smoothstep(-.7, .9, n.y), q_leaf);
	vec3 a = clamp(COLOR.rgb, 0., 1.) * mix(vec3(.74, .86, .92), vec3(1.26, 1.18, .96), u) * mix(mix(.87, .62, q_leaf), 1., COLOR.a);
	a = max(mix(vec3(dot(a, vec3(.3, .6, .1))), a, q_sat), vec3(0.));
	vec3 sh = mix(shade_sky, vec3(.50, .56, .58), q_side * .7) * mix(.80, 1.12, u);
	sh = mix(sh, vec3(.70, .70, .68) * mix(.70, 1.05, u) * mix(vec3(.9, .78, .62), vec3(1.), (1. - night())) / max(day_sky, vec3(.01)), indoor);
	sh += vec3(1.22, .78, .40) * clamp(lamp_lit * 2.1, 0., 1.05) * night() * (1. - indoor) / max(day_sky, vec3(.01));
	a *= mix(1., .80, smoothstep(60., 160., length(VERTEX)) * q_side);          // 远处的树成一片深色，不发白
	anime_q(a, sh, length(VERTEX), max(n.y, 0.), e, al);
	EMISSION = e;
	ALBEDO = lamp_albedo(a);
	sun_over = over(al, a);
	ROUGHNESS = 1.;
}
void light() {
	DIFFUSE_LIGHT += (LIGHT_IS_DIRECTIONAL ? q_shade(q_w, 0.) : 1.) * (LIGHT_IS_DIRECTIONAL ? sun_over : vec3(1.)) * sun_part(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, 1.);
}
