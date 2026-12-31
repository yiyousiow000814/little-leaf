shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
#include "res://terrain/petals/dusk.gdshaderinc"
uniform sampler2D leaves : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
 uniform bool wall = false; uniform float span = 2.40;
varying vec3 o;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
     o = VERTEX; }
void fragment(){
	float a = atan(o.x,o.z)/TAU; float h = (o.y-.40)/span;
	if(wall){ a = o.x*.62+.37+o.z*.5; h = (o.y+.46)/.92*.42+.10; }
	float face = wall ? 0. : fract(a*6.)-.5; // the paper is brightest in the middle of each side
	vec3 leaf = texture(leaves,vec2(a,wall?1.-h:1.-h*span/2.40)).rgb;
	float glow = exp(-pow(((wall?(o.y+.46)/.92:h)-.50)/.52,2.))*(1.-.9*face*face);
	vec3 c = mix(vec3(.78,.20,.05),vec3(1.,.56,.20),smoothstep(.25,.7,glow));
	c = mix(c,vec3(1.,.82,.52)*1.04,smoothstep(.62,.98,glow));
	c *= mix(vec3(.50,.085,.03),vec3(1.),leaf);
	float fi = texture(fibre,vec2(a*9.,o.y*1.4)).r; float fj = texture(fibre,vec2(a*70.+o.y*3.,o.y*2.6)).r;
	c *= .80+.22*fi+.20*smoothstep(.35,.75,fj); // long fibres in the hand-made paper
	ALBEDO = mix(vec3(.80,.77,.70)*mix(vec3(.75,.55,.45),vec3(1.),leaf),c*1.08,lit);
}
