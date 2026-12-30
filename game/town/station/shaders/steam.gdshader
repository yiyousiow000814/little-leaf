shader_type spatial;
render_mode cull_disabled,unshaded,blend_mix,depth_draw_never;
#include "res://town/station/shaders/light.gdshaderinc"
void vertex(){POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*4375.8);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.28+vn(p*4.3+7.)*.22;}
void fragment(){
 float s=COLOR.a*31.;vec2 p=UV;p.x+=(fb(vec2(s,p.y*2.2))-.5)*.55*p.y;
 float e=1.-abs(p.x-.5)*2./mix(.55,1.,p.y);float d=fb(vec2(p.x*3.2+s,p.y*2.3-s+fb(p*3.+s)*1.3));
 float a=smoothstep(0.,.55,e)*smoothstep(.36,.72,d)*smoothstep(0.,.10,p.y)*pow(1.-p.y,1.1);
 ALBEDO=vec3(1.,.985,.95)*mix(day_sky,vec3(.62,.48,.34),evening*.6);ALPHA=clamp(a*.62,0.,.6);
}
