shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform float night=0.;varying vec3 wn;varying vec3 wp;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){vec3 v=normalize(CAMERA_POSITION_WORLD-wp);vec3 n=normalize(wn);if(dot(n,v)<0.)n=-n;vec3 r=reflect(-v,n);float f=.18+.82*pow(1.-dot(n,v),4.);
 vec3 sky=mix(vec3(.30,.42,.40),mix(vec3(.80,.90,.98),vec3(.36,.62,.90),smoothstep(.05,.7,r.y)),smoothstep(-.06,.06,r.y+(fb(r.xz*5.)-.5)*.06));
 ALBEDO=vec3(0.);EMISSION=mix(vec3(.10,.15,.18),sky,f*.8)+vec3(1.,.70,.38)*night*(.5+.5*smoothstep(68.5,71.,wp.y));}
