shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 叶子和花：一团叶子上面亮、偏黄，下面深、偏青；跟着风轻轻动
uniform float indoor = 0.;          // 1 = 屋里的盆栽：晚上灯亮着，叶子也亮
varying vec3 face;
float night() {return 1. - smoothstep(.45, .95, max(sun_k.r, max(sun_k.g, sun_k.b)));}
varying float lamp_lit;          // 晚上灯照多亮：出模型时烘在第二套 UV
void vertex() {
	lamp_lit = UV2.x;
	float ph = dot(VERTEX.xz, vec2(.76, .63));
	VERTEX.xz += vec2(.008, .005) * sin(TIME * 1.65 + ph) * sin(TIME * .71 + VERTEX.y * 4.3);
	face = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 n = normalize(face), e, al;
	float u = smoothstep(-.7, .9, n.y);
	vec3 a = clamp(COLOR.rgb, 0., 1.) * mix(vec3(.74, .86, .92), vec3(1.26, 1.18, .96), u) * mix(.62, 1., COLOR.a);
	vec3 sh = shade_sky * mix(.80, 1.12, u);
	sh = mix(sh, vec3(.70, .70, .68) * mix(.70, 1.05, u) * mix(vec3(.9, .78, .62), vec3(1.), (1. - night())) / max(day_sky, vec3(.01)), indoor);
	sh += vec3(1.02, .80, .53) * clamp(lamp_lit * 2.1, 0., 1.05) * night() * (1. - indoor) / max(day_sky, vec3(.01));
	anime(a, sh, e, al);
	EMISSION = e;
	ALBEDO = lamp_albedo(a);
	sun_over = over(al, a);
	ROUGHNESS = 1.;
}
void light() {
	DIFFUSE_LIGHT += (LIGHT_IS_DIRECTIONAL ? sun_over : vec3(1.)) * sun_part(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, 1.);
}
