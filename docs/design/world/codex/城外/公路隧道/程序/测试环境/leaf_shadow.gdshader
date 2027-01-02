shader_type spatial;
render_mode cull_disabled, unshaded;
#include "res://look/anime_color.gdshaderinc"
// 只投影子的树冠：照一簇簇叶子的大小镂空。树冠里面叠着好几层，还是实的；只有边上变得碎、柔，像叶子的影子。摇的步子跟 foliage 一样
uniform float tall = 1.;
uniform float holes = .5;          // 镂空多少
varying vec3 w;
void vertex() {
	w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;
	float ph = dot(VERTEX.xz, vec2(.76, .63)), root = dot(MODEL_MATRIX[3].xz, vec2(.045, .031)), hi = clamp(VERTEX.y / 16., 0., 1.) * tall;
	float gust = .55 + .45 * sin(TIME * .38 - root);
	VERTEX.xz += vec2(.85, .53) * hi * hi * .16 * gust * (.5 + sin(TIME * 1.15 - root * 3.));
	VERTEX.y += tall * .035 * gust * sin(TIME * 2.3 + ph * 1.7 + root * 5.) * smoothstep(1.5, 5., VERTEX.y);
}
void fragment() {
	vec2 p = vec2(dot(w, vec3(.81, .2, .55)), dot(w, vec3(-.31, .93, .18)));
	float n = q_n(p / .34) * .55 + q_n(p / .15 + 7.) * .45;
	if (n < mix(0., .9, holes)) discard;
	ALBEDO = vec3(0.);
}
