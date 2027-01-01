shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 隧道里外所有东西都用这一个算法：墙、道砟、枕木、钢轨、石头、土、草地。所以洞里不会再有"墙全黑、轨道发亮"。
// 顶点颜色 rgb = 材质色号（sRGB），a = 角落的软影；UV2.x = 灯照到多亮，UV2.y = 天光进来多少（洞外 1，洞里深处 0）
uniform sampler2D brush:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;   // 灰度图，中间值 .5
uniform float brush_amount=1.;

uniform vec3 lamp_color=vec3(1.,.63,.25); // 线性
uniform float lamp_power=1.15;
uniform vec3 lamp_floor=vec3(.05,.046,.052);   // 两盏灯中间、灯照不到的地方还剩多少光
void fragment(){
	vec3 a=hex_lin(COLOR.rgb);float far=length(VERTEX);
	float t=texture(brush,UV).r*2.-1.;
	a*=1.+t*brush_amount*(1.-.65*smoothstep(12.,60.,far));       // 近处清楚，远处慢慢淡掉
	vec3 n=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
	n=FRONT_FACING?n:-n;float u_=smoothstep(-.7,.9,n.y);a*=mix(vec3(.66,.74,.86),vec3(1.14,1.08,.94),u_);
	float ao=COLOR.a,day=UV2.y,lamp=UV2.x*1.6;
	vec3 sh=mix(shade_low,shade_sky,smoothstep(.35,.95,ao)*.85+.1);
	sh*=(1.+.12*max(n.y,0.)-.18*max(-n.y,0.))*mix(.52,1.,ao);
	vec3 in_=lamp_color*lamp_power*lamp*mix(.6,1.,ao)+lamp_floor*mix(.6,1.,ao);
	vec3 base=pow(a,vec3(1.15));
	vec3 d=base*(sh*day_sky*day+in_*(1.-day*.9));
	vec3 l=max(a*lit_k*sun_k*mix(.80,1.,ao),d);
	vec3 s=before_tonemap(d),L=before_tonemap(l);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);L=lin_hex(L);
#endif
	ALBEDO=max(L-s,vec3(0.))*smoothstep(.22,.5,day);EMISSION=s;ROUGHNESS=1.;
}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,1.);}
