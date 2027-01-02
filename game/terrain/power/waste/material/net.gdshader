shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
varying vec3 wn;varying vec3 wp;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 vec2 k=abs(fract(UV*vec2(3.3,3.3))-.5);if(fwidth(UV.x)<.10){if(max(k.x,k.y)<.44)discard;}else if(fract(sin(dot(floor(FRAGCOORD.xy),vec2(12.99,78.2)))*43758.5)>.22)discard;
 vec3 w=normalize(wn);vec2 p=wp.xz+wp.y*vec2(.6,.35);float r=COLOR.a;float px=length(fwidth(wp));
 float a=fb(p*.22),b=fb(p*1.3+5.),d=fb(p*5.),e=fb(p*19.);float fa=1.-smoothstep(.02,.12,px);
 float bump=(d-.5)*.9+(e-.5)*.7*fa;w=normalize(w+vec3(dFdx(bump)*0.,0.,0.)+vec3(d-.5,0.,fb(p*5.+31.)-.5)*(.35+.9*r)+vec3(e-.5,0.,fb(p*19.+17.)-.5)*(.3+.7*r)*fa);
 vec3 c=COLOR.rgb*(.72+.30*a+.30*b)*(1.+(d-.5)*(.25+.5*r)+(e-.5)*(.25+.5*r)*fa);
 c=mix(c,c*vec3(1.22,1.14,.98),smoothstep(.62,.74,e)*fa*.6);        // 小石子、碎屑
 ALBEDO=c*.31;EMISSION=c*shade_light(w)*.70;NORMAL=normalize((VIEW_MATRIX*vec4(w,0.)).xyz);ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);DIFFUSE_LIGHT+=smoothstep(-.05,.45,n)*ATTENUATION*LIGHT_COLOR/PI;}
