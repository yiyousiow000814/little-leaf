shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, cull_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
varying vec3 world_n;
void vertex() {
	world_n=MODEL_NORMAL_MATRIX*NORMAL;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	ALBEDO=COLOR.rgb*.67;
	EMISSION=COLOR.rgb*shade_light(normalize(world_n))*.72;
	ROUGHNESS=.95;
}
