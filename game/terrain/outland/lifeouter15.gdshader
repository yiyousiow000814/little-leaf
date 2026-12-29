shader_type spatial;
render_mode cull_disabled,depth_draw_never;
uniform int kind;
varying vec3 p;
varying float top;
#include "res://town/relative.gdshaderinc"
void vertex(){
	p=VERTEX;
	top=NORMAL.y;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

float stain(vec2 q,vec2 c,vec2 size) {
	return 1.-smoothstep(.79,1.12,length((q-c)/size));
}
void fragment(){
	if(kind==1) {
		// Preserved centre between the two rubbed seats. Local longitudinal
		// grain and a softer asymmetric edge follow the bench, even if moved.
		if(top<.97 || abs(p.y-.445)>.002 || abs(p.z)<.475) discard;
		float grain=sin(500.*p.z+1.6*sin(8.*p.x))+sin(34.*p.x+142.*p.z)*.48;
		float d=length(vec2((abs(p.x)-.531)*3.76,(abs(p.z)-.587)*6.4));
		float rubbed=1.-smoothstep(.24,1.1,d+grain*.075);
		ALBEDO=vec3(.73,.44,.199)*(.94+.086*grain);
		ALPHA=rubbed*.44;
		ROUGHNESS=.26;
	} else {
		vec2 q=UV;
		float drag=.4*sin(78.*q.y+5.*UV2.y)+.5*sin(51.*q.x-19.*q.y);
		q.x+=.019*drag;
		float sole=max(stain(q,vec2(.06,-.47),vec2(.393,.29)),stain(q,vec2(.31,-.075),vec2(.175,.489)));
		sole=max(sole,stain(q,vec2(.01,.24),vec2(.598,.277)));
		for(int i=0;i<5;i++){
			float t=float(i);
			sole=max(sole,stain(q,vec2(-.414+.241*t,.707-.024*t-.006*t*t),vec2(.159-.017*t,.105-.011*t)));
		}
		ALPHA=sole*(.53-.26*UV2.x)*(.87+.19*drag);
		ALBEDO=vec3(.165,.065,.036);
		ROUGHNESS=.83;
	}
}
