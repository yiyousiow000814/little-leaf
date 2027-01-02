#ifndef DD_DAY
#define DD_DAY
// A11 的白天颜色。算法跟 anime_color.gdshaderinc 一样，名字前面加 dd_，所以可以跟别的 include 放在一起。
// worldlight.gd 每一帧写 dd_look：x 开多少（0 = 完全是旧的算法），y 曝光，z 1=ACES，w 傍晚
global uniform vec4 dd_look;
global uniform float dd_night; // 晚上 1，小叶镇和麦丘村是 0
const vec3 dd_lit_k=vec3(1.06,1.025,.97);    // 晒到太阳：材质颜色乘这个
const vec3 dd_shade_sky=vec3(.45,.42,.56);   // 暗面朝上、靠屋檐：天光，偏紫
const vec3 dd_shade_low=vec3(.55,.475,.46);  // 暗面靠地：地面反上来的暖光
varying vec3 dd_sun_over;
vec3 dd_hex_lin(vec3 c){return mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));}
vec3 dd_lin_hex(vec3 c){c=max(c,vec3(0.));return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(vec3(.0031308),c));}
// 先定好屏幕上要什么颜色，再把曝光和 ACES 倒着算回去。Compatibility 的灯光直接加在 sRGB 上，所以要分开算。
vec3 dd_before_tonemap(vec3 y){
	if(dd_look.z<.5)return y/dd_look.y;
	y=min(y,vec3(.93))*0.781071;
	y=mat3(vec3(0.643038,0.059269,0.005962),vec3(0.311187,0.931436,0.063929),vec3(0.045775,0.009295,0.930118))*y;
	vec3 a=1.-.983729*y,b=.0245786-.432951*y,c=-.000090537-.238081*y;
	vec3 t=(-b+sqrt(max(b*b-4.*a*c,vec3(0.))))/(2.*a);
	t=mat3(vec3(1.764741,-0.147028,-0.036337),vec3(-0.675778,1.160252,-0.162436),vec3(-0.088963,-0.013224,1.198773))*t;
	return max(t,vec3(0.))/(1.8*dd_look.y);
}
// a 材质颜色（线性）。emission：暗面。albedo：晒到太阳多出来的那一份，只给太阳和月亮用。env.adjustment_enabled 要开着
void dd_anime(vec3 a,vec3 shade,out vec3 emission,out vec3 albedo){
	a=clamp(a,vec3(0.),vec3(1.5));
	vec3 d=pow(a,vec3(1.15))*shade;
	vec3 s=dd_before_tonemap(d),l=dd_before_tonemap(max(a*dd_lit_k*mix(vec3(1.),vec3(1.,.72,.45),dd_look.w),d));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=dd_lin_hex(s);l=dd_lin_hex(l);
#endif
	albedo=max(l-s,vec3(0.));emission=s;
}
// 路灯、窗里漏出来的灯照在材质自己的颜色上；太阳那一支再乘回 dd_sun_over
vec3 dd_lamp_albedo(vec3 a){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	return dd_lin_hex(max(a,vec3(.002)));
#else
	return max(a,vec3(.002));
#endif
}
vec3 dd_over(vec3 al,vec3 a){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	return dd_hex_lin(al)/max(a,vec3(.002));
#else
	return al/max(a,vec3(.002));
#endif
}
// 不看太阳灯的强度，只看有没有照到。别的灯照常加
vec3 dd_sun_part(vec3 n,vec3 l,float att,vec3 c,bool is_sun){
	float d=dot(n,l),t=smoothstep(.03,.14,d)*(.94+.06*smoothstep(.35,.65,d));
	return is_sun?vec3(t*smoothstep(.38,.62,att)):t*att*c/PI;
}
// 原来没有写 light() 的五个着色器（include 以前写 DD_SWITCH）：写了 light() 就读不到灯自己的大小（light_size），
// 补不回一模一样的光。所以平常根本不编译 light() 和白天的算法，用的就是 Godot 自己的光。
// worldlight.gd 只在白天颜色开着的时候给它们加上 DD_LIT。下面这条 Burley 只在早晚和边界慢慢过渡时用
float dd_burley(vec3 n,vec3 l,vec3 v,float rough){
	float nl=clamp(dot(n,l),0.,1.),nv=max(dot(n,v),1e-4),lh=clamp(dot(l,normalize(l+v)),0.,1.);
	float f=2.*lh*lh*rough-.5;
	return nl*(1.+f*pow(1.-nv,5.))*(1.+f*pow(1.-nl,5.));
}
// 放在 fragment() 最后（下雨那一步以前）。a 线性材质颜色，n 世界法线，ao 角落，extra 自己发的光
#if defined(DD_SWITCH) && !defined(DD_LIT)
#define DD_FINISH(a,n,ao,extra)
#else
#define DD_FINISH(a,n,ao,extra) dd_sun_over=vec3(1.);IRRADIANCE=vec4(0.,0.,0.,dd_look.x);if(dd_look.x>0.){vec3 dd_a=a,dd_e,dd_b;dd_anime(dd_a,mix(dd_shade_low,dd_shade_sky,.5+.5*(n).y)*mix(.72,1.,ao),dd_e,dd_b);EMISSION=mix(EMISSION,dd_e+extra,dd_look.x);ALBEDO=mix(ALBEDO,dd_lamp_albedo(dd_a),dd_look.x);dd_sun_over=dd_over(dd_b,dd_a);}
#endif
// 晚上没有灯照到的地方：跟小叶镇同一套，材质颜色乘一层蓝，只补到这么亮，已经更亮的不动
vec3 dd_night_base(vec3 a,float up,float ao,bool srgb_out){
	vec3 c=dd_lin_hex(clamp(a,vec3(0.),vec3(1.)))*mix(.82,1.,ao)*vec3(.24,.30,.44)*mix(.86,1.06,up);
	return srgb_out?c:dd_hex_lin(c);
}
#define DD_NIGHT(a,n,ao) if(dd_night>0.)EMISSION=mix(EMISSION,max(EMISSION,dd_night_base(a,.5+.5*(n).y,ao,OUTPUT_IS_SRGB)),dd_night);
// 放在 light()。old 是那个着色器原来的光
#define DD_LIGHT(old) if(dd_look.x<1.)DIFFUSE_LIGHT+=(1.-dd_look.x)*(old);if(dd_look.x>0.)DIFFUSE_LIGHT+=dd_look.x*(LIGHT_IS_DIRECTIONAL?dd_sun_over:vec3(1.))*dd_sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL);
#endif
