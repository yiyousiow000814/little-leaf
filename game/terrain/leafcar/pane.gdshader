shader_type spatial;
render_mode blend_mix,cull_back,depth_draw_never;
#include "res://town/station/shaders/light.gdshaderinc"
#include "res://terrain/leafcar/shuttle.gdshaderinc"
varying flat float inside;
varying vec3 cp;
uniform vec3 part_at;

uniform bool shuttle=false;
uniform float solid=0.;
void vertex(){
	inside=UV.x;
	cp=VERTEX+part_at;
	VERTEX+=shuttle_slide(UV2);
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
uniform vec2 fade_pair=vec2(1.,0.);
void fragment(){
	if(fade_pair.x<1.){
		float mask=fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));
		if((mask>=fade_pair.x)==(fade_pair.y<.5))discard;
	}

	float edge=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),3.);
	vec3 n=(INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz;
	vec3 r=(INV_VIEW_MATRIX*vec4(reflect(-VIEW,NORMAL),0.)).xyz;
	float sky=smoothstep(-.14,.5,r.y);
	float h=cp.y-.26*cp.x-.24*cp.z;
	float edge_band=.11*smoothstep(1.07,1.45,cp.y);
	float glint=smoothstep(1.17,1.19,h)*(1.-smoothstep(1.31,1.36,h))*.043;
	ALBEDO=mix(vec3(.13,.21,.24),vec3(.32,.44,.51),sky);
	EMISSION=(mix(vec3(.037,.064,.074),vec3(.107,.168,.207),sky)+glint)*day_sky;
	METALLIC=.76;
	ROUGHNESS=.17;
	ALPHA=solid>.5?1.:(inside>.5?.036+.05*edge:.38+.36*edge+glint+edge_band);
	if(shuttle && inside<.5 && solid<.5) {
		// Broad painted sky wash with a single soft diagonal reflection.
		float streak=smoothstep(1.05,1.28,h)*(1.-smoothstep(1.31,1.56,h));
		EMISSION=(mix(vec3(.083,.133,.144),vec3(.22,.365,.412),sky)+.075*streak)*day_sky;
		ALPHA=.30+.22*edge+.055*streak;
	}
}
void light(){}
