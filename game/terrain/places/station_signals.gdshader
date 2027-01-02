shader_type spatial;
render_mode specular_schlick_ggx;

void fragment() {
	ALBEDO = COLOR.rgb * (1.0 - .76 * COLOR.a);
	ROUGHNESS = .42;
	EMISSION = COLOR.rgb * (COLOR.a * 1.19);
}
