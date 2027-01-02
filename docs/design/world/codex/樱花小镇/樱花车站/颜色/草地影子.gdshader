shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://house_11082/materials/颜色.gdshaderinc"
uniform vec3 v;uniform int fix=0;uniform vec3 shade=vec3(.5,.52,.8);
void fragment(){
 if(fix==0){EMISSION=v*.38;ALBEDO=v*.62;}
 else{EMISSION=lin_hex(hex_lin(v)*shade);ALBEDO=max(v-EMISSION,vec3(0.));}
}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*min(1.,dot(LIGHT_COLOR,vec3(.42)));}
