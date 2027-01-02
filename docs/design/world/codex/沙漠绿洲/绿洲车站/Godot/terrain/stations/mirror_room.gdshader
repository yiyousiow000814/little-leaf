shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;
#include "res://town/relative.gdshaderinc"
// 洗手间的镜子：先在屋里朝六面各拍一张（白天、晚上各一排），再照眼睛的方向算出镜子里该看到哪一点。不用每帧再画一遍屋子
uniform sampler2D day : source_color, filter_linear;
uniform sampler2D night : source_color, filter_linear;
uniform float daylight = 1.;
uniform vec3 lo[2];
uniform vec3 hi[2];
uniform vec3 eye[2];
uniform float split = 0.;          // 本地 z 大过它是第二间
varying vec3 p;
varying vec3 n;
varying vec3 cam;
void vertex() {
	p = VERTEX;
	n = NORMAL;
	cam = (inverse(MODEL_MATRIX) * vec4(INV_VIEW_MATRIX[3].xyz, 1.)).xyz;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	int r = p.z > split ? 1 : 0;
	vec3 v = normalize(p - cam);
	vec3 q = reflect(v, normalize(n));
	vec3 t = (mix(lo[r], hi[r], step(0., q)) - p) / (q + vec3(1e-5) * sign(q + 1e-7));
	vec3 d = p + q * max(min(t.x, min(t.y, t.z)), 0.) - eye[r];
	vec3 a = abs(d);
	float f;
	vec2 w;
	if (a.x >= a.y && a.x >= a.z) { f = d.x > 0. ? 0. : 1.; w = vec2(d.z * sign(d.x), d.y) / a.x; }
	else if (a.y >= a.z) { f = d.y > 0. ? 2. : 3.; w = vec2(d.x * sign(d.y), d.z) / a.y; w.x = -w.x; }
	else { f = d.z > 0. ? 4. : 5.; w = vec2(-d.x * sign(d.z), d.y) / a.z; }
	vec2 uv = vec2((f + clamp(.5 + .5 * w.x, .003, .997)) / 6., (float(r) + clamp(.5 - .5 * w.y, .003, .997)) / 2.);
	vec3 c = mix(texture(night, uv).rgb, texture(day, uv).rgb, daylight);
	c = c * vec3(.93, .965, .975) + vec3(.010, .014, .016);
	float k = p.y * .55 + p.z + p.x;          // 两道很淡的斜反光
	float s = smoothstep(.045, .0, abs(fract(k * 1.1) - .30)) * .05 + smoothstep(.016, .0, abs(fract(k * 1.1) - .40)) * .05;
	ALBEDO = c + (1. - c) * s * mix(.35, 1., daylight);
}
