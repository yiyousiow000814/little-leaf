shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/palette.gdshaderinc"
// 叶子和花：跟着风轻轻动，两层影子
void vertex() {
	float ph = dot(VERTEX.xz, vec2(.76, .63));
	VERTEX.xz += vec2(.008, .005) * sin(TIME * 1.65 + ph) * sin(TIME * .71 + VERTEX.y * 4.3);
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	ALBEDO = out_lin(COLOR.rgb);
	ROUGHNESS = 1.;
}
void light() {
	DIFFUSE_LIGHT += two_tone(NORMAL, LIGHT) * ATTENUATION * LIGHT_COLOR / PI;
}
