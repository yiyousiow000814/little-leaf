shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_back;
#include "res://town/station/shaders/light.gdshaderinc"
#define OL(c) (OUTPUT_IS_SRGB?lin_hex(c):(c))
#include "颜色.gdshaderinc"   // 全游戏共用的换算（PR 740 共用/颜色和光线）

// 一辆车一种材料：COLOR.rgb 颜色，COLOR.a 角落的暗，UV.x 材料(0漆 1塑料 2布皮木 3橡胶 4金属 5灯)，UV.y 哪一组灯
uniform vec4 lamps=vec4(0.);          // 前灯 尾灯 转向灯 车里灯
uniform vec3 mud:source_color=vec3(.64,.59,.51);
uniform float mud_h=.30;uniform float mud_a=.30;
uniform vec3 wheels=vec3(1.12,-1.185,.312);
// 能换颜色的八处，按顺序：车身 车顶 腰线 轮子 座椅布 座椅皮和仪表台 门布和后座 下摆（UV2.x 1…8；0 不跟着变）
uniform vec3 pal[8]:source_color;
uniform vec3 part_at=vec3(0.);         // 这一件的轴心在车里的位置（车头 -Z）
uniform float lift=0.;                // 这条街的调色会把暗的和很艳的颜色压得太深，先垫一点，出来才像设计图
uniform float is_wheel=0.;
// 太阳：场景里太阳的强度现在有两种，新的共用光是 0.15，原来的是 1.85 到 2.85。0 自己认（看太阳多强），1 当新光，2 当原来的光
uniform int sun_kind=0;
const vec3 REF_N=vec3(.15,.149,.067);const vec3 TO_N=vec3(1.2,1.05,.85);const vec3 REF_O=vec3(2.5,1.9,1.6);
varying vec3 alb_n;varying vec3 alb_o;
varying vec3 wn;varying vec3 cp;varying vec3 vd;varying flat vec2 id;varying float gl;varying flat float inside;varying flat float tint;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 sat(vec3 c,float k){float l=dot(c,vec3(.3,.59,.11));return max(vec3(0.),l+(c-l)*k);}
void vertex(){
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);cp=VERTEX+part_at;id=vec2(UV.x,mod(UV.y,10.));inside=step(9.5,UV.y);tint=UV2.x;
 vd=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-CAMERA_POSITION_WORLD;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 vec3 n=normalize(wn);vec3 V=normalize(vd);vec3 a=COLOR.rgb;if(tint>.5)a=(OUTPUT_IS_SRGB?hex_lin(pal[int(tint+.5)-1]):pal[int(tint+.5)-1]);float ao=COLOR.a;int k=int(id.x+.5);
 if(k!=5)a=a*(1.-lift*1.4)+vec3(lift);
 float outside=smoothstep(.30,.55,ao)*(1.-inside);
 // 泥和灰：离地越近越多，轮子后面甩得高，边是一块一块的
 float nn=n3(cp*vec3(9.,10.,7.))*.6+n3(cp*27.)*.4;float x=-cp.z;float top=mud_h+(nn-.5)*.30;
 for(int i=0;i<2;i++){float u=(i==0?wheels.x:wheels.y)-x;top+=.24*exp(-pow((u-.30)/.26,2.))*step(-.1,u);}
 float dm=smoothstep(-.03,.11,top-cp.y)*mud_a*1.15*(1.-smoothstep(.7,.8,n.y))*outside;
 float sp=smoothstep(.70,.74,n3(cp*52.)+clamp(top+.02-cp.y,-.6,0.)*.55);dm=max(dm,sp*.53*mud_a*step(cp.y,top+.36)*outside*(1.-smoothstep(.7,.8,n.y)));
 if(is_wheel>.5){ // 轮胎：一层薄灰，越靠外圈越多，边是化开的，不是一块一块
  float rr=length((cp-part_at).yz);float soft=n3(cp*5.)*.6+n3(cp*13.)*.4;
  dm=k==3?mud_a*3.33*mix(.10,.34,smoothstep(.20,.30,rr))*mix(.65,1.1,smoothstep(.2,.8,soft)):.16*smoothstep(.45,.85,soft)+.10*smoothstep(.16,.21,rr);}
 if(k==5)dm*=.2;
 a=mix(a,(OUTPUT_IS_SRGB?hex_lin(mud):mud)*(.90+.14*smoothstep(.35,.65,nn)),dm);
 float ndv=clamp(-dot(n,V),0.,1.);
 vec3 warmsh=mix(vec3(.66,.655,.755),vec3(.70,.715,.69),inside);   // 暗面：天光本来就偏蓝，这里只偏一点点冷；车里偏暖
 vec3 sh=sat(a,1.04)*warmsh*1.42;vec3 lt=sat(a,1.02);
 if(k==2){sh=sat(a,.90)*vec3(.80,.785,.79)*1.12;lt=sat(a,.94);}
 if(k==3){sh=a*vec3(.85,.85,1.10)+vec3(.012,.012,.02);lt=a*1.25+vec3(.02);}
 float corner=mix(.34,1.,smoothstep(.12,.72,mix(ao,.30+.70*ao,inside)));   // 车里的暗是门关着时算的，开门后不能那么黑
 vec3 cc=mix(vec3(.50,.49,.49),vec3(1.),corner);
 vec3 em=sh*cc*shade_light(n);
 vec3 al=lt*mix(.75,1.,corner);
 if(k==4){vec3 r=reflect(V,n);float z=r.y;vec3 m=mix(vec3(.20,.20,.28),vec3(.50,.48,.52),smoothstep(-.9,-.3,z));m=mix(m,vec3(.95,.93,.90),smoothstep(-.02,.05,z));m=mix(m,vec3(.50,.64,.84),smoothstep(.15,.6,z));em=(a*.40+a*m*.75)*mix(.45,1.,ao)*day_sky;al=a*.35;}
 if(k<=1)em+=smoothstep(.76,.86,1.-ndv)*smoothstep(-.1,.3,n.y)*vec3(.055,.065,.085)*day_sky*(1.-dm)*outside;
 if(k==5){float on=0.;int g=int(id.y+.5);if(g>0)on=lamps[g-1];em=a*mix(.62,1.,step(.5,a.g))*day_sky.r*.80+a*on*1.5+pow(1.-ndv,2.)*a*.25;al=a*.6;}
 // 两种光各算一份受光色，light() 里再挑
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 // 这种画面设置把太阳光加在 sRGB 上，会太亮：先算出想要的亮面，再倒推要加多少
 // （ALBEDO 引擎会自己换成线性，这里在 light() 里用，要先是线性的）
 alb_n=hex_lin(lin_hex(em+al*.54*TO_N)-lin_hex(em))/REF_N;alb_o=hex_lin(lin_hex(em+al*.54*REF_O)-lin_hex(em))/REF_O;
#else
 alb_n=al*.54*TO_N/REF_N;alb_o=al*.54;
#endif
ALBEDO=vec3(1.);
EMISSION=OL(em);
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
 ROUGHNESS=k==0?.3:1.;gl=(1.-dm)*outside;}
void light(){
 float l=dot(NORMAL,LIGHT);float at=ATTENUATION;
 bool nl=LIGHT_IS_DIRECTIONAL&&(sun_kind==1||sun_kind==0&&max(LIGHT_COLOR.r,max(LIGHT_COLOR.g,LIGHT_COLOR.b))<.35*PI);vec3 C=LIGHT_COLOR/PI*(nl?alb_n:alb_o);   // 灯和月光以外的小灯照原来的算
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 // 这种设置的影子边是一格一格的：太阳擦着车身过去的地方，影子慢慢化开，不让格子露出来
 at=mix(1.,at,mix(smoothstep(.38,.56,l),smoothstep(.45,.85,l),inside));
#else
 at=smoothstep(.12,.88,at);
#endif
 float t=smoothstep(.22,.52,l);   // 漆面的明暗过渡放宽：大片平滑的车身（白色最明显）上，窄的分界线会弯弯曲曲像凹坑
 if(ROUGHNESS>.9)t=mix(mix(t,smoothstep(0.,.6,l),.6),smoothstep(-.1,1.,l),inside);   // 车里的布和皮鼓鼓的，用慢慢过渡的明暗，缝线旁边不会断断续续地发白
 DIFFUSE_LIGHT+=t*(.90+.10*smoothstep(.60,.64,l))*at*C;
 if(ROUGHNESS<.9){float h=dot(NORMAL,normalize(LIGHT+VIEW));DIFFUSE_LIGHT+=(smoothstep(.9935,.9950,h)*.55+smoothstep(.974,.977,h)*.16)*t*at*C*gl;}
}
