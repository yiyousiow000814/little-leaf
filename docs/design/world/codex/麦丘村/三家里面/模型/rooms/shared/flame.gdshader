shader_type spatial;
// 炉子里会动的火：分层的平色，火舌往上窜，顶上会断开。不用贴图，不吃光。
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "color.gdshaderinc"
uniform float exposure = 0.725;
uniform bool aces = true;
uniform float speed = 1.0;
varying float seed;
vec3 before_tonemap(vec3 y) { // 跟 room.gdshader 同一条算式
	if (!aces) return y / exposure;
	y = min(y, vec3(0.93)) * 0.781071;
	y = mat3(vec3(0.643038, 0.059269, 0.005962), vec3(0.311187, 0.931436, 0.063929), vec3(0.045775, 0.009295, 0.930118)) * y;
	vec3 a = 1.0 - 0.983729 * y, b = 0.0245786 - 0.432951 * y, c = -0.000090537 - 0.238081 * y;
	vec3 t = (-b + sqrt(max(b * b - 4.0 * a * c, vec3(0.0)))) / (2.0 * a);
	t = mat3(vec3(1.764741, -0.147028, -0.036337), vec3(-0.675778, 1.160252, -0.162436), vec3(-0.088963, -0.013224, 1.198773)) * t;
	return max(t, vec3(0.0)) / (1.8 * exposure);
}
float h(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 9143.7); }
float ns(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y);
}
void vertex() { seed = COLOR.r * 17.0; }
void fragment() {
	float t = TIME * speed, y = 1.0 - UV.y, x = UV.x * 2.0 - 1.0;
	x += (ns(vec2(x * 1.2 + seed, y * 2.6 - t * 1.9)) - 0.5) * 0.75 * y;
	// 三条火舌，高低一直在换
	float top = 0.0;
	for (int i = 0; i < 3; i++) {
		float c = (float(i) - 1.0) * 0.52, w = 0.50 - 0.06 * abs(float(i) - 1.0);
		float hh = (i == 1 ? 0.92 : 0.62) * (0.72 + 0.40 * ns(vec2(float(i) * 7.0 + seed, t * 1.5)));
		float d = abs(x - c) / w;
		top = max(top, hh * (1.0 - pow(clamp(d, 0.0, 1.0), 1.5)));
	}
	float d = top - y * 1.02;
	// 飞起来的小火苗
	float k = fract(t * 0.55 + seed * 0.37); vec2 s = vec2(x - 0.35 * sin(floor(t * 0.55 + seed * 0.37) * 5.1), (y - 0.55 - k * 0.42) * 1.5);
	float sp = step(length(s), 0.055 * (1.0 - k));
	vec3 c = vec3(0.941, 0.400, 0.173);
	c = mix(c, vec3(1.000, 0.588, 0.227), smoothstep(0.085, 0.10, d));
	c = mix(c, vec3(1.000, 0.788, 0.290), smoothstep(0.24, 0.26, d));
	c = mix(c, vec3(1.000, 0.930, 0.660), smoothstep(0.46, 0.48, d));
	float e = max(smoothstep(0.0, 0.018, d) * step(0.0, y), sp);
	ALPHA = e * 0.97;
	ALBEDO = out_lin(before_tonemap(hex_lin(c)));
}
