shader_type spatial;
render_mode cull_disabled;
#include "res://town/relative.gdshaderinc"
void vertex(){
	float phase=dot(VERTEX.xz,vec2(.76,.63));
	VERTEX.xz+=vec2(.008,.005)*sin(TIME*1.65+phase)*sin(TIME*.71+VERTEX.y*4.3);
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	ALBEDO=COLOR.rgb*.78;
	ROUGHNESS=.93;
}
