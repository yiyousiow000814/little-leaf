shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled,shadows_disabled;
#include "res://look/anime_color.gdshaderinc"
// 草：根部就是脚下草地的颜色，往上亮一点；风吹会动，远了缩掉
uniform float reach=70.;
varying float h;varying vec3 c0;
uniform float street_on=0.;uniform vec3 street_color=vec3(0.);varying float st;          // 晚上路灯照到多少
void vertex(){st=(INSTANCE_CUSTOM.x+max(UV2.y-1.,0.)*8.)*street_on;h=UV.y;c0=COLOR.rgb;vec3 r=MODEL_MATRIX[3].xyz;float k=1.-smoothstep(reach*.55,reach,distance(r,CAMERA_POSITION_WORLD));VERTEX.y*=k;VERTEX.x+=(sin(TIME*1.6+r.x*.35+r.z*.27)+.5*sin(TIME*3.+r.x))*.035*h*h;NORMAL=vec3(0.,1.,0.);}
void fragment(){vec3 a=hex_lin(c0)*mix(.94,1.18,h);vec3 e,al;anime_q(a,shade_sky*vec3(1.1,1.07,1.17)+street_color*st*.95/max(day_sky,vec3(.04)),length(VERTEX),1.,e,al);EMISSION=e;ALBEDO=al;ROUGHNESS=1.;NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,0.);}
