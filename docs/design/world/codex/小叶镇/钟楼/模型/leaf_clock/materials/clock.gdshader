shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://leaf_clock/materials/day_night.gdshaderinc"
#include "res://leaf_clock/materials/relative.gdshaderinc"
// 钟楼和广场。顶点颜色 RGB = 材质的色号（sRGB），A = 烤好的软影；UV2.x = 晚上灯照到多少；CUSTOM0.xy = 石板大小
uniform int kind=0; // 0 素色 1 灰泥 2 石 3 木 4 漆 5 瓦 6 金属 7 石板地 8 窗玻璃 9 钟面 10 叶 11 小方石
uniform float lit=1.;
uniform float cut=0.;uniform vec4 cut_plane=vec4(1.,0.,0.,0.);
varying vec3 wn;varying vec3 wp;varying vec2 sz;varying vec3 lp;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;lp=VERTEX;wn=mat3(MODEL_MATRIX)*NORMAL;sz=CUSTOM0.xy;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 if(cut>.5&&lp.y>.05&&lp.y<16.48&&dot(lp,cut_plane.xyz)>cut_plane.w)discard;
 vec3 n=normalize(wn),c=COLOR.rgb;float ao=COLOR.a,dist=length(VERTEX),near=1.-smoothstep(10.,38.,dist);vec3 v=normalize(wp-CAMERA_POSITION_WORLD);
 float warm=UV2.x;vec3 glow=vec3(0.);float night=mai_cycle.y,dusk=mai_cycle.z;
 if(kind==1){float a=vn(UV*.55),b=vn(UV*vec2(1.3,3.1)+7.);c*=1.+(a-.5)*.045+(smoothstep(.55,.75,b)-.3)*.022;}
 if(kind==2){float a=vn(UV*2.2),b=vn(UV*vec2(7.,14.)+3.);c*=1.+(a-.5)*.07+(smoothstep(.55,.72,b)-.3)*.05*near;}
 if(kind==3){float a=vn(vec2(UV.x*.9,UV.y*26.)),b=vn(vec2(UV.x*.35,UV.y*7.)+5.);c*=1.+((a-.5)*.16*near+(b-.5)*.14);}
 if(kind==4){float a=vn(vec2(UV.x*.7,UV.y*16.));c*=1.+(a-.5)*.05*near;}
 if(kind==5){float a=vn(UV*5.);c*=1.+(a-.5)*.08;}
 if(kind==6){float a=vn(UV*6.);c*=1.+(a-.5)*.08;float f=pow(1.-abs(dot(n,v)),3.);c=mix(c,min(c*1.5+.08,vec3(1.)),f*.6);vec3 r=reflect(v,n);c*=.86+.30*smoothstep(-.1,.9,r.y);}
 if(kind==7||kind==11){ // 石板：缝按每块自己的大小算，远处淡掉
  float a=vn(UV*1.7),b=vn(UV*vec2(5.,9.)+3.);c*=1.+(a-.5)*.05+(smoothstep(.5,.7,b)-.35)*.035*near;
  if(sz.x>.01){vec2 e=min(UV,sz-UV);vec2 fw=fwidth(UV);float w=kind==7?.0045:.006;vec2 l=1.-smoothstep(vec2(w),vec2(w)+fw*1.3+.003,e);float fade=1.-.80*smoothstep(9.,30.,dist);c=mix(c,c*vec3(.66,.63,.62),max(l.x,l.y)*fade);
   vec2 q=1.-smoothstep(vec2(w),vec2(w+.016),e);c*=1.+.05*max(q.x,q.y)*near*(1.-max(l.x,l.y));}}
 vec3 sun=c*255.*mix(vec3(.80,.76,.74),vec3(1.),smoothstep(.15,.8,ao));
 float foot=smoothstep(.35,.95,ao);
 vec3 sh=mix(vec3(172.,178.,212.),vec3(196.,186.,190.),clamp(.62-n.y*.7,0.,1.)); // 暗面：朝上偏蓝，朝下和竖着的有地面反上来的暖光
 vec3 shade=c*sh*mix(vec3(.70,.67,.70),vec3(1.06),foot);
 vec3 moon=c*vec3(78.,97.,150.)*mix(.6,1.05,foot)+min(c*1.05+.03,vec3(1.))*vec3(255.,194.,88.)*min(warm,1.05)*lit;
 if(kind==5)moon+=c*vec3(34.,36.,44.);
 if(kind==8){ // 窗：白天映天，里面深；晚上亮
  vec2 uv=vec2(UV.x,UV.y);vec3 r=reflect(v,n);float f=.35+.65*pow(1.-abs(dot(n,v)),2.);
  vec3 sky=mix(vec3(.80,.90,.95),vec3(.46,.70,.90),smoothstep(0.,.6,r.y));vec3 room=mix(vec3(.24,.30,.34),vec3(.36,.40,.40),uv.y);
  float cur=smoothstep(.20,.16,min(uv.x,1.-uv.x));cur*=.9+.1*sin(uv.x*120.);room=mix(room,vec3(.80,.77,.68)*(.75+.2*sin(uv.x*95.)),cur*.85);
  float s=uv.x*sz.x*.9+uv.y*sz.y;float band=smoothstep(.25,.30,fract(s*.55))*(1.-smoothstep(.52,.57,fract(s*.55)));
  c=mix(room,sky,f*.55+band*.16);sun=c*255.;shade=c*vec3(220.,225.,240.);
  vec3 in_=mix(vec3(255.,206.,128.),vec3(240.,164.,84.),smoothstep(.0,.9,abs(uv.y-.62)*1.3+abs(uv.x-.5)*.5));in_=mix(in_,vec3(236.,186.,120.)*(.85+.1*sin(uv.x*95.)),cur*.7);moon=mix(c*vec3(70.,90.,140.),in_,lit);}
 if(kind==9){float r=length(lp.xz)*0.;sun=c*253.;shade=c*vec3(214.,216.,232.);moon=mix(c*vec3(80.,100.,150.),c*vec3(255.,226.,164.),lit);}
 vec3 A,B;
 if(kind==8||kind==9){float k=clamp(night+dusk*.55,0.,1.)*lit;mai_pair(mix(sun,moon,k*(1.-night)),mix(shade,moon,k*(1.-night)),moon*1.12,1.,A,B);if(night>.5)A*=.0;}
 else mai_pair(sun,shade+c*vec3(150.,105.,55.)*warm*dusk*lit,moon,1.,A,B);
 ALBEDO=A;EMISSION=B;NORMAL=normalize(mat3(VIEW_MATRIX)*n);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=smoothstep(.02,.16,dot(NORMAL,LIGHT))*ATTENUATION*LIGHT_COLOR/PI;}
