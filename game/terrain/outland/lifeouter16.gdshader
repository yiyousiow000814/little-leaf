shader_type spatial;
render_mode cull_disabled,depth_draw_never;
uniform bool blue;
varying vec3 p;
varying float up;
#include "res://town/relative.gdshaderinc"
void vertex() {
	p=VERTEX;
	up=NORMAL.y;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	// The mat is part of the desk mesh. Keep its footprint, edges, seat and legs intact.
	vec2 uv=p.xz;
	vec2 widths=fwidth(uv);
	if(abs(p.y-.043)>.002 || up<.8) discard;
	float edge=max(abs(p.x),abs(p.z));
	float fade=1.-smoothstep(.002,.008,max(widths.x,widths.y));
	float yarn=sin(uv.x*1122.)*.08+sin(uv.y*745.)*.06;
	vec3 fiber=blue?vec3(.044,.132,.129):vec3(.254,.078,.045);
	vec3 trim=vec3(.56,.32,.122);
	float chevron=abs(mod(floor(abs(uv.x)*28.)+floor(uv.y*28.),6.)-3.);
	vec3 dyed=mix(fiber,trim,.045+.066*chevron);
	if(edge>.65 && edge<.78) dyed=mix(fiber,trim,chevron<1.? .74:.20);
	if(edge>.78) dyed=(edge>.795 && edge<.811)?trim:fiber;
	ALBEDO=dyed*(.98+fade*yarn);
	ALPHA=.79;
	ROUGHNESS=.84;
}
