shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#define DD_OWN
#include "res://town/station/shaders/light.gdshaderinc"
uniform float wall_on=1.;
// 晚上从店里照出来的光，street.gd 算的俯视小图；世界坐标，xy 起点 zw 大小
uniform sampler2D spill:filter_linear,repeat_disable,hint_default_black;
uniform vec4 spill_area=vec4(0.,0.,1.,1.);
uniform float serving=1.;
varying vec2 spot;
vec3 hs(vec3 a){return vec3(a.x,-a.z,a.y);} // 房子坐标：x 往右，y 往屋里，z 往上
varying vec3 wn;varying vec3 lp;
void vertex(){spot=((MODEL_MATRIX*vec4(VERTEX,1.)).xz-spill_area.xy)/spill_area.zw;lp=hs(VERTEX);wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.3+vn(p*4.3+7.)*.2;}
void fragment(){
 vec2 q=lp.xy;float d=length(lp-hs((inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz));
 float a=fb(q*1.3),b=fb(q*7.),e=.0016;float near=1.-smoothstep(4.,9.,d);
 // 凿过的石面：很浅的坑，只有近看才有
 vec2 p=q*vec2(26.,34.);float g0=fb(p),gx=fb(p+vec2(.35,0.)),gy=fb(p+vec2(0.,.35));
 vec3 n=normalize(normalize(wn)+(mat3(MODEL_MATRIX)*vec3(g0-gx,0.,gy-g0))*.70*near);
 float walk=wall_on*smoothstep(.6,1.6,-q.y)*smoothstep(4.4,3.2,-q.y);        // 常走的一带磨得平一点、亮一点
 n=normalize(mix(n,normalize(wn),walk*.45));
 vec3 c=COLOR.rgb*COLOR.rgb*(1.+(a-.5)*.30+(b-.5)*.24*(1.-.4*walk)+(g0-.5)*.22*near);
 c*=mix(vec3(1.),vec3(1.03,1.0,.96),a);
 float ao=COLOR.a;ao*=mix(1.,mix(.55,1.,smoothstep(-.02,.42,-q.y)),wall_on);
 vec3 dk=mix(vec3(.50,.43,.42),vec3(1.),smoothstep(.1,1.,ao));
 ALBEDO=c*dk*.235;
 float f=pow(1.-clamp(dot(normalize(wn),normalize(CAMERA_POSITION_WORLD-(MODEL_MATRIX*vec4(lp.x,lp.z,-lp.y,1.)).xyz)),0.,1.),4.);
 EMISSION=c*dk*shade_light(n)*mix(.55,1.,ao)*.86+sky_c*day_sky*f*(.05+.09*walk)*ao;
 town_finish(c*dk,ao,ALBEDO,EMISSION);
 DD_FINISH(c*dk,wn,ao,vec3(0.))
 DD_NIGHT(c*dk,wn,ao)
 EMISSION+=c*dk*vec3(1.,.60,.27)*texture(spill,spot).r*evening*serving*(.8+.5*n.y)*.62;
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
}
void light(){float n=clamp(dot(NORMAL,LIGHT),0.,1.);DD_LIGHT(n*ATTENUATION*LIGHT_COLOR/PI)}
