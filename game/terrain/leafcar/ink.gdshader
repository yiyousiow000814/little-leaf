shader_type spatial;
render_mode unshaded,cull_front,ambient_light_disabled;
#include "res://town/relative.gdshaderinc"
uniform float w=.00062;varying vec3 c;
void vertex(){vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;float ds=distance(p,CAMERA_POSITION_WORLD);c=COLOR.rgb;VERTEX+=NORMAL*clamp(w*ds,.0005,.012);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
uniform vec2 fade_pair=vec2(1.,0.);
void fragment(){
	if(fade_pair.x<1.){
		float mask=fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));
		if((mask>=fade_pair.x)==(fade_pair.y<.5))discard;
	}
ALBEDO=c*vec3(.26,.19,.30)+vec3(.010,.007,.016);}
