shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled,depth_prepass_alpha;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform float t=0.;varying vec3 wn;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 // COLOR.r 往下掉得多快  g 离两边多远  b 水量
 vec2 u=UV;float sway=(fb(vec2(u.x*.6,u.y*.35))-.5)*.9;
 float l1=fb(vec2((u.x+sway*.25)*5.2,u.y*.55-t*1.9)),l2=fb(vec2((u.x+sway*.12)*13.,u.y*1.1-t*2.6)),l3=vn(vec2(u.x*31.,u.y*1.8-t*3.));
 float strand=l1*.5+l2*.34+l3*.16;float drop=COLOR.r;
 float white=smoothstep(.62-.34*drop-.12*COLOR.b,.80-.30*drop,strand+.10*drop);
 // 每一级落点有一团白沫
 float froth=smoothstep(.42,.72,fb(u*vec2(3.4,2.6)+vec2(0.,-t))+.18*drop);
 white=max(white,froth*.55*smoothstep(.0,.5,COLOR.g));
 float up=smoothstep(3.2,.0,u.y);white*=1.-.80*up;
 vec3 deep=mix(vec3(.20,.56,.60),vec3(.42,.76,.74),l1);vec3 c=mix(deep,vec3(.93,.985,1.),white);
 c=mix(pow(c,vec3(1.6)),c,white*.9);float a=mix(.62,.97,white)*smoothstep(.0,.35,COLOR.g+ (l2-.5)*.5);a=mix(a,min(a,.55+.5*white),1.-COLOR.b);
 vec3 n=normalize(wn);ALBEDO=c*.30;EMISSION=c*(fill/.76)*mix(vec3(.66,.72,.80),vec3(.80,.84,.90),white)*.70;ALPHA=clamp(a,0.,1.);NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
void light(){DIFFUSE_LIGHT+=(.45+.55*max(dot(NORMAL,LIGHT),0.))*ATTENUATION*LIGHT_COLOR/PI;}
