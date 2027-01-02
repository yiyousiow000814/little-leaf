shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;
#include "res://town/relative.gdshaderinc"
// 电梯里的镜子：照到的画面左右反过来，蒙一点点冷色，再加几道斜的反光，一看就是镜子不是玻璃
uniform sampler2D view : source_color, filter_linear;
uniform sampler2D still : source_color, filter_linear;
uniform float live = 0.;
uniform vec2 size = vec2(1.19, .94);
void vertex() {
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec2 q = vec2(1. - UV.x, UV.y);
	vec3 c = mix(texture(still, q).rgb, texture(view, q).rgb, live);
	c = mix(c * vec3(.91, .95, .97), vec3(.90, .96, 1.), .045);
	float k = UV.x + UV.y * .55 * size.y / size.x;
	vec3 e = vec3(.045, .016, .03);
	vec3 s = sqrt(clamp(1. - abs(vec3(k) - vec3(.20, .285, .93)) / e, 0., 1.));
	c += (1. - c) * dot(s, vec3(.17, .12, .10));
	ALBEDO = c;
}
