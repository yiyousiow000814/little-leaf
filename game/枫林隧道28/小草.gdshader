shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 草：根部就是脚下草地的颜色，往上亮一点，所以草和地接得起来；风吹会动
uniform float reach=80.;
varying float h;varying vec3 c0;
void vertex(){h=UV.y;c0=COLOR.rgb;vec3 r=MODEL_MATRIX[3].xyz;float k=1.-smoothstep(reach*.6,reach,distance(r,CAMERA_POSITION_WORLD));VERTEX.y*=k;VERTEX.x+=(sin(TIME*1.6+r.x*.35+r.z*.27)+.5*sin(TIME*3.+r.x))*.035*h*h;NORMAL=vec3(0.,1.,0.);}
void fragment(){vec3 a=hex_lin(c0)*mix(.90,1.22,h);vec3 e,al;anime(a,shade_sky*1.06,e,al);EMISSION=e;ALBEDO=al;ROUGHNESS=1.;NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,0.);}
