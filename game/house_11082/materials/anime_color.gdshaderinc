// 让游戏里的颜色等于设计图：先定好屏幕上要什么颜色，再把 765 的曝光和 ACES 调色倒着算回去。
// Forward+ 和 Compatibility 都适用。Compatibility 的画面缓冲里放的是 sRGB，灯光也直接加在 sRGB 上，所以要分开算。
uniform float exposure=.725;      // 跟 env.tonemap_exposure 一样
uniform bool aces=true;           // env.tonemap_mode 是不是 ACES
uniform vec3 day_sky=vec3(1.);    // 这个时刻的天光是中午的几倍
uniform vec3 lit_k=vec3(1.06,1.025,.97);   // 晒到太阳：材质颜色乘这个
uniform vec3 shade_sky=vec3(.45,.42,.56);  // 暗面朝上、靠屋檐：天光，偏紫
uniform vec3 shade_low=vec3(.55,.475,.46);  // 暗面靠地：地面反上来的暖光
#include "res://house_11082/materials/颜色.gdshaderinc" // 跟 PR 740 共用/颜色和光线 里的是同一份；游戏里放好以后改成那个路径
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
// a 是材质颜色（线性）。暗面写进 EMISSION，晒到太阳多出来的写进 ALBEDO，再由 sun_part() 打开
void anime(vec3 a,vec3 shade,out vec3 emission,out vec3 albedo){
	vec3 d=pow(a,vec3(1.15))*shade*day_sky;
	vec3 s=before_tonemap(d),l=before_tonemap(max(a*lit_k*sun_k,d));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);l=lin_hex(l);
#endif
	albedo=max(l-s,vec3(0.));emission=s;
}
// 不看太阳灯的强度，只看有没有照到，所以换灯光设置颜色也不变。别的灯照常加。
vec3 sun_part(vec3 n,vec3 l,float att,vec3 c,bool is_sun,float back){
	float d=dot(n,l);d=mix(d,abs(d)*.5+d*.5+.06,back);
	float t=smoothstep(.03,.14,d)*(.94+.06*smoothstep(.35,.65,d));
	return is_sun?vec3(t*smoothstep(.38,.62,att)):t*att*c/PI;
}
