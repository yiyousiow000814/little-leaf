shader_type spatial;
render_mode cull_disabled, unshaded;
// 只投影子的栏杆：影子里留一部分小孔，引擎的软影把它抹匀，就成了淡影。q_rail 越大越深
uniform float q_rail = .5;
varying vec3 w;
void vertex() {w = (MODEL_MATRIX * vec4(VERTEX, 1.)).xyz;}
void fragment() {
	vec3 c = floor(w * 170.);
	if (fract(sin(dot(c, vec3(12.99, 78.23, 37.72))) * 43758.5) > q_rail) discard;
	ALBEDO = vec3(0.);
}
