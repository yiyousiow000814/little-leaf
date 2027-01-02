shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
#include "res://kit/breeze.gdshaderinc"
// Sprays of leaves on hedges and climbers. COLOR.r tone, g warmth, a shade; UV2.x is how far a corner stands off its twig.
uniform sampler2D tex:filter_linear_mipmap_anisotropic;
varying vec3 wn;
void vertex(){
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 vec2 wind=breeze_plant((MODEL_MATRIX*vec4(VERTEX,1.)).xyz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
 VERTEX+=breeze_local(wind*.07*UV2.x,MODEL_MATRIX);
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 vec4 t=texture(tex,UV);if(t.a<.5)discard;
 float ao=COLOR.a;vec3 n=normalize(wn);
 float k=clamp(COLOR.r*.42+ao*.34+(t.g-.5)*.40+n.y*.08,0.,1.);
 vec3 c=mix(mix(vec3(.034,.088,.055),vec3(.115,.230,.075),smoothstep(0.,.42,k)),mix(vec3(.115,.230,.075),vec3(.34,.46,.16),smoothstep(.42,1.,k)),step(.42,k));
 c=mix(c,c*vec3(1.22,1.02,.80),COLOR.g);c=mix(c,vec3(.13,.085,.06),step(.75,t.b));c*=.66+.64*t.r;
 ALBEDO=c*.62;EMISSION=c*(shade_light(n)*mix(.40,1.12,ao)+vec3(.09,.12,.03)*day_ground*ao);
 town_finish(c,ao,ALBEDO,EMISSION);
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
}
void light(){
 float n=dot(NORMAL,LIGHT),l=.55*smoothstep(-.3,.2,n)+.45*smoothstep(.2,.8,n);
 float back=pow(max(0.,-dot(VIEW,LIGHT)),2.)*.6+.16*smoothstep(0.,.7,-n);
 DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?1.:.30)*(l+back*vec3(1.3,1.15,.45))*mix(.10,1.,ATTENUATION)*LIGHT_COLOR/PI;
}
