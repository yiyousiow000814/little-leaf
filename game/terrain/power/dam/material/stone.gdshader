shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform sampler2D col:source_color,filter_linear_mipmap_anisotropic;
uniform sampler2D nor:filter_linear_mipmap_anisotropic;
uniform float size=6.;uniform float bump=1.;uniform vec3 tint=vec3(1.);
varying vec3 wn;varying vec3 wp;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 vec3 dp1=dFdx(VERTEX),dp2=dFdy(VERTEX);vec2 d1=dFdx(UV),d2=dFdy(UV);vec3 N=normalize((VIEW_MATRIX*vec4(normalize(wn),0.)).xyz);
 if(dot(N,VIEW)<0.) N=-N;
 vec3 a1=cross(dp2,N),a2=cross(N,dp1);vec3 T=a1*d1.x+a2*d2.x,B=a1*d1.y+a2*d2.y;float iv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-20));
 vec2 u=vec2(UV.x,-UV.y)/size;vec3 q=texture(nor,u).xyz*2.-1.;vec3 n=normalize(T*iv*q.x*bump+B*iv*q.y*bump+N*q.z);vec3 w=(INV_VIEW_MATRIX*vec4(n,0.)).xyz;
 vec3 c=texture(col,u).rgb*COLOR.rgb*tint;
 // 大面上慢慢变的颜色：雨水走过的地方深一点，朝上的边浅一点
 float big=fb(wp.xz*.13+wp.y*.09);float run=fb(vec2(UV.x*1.7,wp.y*.12));
 c*=.93+.16*big;c*=mix(vec3(1.),vec3(.86,.87,.87),smoothstep(.52,.80,run)*(1.-abs(wn.y))*.7);
 float wet=COLOR.a*smoothstep(.15,.6,COLOR.a*.75+big*.45);
 c=mix(c,c*vec3(.56,.63,.60),wet);c=mix(c,vec3(.33,.40,.24)*(.7+.6*run),wet*smoothstep(.50,.72,fb(UV*2.3))*.55*(1.-smoothstep(.8,1.,COLOR.a)*.6));
 ALBEDO=c*.31;float f=pow(1.-clamp(dot(n,VIEW),0.,1.),4.);
 EMISSION=c*shade_light(w)*.68+sky_c*f*(.05+.16*wet)*(fill/.76);NORMAL=n;ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);DIFFUSE_LIGHT+=smoothstep(-.05,.45,n)*ATTENUATION*LIGHT_COLOR/PI;}
