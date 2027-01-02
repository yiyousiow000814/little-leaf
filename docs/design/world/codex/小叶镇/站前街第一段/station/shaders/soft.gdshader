shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
uniform float through=.35;
varying vec3 wn;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 vec3 n=normalize(wn);float ao=COLOR.a;
 vec3 c=COLOR.rgb*COLOR.rgb*mix(vec3(.62,.80,.98),vec3(1.),smoothstep(.0,.7,ao));   // 里层的叶子偏冷
 ALBEDO=c*.45;EMISSION=c*(shade_light(n)*mix(.30,1.12,ao)+through*.22*ao*vec3(1.,.95,.6)*day_ground);
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);float l=smoothstep(-.1,.5,n)+through*smoothstep(0.,.8,-n);DIFFUSE_LIGHT+=l*ATTENUATION*LIGHT_COLOR/PI;}
