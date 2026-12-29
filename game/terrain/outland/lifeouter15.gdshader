shader_type spatial;
render_mode cull_disabled,depth_draw_never;
varying vec3 p;
varying float top;
#include "res://town/relative.gdshaderinc"
void vertex(){
	p=VERTEX;
	top=NORMAL.y;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

void fragment(){
	// Preserved centre between the two rubbed seats. Local longitudinal
	// grain and a softer asymmetric edge follow the bench, even if moved.
	if(top<.97 || abs(p.y-.445)>.002 || abs(p.z)<.475) discard;
	float grain=sin(500.*p.z+1.6*sin(8.*p.x))+sin(34.*p.x+142.*p.z)*.48;
	float d=length(vec2((abs(p.x)-.531)*3.76,(abs(p.z)-.587)*6.4));
	float rubbed=1.-smoothstep(.24,1.1,d+grain*.075);
	ALBEDO=vec3(.73,.44,.199)*(.94+.086*grain);
	ALPHA=rubbed*.44;
	ROUGHNESS=.26;
}
