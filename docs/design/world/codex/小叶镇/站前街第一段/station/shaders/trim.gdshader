shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
// 全街共用：颜色在顶点上，木纹和石面来自两张小贴图。UV 单位是米，x 顺着木料
uniform sampler2D wood:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 lp;
void vertex(){lp=VERTEX;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 float kd=UV2.x,cr=UV2.y,ao=COLOR.a;float w=smoothstep(.45,.55,kd),s=smoothstep(.05,.15,kd)*(1.-w);
 vec4 a=texture(wood,UV*vec2(.5,2.)),b=texture(rock,UV*.9);
 vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);vec2 ux=dFdx(UV),uy=dFdy(UV);vec3 T=dx*uy.y-dy*ux.y,Bi=-dx*uy.x+dy*ux.x;float dt=ux.x*uy.y-ux.y*uy.x;float q=dt<0.?-1.:1.;
 T=normalize(T*q+1e-9);Bi=normalize(Bi*q+1e-9);
 vec2 nn=(a.rg-.5)*.55*w*min(kd,1.)+(b.rg-.5)*2.*s*mix(.24,.09,step(.35,kd));
 vec3 N0=normalize(NORMAL);vec3 n=normalize(N0+T*nn.x+Bi*nn.y);
 // 倒边的地方法线转得快：磨亮一点
 float cv=length(fwidth(N0))/max(1e-5,length(fwidth(VERTEX)));float edge=smoothstep(18.,70.,cv)*(1.-smoothstep(5.,11.,length(VERTEX)))*smoothstep(.45,.85,cr);
 float lum=1.+(a.b-.5)*.36*w*min(kd,1.1)+(b.b-.5)*.24*s*(1.-.5*step(.35,kd))+edge*.26;
 vec3 c=COLOR.rgb*COLOR.rgb*lum*mix(vec3(.46,.35,.31),vec3(1.),smoothstep(.05,.85,cr));
 vec3 wn=(INV_VIEW_MATRIX*vec4(n,0.)).xyz;
 ALBEDO=c*.36;float f=pow(1.-clamp(dot(n,VIEW),0.,1.),4.);
 EMISSION=c*shade_light(wn)*mix(.46,1.,ao)+sky_c*f*.05*ao;
 NORMAL=n;ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);float l=smoothstep(-.05,.45,n);DIFFUSE_LIGHT+=l*ATTENUATION*LIGHT_COLOR/PI;}
