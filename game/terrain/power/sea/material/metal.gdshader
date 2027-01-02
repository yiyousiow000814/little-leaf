shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform float beacon=0.;
varying float lens;
uniform vec2 head_turn=vec2(1.,0.);
uniform vec3 paint:source_color=vec3(.5);uniform vec3 paint2:source_color=vec3(.5);uniform float kind=0.;uniform float shine=.2;
varying vec3 wn;varying vec3 wp;
void vertex(){
 lens=smoothstep(82.25,82.34,VERTEX.y);
 // Only the nacelle and its weather vane follow the wind. Keep the
 // access ladder, footing, yellow rails and rotor-local vertices fixed.
 // The shaft rim is y=77.58. Its separate yaw bearing starts at 77.51.
 if (VERTEX.y>(kind>1.5 ? 77.9 : 77.5)) {
  mat2 yaw=mat2(vec2(head_turn.x,-head_turn.y),vec2(head_turn.y,head_turn.x));
  VERTEX.xz=yaw*VERTEX.xz;
  NORMAL.xz=yaw*NORMAL.xz;
 }
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 float a=fb(UV*vec2(.9,.5)),b=fb(UV*vec2(5.,2.2)+4.),s=fb(vec2(UV.x*6.,UV.y*.5));
 vec3 n=normalize(NORMAL);n=normalize(n+vec3(fb(UV*3.)-.5,fb(UV*3.+9.)-.5,0.)*.10);vec3 w=(INV_VIEW_MATRIX*vec4(n,0.)).xyz;
 if(kind>1.5){a=.5;b=.5+(b-.5)*.15;s=.45+(s-.5)*.5;}
 vec3 c=mix(paint,paint2,smoothstep(.38,.72,a*.6+s*.4))*(.92+.16*b)*COLOR.rgb;
 if(kind>.5&&kind<1.5)c=mix(c,paint2*1.12,smoothstep(.55,.75,s)*.5);          // 铜绿顺着雨水往下
 ALBEDO=c*.36;vec3 v=normalize(CAMERA_POSITION_WORLD-wp);vec3 r=reflect(-v,w);float f=pow(1.-clamp(dot(w,v),0.,1.),4.);
 vec3 env=mix(vec3(.34,.42,.40),vec3(.72,.84,.98),smoothstep(-.15,.55,r.y));
 EMISSION=c*shade_light(w)*.85+env*(fill/.76)*(shine*.16+f*shine*.7);NORMAL=n;ROUGHNESS=1.;
 EMISSION+=vec3(1.,.026,.005)*(lens*beacon);
}
void light(){float n=dot(NORMAL,LIGHT);DIFFUSE_LIGHT+=smoothstep(-.05,.45,n)*ATTENUATION*LIGHT_COLOR/PI;
 vec3 h=normalize(LIGHT+VIEW);DIFFUSE_LIGHT+=smoothstep(.0,1.,pow(max(dot(NORMAL,h),0.),42.))*shine*1.6*ATTENUATION*LIGHT_COLOR;}
