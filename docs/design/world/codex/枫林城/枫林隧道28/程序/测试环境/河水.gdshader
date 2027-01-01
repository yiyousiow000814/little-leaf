shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://共用/anime_color.gdshaderinc"
// 只给测试场景用的河水
varying vec3 w;
float h1(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float ns(vec2 p){vec2 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);return mix(mix(h1(i),h1(i+vec2(1,0)),a.x),mix(h1(i+vec2(0,1)),h1(i+1.),a.x),a.y);}
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){vec2 f=vec2(.35,.94);vec2 q=vec2(dot(w.xz,vec2(f.y,-f.x)),dot(w.xz,f)-TIME*.35);float a=ns(q*vec2(.55,.16)),b=ns(q*vec2(1.7,.42)+3.),c=ns(q*vec2(4.2,.9)+a*2.);
 vec3 v=normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz);float fr=pow(1.-max(v.y,0.),2.2);vec3 deep=hex_lin(vec3(.30,.53,.55)),sky=hex_lin(vec3(.62,.80,.88));vec3 x=mix(deep,sky,clamp(.18+fr*.75+.16*(a-.5)+.10*(b-.5),0.,1.));x*=1.+.05*smoothstep(.55,.62,b)*(1.-fr*.5);x+=vec3(.16)*smoothstep(.80,.86,c*.6+b*.4)*(.4+fr);
 vec3 e,al;anime(x,vec3(.80,.82,.86),e,al);EMISSION=e;ALBEDO=al;ROUGHNESS=1.;}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,0.);}
