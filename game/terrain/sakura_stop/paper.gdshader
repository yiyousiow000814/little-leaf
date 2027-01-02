shader_type spatial;
#include "res://house_11082/materials/颜色.gdshaderinc"
uniform vec3 glow:source_color=vec3(1.0,0.850980392,0.627450980);
uniform float glow_energy=0.;
void fragment(){
 ALBEDO=out_lin(COLOR.rgb);
 ROUGHNESS=.60;
 METALLIC=0.;
 EMISSION=glow*glow_energy;
}
