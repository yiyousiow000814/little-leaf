shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 藤叶：风吹轻轻动
void vertex(){vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;VERTEX.xz+=vec2(sin(TIME*1.5+w.x*2.+w.y),cos(TIME*1.2+w.z*2.))*.012;}
void fragment(){vec3 a=hex_lin(COLOR.rgb);vec3 n=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);vec3 e,al;anime(a,mix(shade_low,shade_sky,.6)*(1.02+.2*n.y),e,al);EMISSION=e;ALBEDO=al;ROUGHNESS=1.;}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,1.);}
