shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,unshaded,blend_mix,cull_back,depth_draw_never;
#include "res://town/station/shaders/light.gdshaderinc"
#define OL(c) (OUTPUT_IS_SRGB?lin_hex(c):(c))
#include "颜色.gdshaderinc"   // 全游戏共用的换算（PR 740 共用/颜色和光线）

uniform float solid=0.;uniform float belt=-9.;   // 门上的玻璃降到窗台以下的部分不画
      // 远的那种：看不进去，直接画成一块玻璃色
varying vec3 wn;varying vec3 vd;varying vec3 cp;varying flat float inn;varying float hy;uniform mat4 door_inv=mat4(1.);uniform vec3 part_at=vec3(0.);
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*4375.8);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
uniform float drop_y=0.;
void vertex(){hy=VERTEX.y+part_at.y-drop_y;inn=UV.x;wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);cp=VERTEX+part_at;vd=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-CAMERA_POSITION_WORLD;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 if(hy<belt)discard;
 vec3 n=normalize(wn),V=normalize(vd);float c=-dot(n,V);
 // 从车里往外看：几乎透明，只有上沿一点颜色
 vec3 r=reflect(V,n);float el=r.y;float az=atan(r.x,r.z);
 vec3 sky=mix(vec3(.66,.83,.94),vec3(.24,.48,.78),smoothstep(.0,.8,el));
 float cl=smoothstep(.53,.545,vn(vec2(az*3.,el*5.))*.65+vn(vec2(az*8.,el*13.))*.35);sky=mix(sky,vec3(.93,.96,1.),cl*.75);
 float roof=.10+.07*vn(vec2(az*7.,2.));vec3 st=mix(vec3(.27,.27,.32),vec3(.42,.38,.38),vn(vec2(az*14.,el*9.)));vec3 col=mix(st,sky,smoothstep(roof-.01,roof+.01,el));
 float f=pow(1.-clamp(c,0.,1.),3.5);float u=fract((cp.x*.55-cp.z*.75+cp.y*.95)*1.05+.18);float band=smoothstep(.10,.106,u)*(1.-smoothstep(.29,.296,u))+smoothstep(.335,.341,u)*(1.-smoothstep(.37,.376,u));
 ALBEDO=mix(col,vec3(.95,.98,1.),band*.30)*day_sky;ALPHA=clamp(.24+.62*f+band*.10,0.,.92);
 if(inn>.5){ALBEDO=mix(vec3(.80,.90,.93),vec3(1.),band)*day_sky;ALPHA=.035+band*.045+.10*f;}
 if(inn>1.5){ALBEDO=vec3(.62,.86,.80)*day_sky;ALPHA=.85;}
 if(solid>.5){ALBEDO=mix(vec3(.30,.34,.38),col,.45)*day_sky;ALPHA=1.;}
 ALBEDO=OL(ALBEDO);
}
