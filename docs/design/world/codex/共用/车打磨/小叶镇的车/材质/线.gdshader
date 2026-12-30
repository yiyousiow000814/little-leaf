shader_type spatial;
render_mode unshaded,cull_front,ambient_light_disabled;
#include "res://town/relative.gdshaderinc"
uniform float w=.00062;varying vec3 c;
void vertex(){vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;float ds=distance(p,CAMERA_POSITION_WORLD);c=COLOR.rgb;VERTEX+=NORMAL*clamp(w*ds,.0005,.012);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){ALBEDO=c*vec3(.26,.19,.30)+vec3(.010,.007,.016);}
