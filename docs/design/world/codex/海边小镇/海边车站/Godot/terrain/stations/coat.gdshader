shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/anime_color.gdshaderinc"
// 车站的灰泥、石头、木头、漆。顶点颜色 = 材质本身的颜色（线性），顶点的 A = 角落有多亮（烘好的）
uniform sampler2D grain_tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float grained = 0.;          // 1 = 木纹贴图
uniform float mottle = .05;          // 灰泥、石头上很淡的深浅
uniform vec3 tint = vec3(1.);        // 没有顶点颜色的材料用：sRGB 色号
uniform float q_wood = 0.;          // 自然的木头：1 = 照设计图
uniform float painted = 1.;          // 1 = 用顶点颜色，0 = 用 tint
uniform float glow = 0.;             // 灯罩、楼层字
uniform float daylight = 1.;
uniform float q_glow = 1.;          // 灯罩亮不亮：早上关灯 .2
uniform float q_win = 0.;           // 白天窗光的明暗差
uniform vec3 shade_tint = vec3(1.);          // 屋外影子的颜色再偏一点，只有写了的车站才用
uniform float indoor = 0.;           // 1 = 屋里：窗光和灯光，比外面的影子亮、暖，晚上也亮着
varying vec3 at;
varying vec3 face;
float night() {return 1. - smoothstep(.45, .95, max(sun_k.r, max(sun_k.g, sun_k.b)));}
varying float win;               // 屋里：窗光照多亮，第二套 UV 的 y 的小数部分
varying float joint;             // 1 = 石缝的面：第二套 UV 的 y
varying float lamp_lit;          // 晚上灯照多亮：出模型时烘在第二套 UV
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
	lamp_lit = UV2.x;
	joint = indoor > .5 ? floor(UV2.y + .01) : UV2.y;
	win = indoor * (UV2.y - joint) * 2.;
	at = VERTEX;
	face = (MODEL_MATRIX * vec4(NORMAL, 0.)).xyz;
	q_w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 n = normalize(face), f = abs(n);
	vec2 p = f.y > max(f.x, f.z) ? at.xz : (f.x > f.z ? at.zy : at.xy);
	vec3 a = mix(hex_lin(tint), clamp(COLOR.rgb, 0., 1.), painted);
	float pale = smoothstep(.34, .55, dot(a, vec3(.3, .6, .1)));          // 刷了浅色的木头
	float ao = mix(1., clamp(COLOR.a, 0., 1.), painted);
	ao = pow(ao, q_ao);
	ao = mix(ao, 1., .15 * indoor * max(n.y, 0.));
	a *= mix(vec3(1.), hex_lin(texture(grain_tex, UV).rgb), min(grained * mix(1., .38, pale) * (1. - .55 * indoor * smoothstep(.6, .9, n.y)) * mix(q_detail, 1.15, q_wood) * q_line, 1.3) * (1. - q_fade * (1. - exp(-length(VERTEX) / mix(14., 34., q_wood)))));
	a = q_joint_col(a, joint, length(VERTEX));
	// 木头：木纹淡、走近才清楚；大片的深浅慢慢变，冷暖也差一点；靠近檐下和脚的地方略灰。不做旧
	if (q_wood > 0. && grained > .01) {
		float w1 = soft(at.xz * vec2(.55) + at.y * vec2(.21, .33)), w2 = soft(vec2(dot(at.xz, vec2(1., .83)) * 2.4, at.y * .45) + 11.);
		float g = dot(a, vec3(.3, .6, .1));
		a = mix(a, vec3(g), .03 * q_wood);
		a *= mix(vec3(1.), vec3(.965, 1.005, .90), q_wood * (1. - pale));
		a *= vec3(1.) + q_wood * (1. - .6 * pale) * (1. - .8 * indoor * smoothstep(.6, .9, n.y)) * (w1 * vec3(.40, .42, .46) + w2 * vec3(.34, .36, .30));
		a *= mix(vec3(1.), vec3(.90, .93, .98), q_wood * (1. - smoothstep(.35, .9, ao)));
	}
	// 手刷的深浅：大块的慢，小块的轻；深的地方偏暖
	float near = 1. - smoothstep(25., 80., length(VERTEX));
	float s = soft(p * .33 + 7.) * 1.1 + soft(p * .9) * .8 + soft(p * vec2(2.9, 2.1)) * .45 * near;
	a *= vec3(1.) + mottle * q_detail * (1. - q_fade * (1. - exp(-length(VERTEX) / 14.))) * s * vec3(1.7, 2.0, 2.5);
	a *= mix(vec3(.80, .74, .70), vec3(1.), smoothstep(.15, .85, ao));          // 角落积的灰，晒到太阳也看得到
	// 暗面：朝天的偏紫蓝，朝下、靠地的偏暖
	vec3 sh = mix(shade_sky * vec3(1.05, 1.02, 1.12), shade_low, clamp(.18 - n.y * .55, 0., .75));
	sh = mix(sh, shade_side * (grained > .01 ? vec3(1.05) : vec3(.70, .78, .90)), q_side * (1. - indoor) * (1. - smoothstep(.15, .75, n.y) * (grained > .01 ? .2 : 1.)));
	sh *= 1. + .12 * max(n.y, 0.) - .16 * max(-n.y, 0.);
	float foot = mix(ao, smoothstep(.45, .97, ao), q_eave * (1. - indoor));          // 屋檐下、柱脚：把烤好的柔暗拉开一点
	sh *= mix(vec3(.77, .75, .84), vec3(1.05), ao) * mix(vec3(1.), mix(vec3(.74, .75, .80), vec3(1.), foot), q_eave * (1. - indoor));
	a *= mix(vec3(1.), mix(vec3(.80, .77, .76), vec3(1.), foot), q_eave * (1. - indoor));
	sh = mix(sh, mix(vec3(.58, .51, .50), vec3(.94, .885, .82), smoothstep(.1, .95, ao)) * (1. + .07 * n.y), indoor) / mix(vec3(1.), max(day_sky, vec3(.01)) / vec3(.86, .74, .58) * mix(1., .86, daylight), indoor * (1. - daylight));
	sh *= mix(vec3(1.), mix(vec3(.66, .60, .62), vec3(1.14, 1.07, .97), smoothstep(.0, .5, lamp_lit)), q_pool * indoor);          // 屋里：灯下亮一点、暖一点，远离灯的角落暗一点
	sh *= mix(vec3(1.), vec3(.42, .38, .46), indoor * smoothstep(.6, .9, n.y) * (1. - pow(ao, 2.2 * q_foot)));          // 屋里家具脚下的影子
	sh *= mix(vec3(1.), mix(vec3(.93, .885, .85), vec3(1.52, 1.45, 1.34), smoothstep(0., .55, win)), indoor * daylight * q_win);          // 白天的窗光：窗边亮，里面静下来
	sh *= mix(shade_tint, vec3(1.), indoor);
	vec3 e, al;
	sh += vec3(1.22, .78, .40) * clamp(lamp_lit * 2.1, 0., 1.05) * night() * (1. - indoor) / max(day_sky, vec3(.01));
	anime_q(a, sh, length(VERTEX), max(n.y, 0.), e, al);
	float lamp = glow * mix(1., .72, daylight) * q_glow;
	EMISSION = mix(e, OUTPUT_IS_SRGB ? lin_hex(before_tonemap(a)) : before_tonemap(a), lamp);
	ALBEDO = lamp_albedo(a) * (1. - lamp);
	sun_over = over(al, a);
	ROUGHNESS = 1.;
}
void light() {
	DIFFUSE_LIGHT += (LIGHT_IS_DIRECTIONAL ? q_shade(q_w, normalize(face).y) : 1.) * (LIGHT_IS_DIRECTIONAL ? sun_over : vec3(1.)) * sun_part(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, 0.) * (LIGHT_IS_DIRECTIONAL ? q_rim_k(NORMAL, VIEW, normalize(face).y) : 1.);
}
