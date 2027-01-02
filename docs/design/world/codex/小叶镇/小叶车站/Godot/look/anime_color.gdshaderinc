// 让游戏里的颜色等于设计图：先定好屏幕上要什么颜色，再把 765 的曝光和 ACES 调色倒着算回去。
// Forward+ 和 Compatibility 都适用。Compatibility 的画面缓冲里放的是 sRGB，灯光也直接加在 sRGB 上，所以要分开算。
uniform float exposure=.725;      // 跟 env.tonemap_exposure 一样
uniform bool aces=true;           // env.tonemap_mode 是不是 ACES
uniform vec3 day_sky=vec3(1.);    // 这个时刻的天光是中午的几倍
uniform vec3 lit_k=vec3(1.06,1.025,.97);   // 晒到太阳：材质颜色乘这个
uniform vec3 shade_sky=vec3(.45,.42,.56);  // 暗面朝上、靠屋檐：天光，偏紫
uniform vec3 shade_low=vec3(.55,.475,.46);  // 暗面靠地：地面反上来的暖光
#include "res://look/颜色.gdshaderinc" // 跟 PR 740 共用/颜色和光线 里的是同一份；游戏里放好以后改成那个路径
uniform float q_air=0.; // 空气有多透：只抬亮暗的地方
uniform float q_gold=0.; // 影子边上的金色
uniform float q_side=0.;uniform vec3 shade_side=vec3(.74,.68,.62); // 暗面里竖着的面（墙、柱、栏杆）：四周反上来的光，比地面的影子亮、暖
uniform vec2 q_edge=vec2(.38,.62); // 影子边：原来收得很硬，引擎的软影看不出来
uniform vec3 sun_k=vec3(1.); // 太阳：中午 1,1,1；黄昏偏橙；夜里 0
vec3 before_tonemap(vec3 y){ // y：想在屏幕上看到的颜色（线性）
	if(!aces)return y/exposure;
	y=min(y,vec3(.93))*0.781071;
	y=mat3(vec3(0.643038,0.059269,0.005962),vec3(0.311187,0.931436,0.063929),vec3(0.045775,0.009295,0.930118))*y;
	vec3 a=1.-.983729*y,b=.0245786-.432951*y,c=-.000090537-.238081*y;
	vec3 t=(-b+sqrt(max(b*b-4.*a*c,vec3(0.))))/(2.*a);
	t=mat3(vec3(1.764741,-0.147028,-0.036337),vec3(-0.675778,1.160252,-0.162436),vec3(-0.088963,-0.013224,1.198773))*t;
	return max(t,vec3(0.))/(1.8*exposure);
}
// 一定要开着 env.adjustment_enabled（765 现在是开的）。关着的话，Compatibility 改成先调色再加太阳，这里的算法就不对，
// 晒到太阳的地方会偏深偏红；单独的测试场景也要开，不要为了没开的场景改这里。
// a 是材质颜色（线性）。emission：暗面。albedo：晒到太阳多出来的那一份，只给太阳和月亮用
void anime(vec3 a,vec3 shade,out vec3 emission,out vec3 albedo){
	// Forward+ 开 MSAA 时，细三角形边上的顶点颜色会算出负数，pow 以后变成白点，先限住
	a=clamp(a,vec3(0.),vec3(1.5));
	vec3 d=pow(a,vec3(1.15))*shade*day_sky;
	vec3 s=before_tonemap(d),l=before_tonemap(max(a*lit_k*sun_k,d));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);l=lin_hex(l);
#endif
	albedo=max(l-s,vec3(0.));emission=s;
}
// 别的灯（路灯、窗里漏出来的灯）要照在材质自己的颜色上，夜里才照得亮。fragment() 里这样写两行：
//   ALBEDO=lamp_albedo(a);sun_over=over(al,a);
// light() 里太阳那一支乘回 sun_over：DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(...);
varying vec3 sun_over;
vec3 lamp_albedo(vec3 a){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	return lin_hex(max(a,vec3(.002)));
#else
	return max(a,vec3(.002));
#endif
}
vec3 over(vec3 al,vec3 a){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	return hex_lin(al)/max(a,vec3(.002));
#else
	return al/max(a,vec3(.002));
#endif
}
// 不看太阳灯的强度，只看有没有照到，所以换灯光设置颜色也不变。别的灯照常加。
vec3 sun_part(vec3 n,vec3 l,float att,vec3 c,bool is_sun,float back){
	float d=dot(n,l);d=mix(d,abs(d)*.5+d*.5+.06,back);
	float t=smoothstep(.03,.14,d)*(.94+.06*smoothstep(.35,.65,d));
	float k=smoothstep(q_edge.x,q_edge.y,att);
	return is_sun?t*k*mix(mix(vec3(1.),vec3(1.22,1.,.66),q_gold),vec3(1.),smoothstep(.45,1.,k)):t*att*c/PI; // 影子边上透一点金
}

// ---- 画面安静 ----（2027-01-01 试验，先不放进共用文件）
uniform float q_cloud=0.;     // 大块云影、树影：盖住地面和墙的晒面，0 没有，1 完全遮住
uniform float q_cov=.50;uniform vec2 q_off=vec2(0.);
uniform float q_haze=0.;      // 远处的淡雾最多盖多少
uniform vec2 q_hz=vec2(18.,110.); // 雾从几米开始、多少米到六成
uniform vec3 q_hazec=vec3(.560,.690,.760); // 雾的颜色（线性），偏蓝
uniform float q_sun=1.;       // 晒到太阳的面多亮
uniform float q_up=1.;        // 只管朝上的面（地面）：晒到太阳多亮
uniform float q_detail=1.;    // 手刷深浅、木纹多重
uniform float q_fade=0.;      // 木纹和手刷深浅到 30 米外淡掉多少
uniform float q_leaf=1.;      // 树叶明暗差多大
uniform float q_sat=1.;       // 树叶多鲜艳
uniform float q_pool=0.;      // 屋里灯下和角落的明暗差
uniform float q_foot=1.;      // 家具脚下的影子多重
uniform float q_line=1.;      // 细线一个旋钮：石缝、栏杆影子、木纹一起轻重。.5 浅，1 中，1.5 深
uniform float q_joint=0.;     // 缝比石头深多少（q_line=1 时）
uniform vec2 q_jfade=vec2(9.,26.); // 缝从多远开始淡、到多远看不见（米）
uniform float q_rim=0.;       // 受光的一边，轮廓上多亮一点
vec3 q_joint_col(vec3 a,float j,float dist){ // 缝：比石头深一点、暖一点，远了淡掉
	float k=j*clamp(q_joint*q_line,0.,.9)*(1.-.85*smoothstep(q_jfade.x,q_jfade.y,dist));
	return a*(1.-k*vec3(.94,1.,1.06));
}
float q_rim_k(vec3 n,vec3 v,float up){return 1.+q_rim*pow(1.-clamp(abs(dot(n,v)),0.,1.),2.5)*(1.-smoothstep(.8,.95,up));}
uniform float q_eave=0.;      // 屋外：屋檐下、柱脚的柔暗拉开多少
uniform float q_ao=1.;        // 角落、屋檐下多暗
varying vec3 q_w;
float q_h(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float q_n(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(q_h(a),q_h(a+vec2(1,0)),b.x),mix(q_h(a+vec2(0,1)),q_h(a+vec2(1)),b.x),b.y);}
uniform sampler2D q_trees:filter_linear,repeat_disable,hint_default_black; // 树影图：这里离树多近，1 在树下，0 离树 16 米以外
uniform vec4 q_rect=vec4(0.,0.,1.,1.); // 树影图盖住的地方：起点 X、Z，宽、长（米）
uniform float q_wind=1.2; // 云影每秒走多少米
float q_shade(vec3 w,float up){
	if(q_cloud<.0005)return 1.; // 没有假云影就不算，省很多
	// 云影：三四十米一块，边柔，慢慢走。哪里都有
	vec2 p=w.xz+q_off+vec2(.85,.53)*q_wind*TIME;
	float c=q_n(p/vec2(34.,23.)+3.)*.70+q_n(p/11.+9.)*.22+q_n(p/3.1)*.08;
	float k=smoothstep(q_cov-.030,q_cov+.030,c); // 云挡住太阳：地、墙、栏杆、树都一起暗
	// 树影：只在树旁边，边像一簇簇叶子，留一点光斑；越近越密
	vec2 u=(w.xz-q_rect.xy)/q_rect.zw;float t=texture(q_trees,u).r;
	vec2 b=w.xz;float l=q_n(b/2.3+5.)*.50+q_n(b/.85+2.)*.32+q_n(b/.30)*.18;
	float d=smoothstep(-.02,.02,l-mix(.95,.34,t))*step(.01,t)*smoothstep(.45,.60,up)*mix(.55,1.,smoothstep(.90,.97,up)); // 叶子的影子只落在地上，斜屋顶一半
	return 1.-q_cloud*max(k,d);
}
void anime_q(vec3 a,vec3 shade,float dist,float up,out vec3 emission,out vec3 albedo){
	a=clamp(a,vec3(0.),vec3(1.5));
	vec3 d=pow(a,vec3(1.15))*shade*day_sky,l=max(a*lit_k*sun_k*q_sun*mix(1.,q_up,up),d);
	float ni=1.-smoothstep(.45,.95,max(sun_k.r,max(sun_k.g,sun_k.b))); // 晚上：暖灯和蓝月光交界的地方不要变成紫红
	vec3 m1=shade*day_sky,m2=max(lit_k*sun_k,m1);
	d.g*=mix(1.,max(1.,.485*(m1.r+m1.b)/max(m1.g,.01)),ni*smoothstep(.45,.85,m1.r/max(m1.b,.01)));l.g*=mix(1.,max(1.,.485*(m2.r+m2.b)/max(m2.g,.01)),ni*smoothstep(.45,.85,m2.r/max(m2.b,.01)));
	float k=q_haze*(1.-exp(-max(dist-q_hz.x,0.)/q_hz.y));vec3 h=q_hazec*day_sky;
	d=mix(d,h*.86,k);l=mix(l,h,k);
	float w=q_air*(1.-exp(-dist/22.));vec3 f=vec3(.50,.60,.62)*day_sky;d+=f*w*(1.-d);l+=f*w*.6*(1.-l); // 空气：最暗的地方抬亮一点，整张才透气
	vec3 s=before_tonemap(d);l=before_tonemap(l);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);l=lin_hex(l);
#endif
	albedo=max(l-s,vec3(0.));emission=s;
}
