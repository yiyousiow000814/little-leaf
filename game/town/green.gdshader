shader_type spatial;
uniform bool graded=false;
render_mode cull_disabled,diffuse_lambert_wrap;
varying vec3 wp;
#include "res://kit/breeze.gdshaderinc"
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 vec2 sway=breeze_plant(wp,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,1.);
 VERTEX+=breeze_local(.09*sway*smoothstep(.15,.74,COLOR.g),MODEL_MATRIX);
}
void fragment(){
 vec3 c=COLOR.rgb*(.98+.052*sin(wp.x+wp.y*3.+wp.z*.7));
 if(graded)c*=vec3(1.02,1.0,.72);
 ALBEDO=pow(c,vec3(2.13));
 BACKLIGHT=.153*ALBEDO;
 ROUGHNESS=.84;
}
