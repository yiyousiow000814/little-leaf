shader_type spatial;
// 室内共用的画法，跟外面、车站用同一套颜色和光线（anime_color.gdshaderinc）。用户 2027-01-01 20:14、20:38 点头的那一套。
// 屋里的光已经算在 light_l0、light_l1 两块立体图里（每 10 厘米一格），窗边亮、里面静下来，都从那里来。
render_mode ambient_light_disabled, specular_disabled, cull_disabled;
#include "anime_color.gdshaderinc"
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float normal_depth = 0.0;
uniform float metal : hint_range(0, 1) = 0.0;
uniform float gloss : hint_range(0, 1) = 0.0;
uniform float thin : hint_range(0, 1) = 0.0;
uniform vec3 glow : source_color = vec3(0.0);
uniform float glow_power = 0.0;
uniform float shade = 0.0;           // 1 = 会拿来做灯罩的材料（布、搪瓷、釉），点灯时灯边上的那一块透亮；room.gd 照材料名字填
uniform float q_glow = 1.0;          // 灯泡亮不亮：早上 .12
uniform float q_win = 1.0;           // 窗边和里面的明暗差
uniform float gain = 0.88;           // 整间多亮
// 窗的中心（u, 高, v），釉和搪瓷上那一小块亮就是窗
uniform vec3 window_pos = vec3(3.65, 1.55, 0.25);
uniform sampler3D light_l0 : filter_linear, repeat_disable;
uniform sampler3D light_l1 : filter_linear, repeat_disable;
// 房间在自己坐标里的最小角和大小（u, 高, v）
uniform vec3 box_min = vec3(1.55, 0.0, 0.40);
uniform vec3 box_size = vec3(3.40, 2.98, 3.56);
uniform mat4 to_room;
uniform float ref_light = 0.058;
uniform float day : hint_range(0, 1) = 1.0;       // 1 白天，0 晚上；傍晚 .5
// 灯（u, 高, v, 远）。晚上灯下亮、角落暗
uniform vec4 lamps[8];
uniform int lamp_n = 0;
// 地面和桌面的软影子（一间房一张小图）：R 地面的影子，G 窗光落在地上，B 桌面的影子，A 桌面的高 / 1.28
uniform sampler2D floor_map : filter_linear, repeat_disable;
uniform vec4 floor_rect = vec4(0.0);
const vec3 W = vec3(0.2126, 0.7152, 0.0722);
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; q_w = wp; }
void fragment() {
	vec3 t0 = texture(albedo_tex, UV).rgb;
	vec3 a = clamp((OUTPUT_IS_SRGB ? hex_lin(t0) : t0) * COLOR.rgb, 0.0, 1.0);      // 材质自己的颜色，线性
	vec3 n = NORMAL;
	if (normal_depth > 0.0) {
		vec3 t = texture(normal_tex, UV).rgb * 2.0 - 1.0;
		t.xy *= normal_depth;
		n = normalize(TANGENT * t.x + BINORMAL * t.y + NORMAL * t.z);
		NORMAL = n;
	}
	vec3 wn = (INV_VIEW_MATRIX * vec4(n, 0.0)).xyz;
	vec3 rp0 = (to_room * vec4(wp, 1.0)).xyz;
	vec3 rn = normalize((to_room * vec4(wn, 0.0)).xyz);
	vec3 rp = rp0 + rn * 0.06;
	vec3 uvw = clamp((rp - box_min) / box_size, vec3(0.0), vec3(1.0));
	vec3 sz = vec3(textureSize(light_l0, 0));
	uvw = (uvw * (sz - 1.0) + 0.5) / sz;
	vec3 l0 = texture(light_l0, uvw).rgb;
	vec3 l1 = texture(light_l1, uvw).rgb * 4.0 - 2.0;
	float dir = clamp(1.0 + dot(l1, rn), 0.12, 2.0);
	if (thin > 0.0) dir = mix(dir, clamp(1.0 + abs(dot(l1, rn)), 1.0, 2.0), 0.35);
	// 门朝着隔壁房间的那一面：已经在这间房外面，只用四周的光，不分方向
	vec3 q0 = max(box_min - rp, rp - box_min - box_size);
	float beyond = max(q0.x, max(q0.y, q0.z));
	dir = mix(dir, 1.0, smoothstep(0.01, 0.06, beyond));
	float L = log2(max(dot(l0 * dir, W) / ref_light, 0.001)) + thin * 0.25;
	float ao = smoothstep(-4.0, -0.9, L), win = smoothstep(-1.5, 2.2, L);
	float foot = 1.0, up_k = 1.0;       // up_k：地面亮一点，家具才分得出来
	if (floor_rect.z > 0.0 && rn.y > 0.6 && beyond < 0.0) {
		vec4 f = texture(floor_map, (rp0.xz - floor_rect.xy) / floor_rect.zw);
		if (rp0.y < 0.035) {
			foot = 0.35 * smoothstep(0.15, 0.95, f.r) + 0.65 * smoothstep(0.05, 0.62, f.r);
			win = mix(win, smoothstep(0.05, 0.70, f.g), 0.6); up_k = 1.12;
		} else if (rp0.y > 0.2 && abs(rp0.y - f.a * 1.28) < 0.022) foot = mix(0.55, 1.0, smoothstep(0.05, 0.75, f.b));
	}
	// 灯照多亮：跟车站出模型时烤的是同一条算式，这里房间小，直接算
	float lamp = 0.0, shade_on = 0.0;      // shade_on：点着的灯罩，布的整个透亮，搪瓷的只亮里面
	if (q_pool > 0.0) for (int i = 0; i < lamp_n; i++) {
		vec3 d = lamps[i].xyz - rp0; float r = max(length(d), 0.05), R = lamps[i].w;
		float out_ = dot(d / r, rn);
		shade_on = max(shade_on, (1.0 - smoothstep(0.30, 0.46, r)) * max(smoothstep(-0.1, 0.3, out_), smoothstep(0.30, 0.45, dot(a, W)) * step(metal, 0.5)) * smoothstep(-0.20, -0.14, rp0.y - lamps[i].y));
		float h = clamp((rp0.y - lamps[i].y + 0.5) / 1.6, 0.0, 1.0), k = max(1.0 - r * r / (R * R), 0.0);
		lamp += clamp(dot(d / r, rn) * 0.7 + 0.3, 0.0, 1.0) * k * k / (1.0 + r * r / (R * R * 0.1225)) * (1.0 - 0.72 * h * h * (3.0 - 2.0 * h));
	}
	vec3 r = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, n), 0.0)).xyz;
	if (metal > 0.0) {      // 金属：一条清楚的亮边，不照出真的环境
		float up = r.y * 0.5 + 0.5, s1 = smoothstep(0.55, 0.62, up) * (1.0 - smoothstep(0.80, 0.86, up));
		a = mix(a, a * (0.42 + 0.42 * up) + mix(a, vec3(1.0, 0.89, 0.67), 0.4) * s1 * 0.38, metal);
	}
	// 屋里的暗面：离窗远的地方静一点、偏暖，窗边亮；晚上换成灯的暖色，不跟天色走
	vec3 sh = mix(vec3(0.58, 0.51, 0.50), vec3(0.94, 0.885, 0.82), ao) * (1.0 + 0.07 * rn.y) * gain * up_k;
	sh /= mix(vec3(1.0), max(day_sky, vec3(0.01)) / vec3(0.86, 0.74, 0.58) * mix(1.0, 0.86, day), 1.0 - day);
	sh *= mix(vec3(1.0), mix(vec3(0.66, 0.60, 0.62), vec3(1.14, 1.07, 0.97), smoothstep(0.0, 0.5, lamp)), q_pool * step(1.0, float(lamp_n)));
	sh *= mix(vec3(1.0), vec3(0.42, 0.38, 0.46), (1.0 - pow(foot, 0.7 * q_foot)) * smoothstep(0.6, 0.9, rn.y));
	sh *= mix(vec3(1.0), mix(vec3(0.93, 0.885, 0.85), vec3(1.52, 1.45, 1.34), win), day * q_win);
	vec3 e, al;
	anime_q(a, sh, length(VERTEX), max(rn.y, 0.0), e, al);
	float shine = gloss * smoothstep(0.955, 0.975, dot(normalize((to_room * vec4(r, 0.0)).xyz), normalize(window_pos - rp))) * 0.30 * day;
	e = mix(e, OUTPUT_IS_SRGB ? lin_hex(before_tonemap(vec3(0.93, 0.90, 0.80))) : before_tonemap(vec3(0.93, 0.90, 0.80)), shine);
	vec3 ls = min(a * vec3(1.50, 1.06, 0.66) + vec3(0.10, 0.045, 0.01), vec3(0.93, 0.74, 0.46));
	e = mix(e, OUTPUT_IS_SRGB ? lin_hex(before_tonemap(ls)) : before_tonemap(ls), 0.85 * shade * shade_on * q_glow * (1.0 - 0.5 * day));
	float on = glow_power > 0.0 ? 0.85 * q_glow : 0.0;
	EMISSION = mix(e, OUTPUT_IS_SRGB ? lin_hex(before_tonemap(glow)) : before_tonemap(glow), on);
	ALBEDO = lamp_albedo(a) * (1.0 - on);
	sun_over = over(al, a);
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
void light() {
	DIFFUSE_LIGHT += (LIGHT_IS_DIRECTIONAL ? sun_over : vec3(1.0)) * sun_part(NORMAL, LIGHT, ATTENUATION, LIGHT_COLOR, LIGHT_IS_DIRECTIONAL, thin * 0.6);
}
