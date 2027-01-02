shader_type spatial;
#include "res://terrain/petals/dusk.gdshaderinc"
// The lamp itself. By day a piece of milk glass that takes the sun, by night it shines (2 Jan 2027).
render_mode cull_disabled, specular_disabled;
uniform vec3 hue : source_color = vec3(1.);
uniform float power = 1.6; 
uniform float melt = 0.; uniform vec3 heart = vec3(1.62,1.24,.74); uniform vec3 edge = vec3(1.22,.76,.32); // melt 1: cream heart and honey rim at night instead of one flat bright tone (2 Jan 2027, afternoon)
uniform vec3 glass : source_color = vec3(.949,.902,.808); // #F2E6CE
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
	float f = 1.-clamp(abs(dot(normalize(NORMAL),VIEW)),0.,1.);
	ALBEDO = mix(glass,vec3(.80,.90,.98),pow(f,2.2)*.5)*(1.-lit); EMISSION = mix(hue*power,mix(heart,edge,smoothstep(.30,1.,f)),melt)*lit+(1.-lit)*vec3(.14,.11,.07); ROUGHNESS = .6;
}
void light(){ float k = dot(NORMAL,LIGHT); DIFFUSE_LIGHT += LIGHT_COLOR/PI*ATTENUATION*(.92*smoothstep(-.12,.42,k)+.3*smoothstep(.0,.7,-k)); }
