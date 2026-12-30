shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec3 tint : source_color;
uniform float evening;
uniform float strength;
uniform bool paper;
uniform float columns;
#include "res://town/relative.gdshaderinc"
void vertex() {
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	vec2 panel=UV*vec2(columns,5.);
	float height=1.-UV.y;
	float pool=.70+.16*cos(panel.x*1.26);
	vec3 lit=tint*strength*mix(.46,1.,height)*pool;
	if(paper) {
		vec2 seam=abs(fract(panel)-.5);
		vec2 blur=clamp(fwidth(panel)*.56,vec2(.004),vec2(.11));
		vec2 frame=smoothstep(vec2(.46)-blur,vec2(.46)+blur,seam);
		lit*=mix(1.,.19,max(frame.x,frame.y));
	}
	ALBEDO=lit;
	ALPHA=evening*(paper?.87:.28+.30*height);
}
