shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_back;
#include "res://look/anime_color.gdshaderinc"
// 高速隧道里外所有东西都用这一个（从公路隧道那份改来）：墙、顶、路、走道、栏杆、灯壳、洞口的石头、盖土。
// 顶点颜色 rgb = 材质色号（sRGB），a = 角落软影；UV2.x = 灯照到多亮（1 = 灯附近的墙），UV2.y = 天光进来多少（洞外 1，深处 0）
uniform sampler2D brush:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float brush_amount=0.;
uniform float brush_size=2.4;
uniform sampler2D sign_tex:source_color,filter_linear_mipmap_anisotropic,hint_default_white;
uniform float is_sign=0.;
uniform vec4 grid=vec4(0.);          // 分格：宽、高、每层错开几分之几、从哪个高度开始。宽 0 = 不分格
uniform float grid_line=.006;        // 缝宽的一半（米）
uniform float grid_dark=.5;          // 缝深多少
uniform float grid_tone=.03;         // 一块一块的深浅
uniform float sheen=0.;              // 釉面：灯在墙板上的倒影
uniform float lamp_step=4.;
uniform float inner_air=.095;
uniform vec3 lamp_color=vec3(1.,.78,.50);
uniform float lamp_power=.9;
uniform float street_on=0.;          // 路灯开了没有：0 白天，1 晚上
uniform vec3 street_color=vec3(1.,.80,.52);
uniform vec3 lamp_floor=vec3(.05,.048,.055);
varying vec3 wn;varying vec3 wp;
varying flat float inst;
void vertex(){inst=INSTANCE_CUSTOM.x;wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float h1(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
void fragment(){
	vec3 a=hex_lin(COLOR.rgb);float far=length(VERTEX);vec3 n=normalize(wn);
	if(is_sign>.5)a=texture(sign_tex,UV).rgb;
	else a*=1.+(texture(brush,UV/brush_size).r*2.-1.)*brush_amount*(1.-.7*smoothstep(10.,45.,far));
	if(grid.x>0.){
		vec2 q=vec2(UV.x,UV.y-grid.w)/grid.xy;float r=floor(q.y);q.x+=r*grid.z;
		vec2 c=floor(q),f=min(fract(q),1.-fract(q))*grid.xy,w=fwidth(UV)*.75+.0015;
		vec2 l=(1.-smoothstep(vec2(grid_line),vec2(grid_line)+w,f))*clamp(grid_line*1.6/w,0.,1.);
		a*=1.+(h1(c+3.)-.5)*2.*grid_tone;
		float jn=clamp(max(l.x,l.y),0.,1.)*grid_dark*(1.-smoothstep(9.,26.,far*.5));a*=mix(vec3(1.),vec3(.62,.56,.52),jn);
	}
	float ao=clamp(COLOR.a,0.,1.),day=min(UV2.y,1.),street=(max(UV2.y-1.,0.)*8.+inst)*street_on,lamp=UV2.x/(1.+.20*UV2.x)*1.10;
	// 洞外的暗面，跟车站同一种算法（统一画面：q_ 开头的数由 set_look 填，没填就是游戏现在的样子）
	vec3 sh=mix(shade_sky*vec3(1.05,1.02,1.12),shade_low,clamp(.18-n.y*.55,0.,.75));
	sh=mix(sh,shade_side,q_side*.75*(1.-abs(n.y))*.8);
	sh*=(1.+.12*max(n.y,0.)-.16*max(-n.y,0.))*mix(vec3(.62,.60,.68),vec3(1.05),mix(ao,ao*ao,q_eave));
	// 洞里的光
	vec3 in_=(lamp_color*lamp_power*lamp+lamp_floor)*mix(.66,1.,ao);
	if(sheen>0.){          // 平滑的墙板照出对面那一排灯：一段一段竖着拉长的柔光
		vec3 v=normalize(wp-CAMERA_POSITION_WORLD),t=normalize(cross(vec3(0.,1.,0.),n));float k=max(-dot(v,n),.03);
		float s=UV.x+dot(v,t)*sign(dot(dFdx(wp),t)*dFdx(UV.x)+dot(dFdy(wp),t)*dFdy(UV.x))/k*14.1,y=UV.y+v.y/k*14.1;
		float u=(fract(s/lamp_step+.5)-.5)*lamp_step;
		float g=exp(-u*u/2.2)*exp(-pow((y-4.6)/2.6,2.));
		in_+=lamp_color*lamp_power*sheen*g*(.35+.65*pow(1.-k,3.))*smoothstep(.0,.35,lamp);
	}
	vec3 base=pow(clamp(a,vec3(0.),vec3(1.5)),vec3(1.15));
	vec3 d=base*(sh*day_sky*day+in_*(1.-.75*day*clamp(dot(day_sky,vec3(.3333)),0.,1.)));
	d+=base*street_color*street*.95*mix(.75,1.,ao);          // 路灯照到的
	vec3 l=max(a*lit_k*sun_k*q_sun*mix(1.,q_up,max(n.y,0.))*mix(.82,1.,ao),d);
	float qk=q_haze*(1.-exp(-max(far-q_hz.x,0.)/q_hz.y))*day;d=mix(d,q_hazec*day_sky*.86,qk);l=mix(l,q_hazec*day_sky,qk);
	float qa=q_air*(1.-exp(-far/22.))*day;vec3 qf=vec3(.50,.60,.62)*day_sky;d+=qf*qa*(1.-d);l+=qf*qa*.6*(1.-l);
	float w2=inner_air*(1.-exp(-far/22.))*(1.-day);d+=lamp_color*.42*lamp_power*w2*(1.-d);          // 洞里越远越有一点点灯光的雾
	vec3 s=before_tonemap(d),L=before_tonemap(l);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);L=lin_hex(L);
#endif
	ALBEDO=max(L-s,vec3(0.))*smoothstep(.10,.5,day);EMISSION=s;ROUGHNESS=1.;
}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,0.);}
