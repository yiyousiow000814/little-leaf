shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://look/anime_color.gdshaderinc"
// 藤叶：风吹轻轻动
uniform float street_on=0.;uniform vec3 street_color=vec3(0.);varying float st;          // 晚上路灯照到多少
void vertex(){st=(INSTANCE_CUSTOM.x+max(UV2.y-1.,0.)*8.)*street_on;vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;VERTEX.xz+=vec2(sin(TIME*1.5+w.x*2.+w.y),cos(TIME*1.2+w.z*2.))*.012;}
void fragment(){vec3 a=hex_lin(COLOR.rgb);vec3 n=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);a=mix(vec3(dot(a,vec3(.3,.6,.1))),a,q_sat)*mix(vec3(.78,.88,.92),vec3(1.2,1.14,.97),smoothstep(-.6,.9,n.y));vec3 e,al;anime_q(a,mix(shade_low,shade_sky,.6)*(1.02+.2*n.y)+street_color*st*(.55+.45*max(n.y,0.))/max(day_sky,vec3(.04)),length(VERTEX),max(n.y,0.),e,al);EMISSION=e;ALBEDO=al;ROUGHNESS=1.;}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,1.);}
