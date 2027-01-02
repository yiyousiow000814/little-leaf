shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_back;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 隧道里外所有东西都用这一个：墙、顶、路、走道、栏杆、灯壳、洞口的石头、盖土。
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
uniform float lamp_step=10.;
uniform float inner_air=.095;
uniform vec3 lamp_color=vec3(1.,.78,.50);
uniform float lamp_power=.9;
uniform vec3 lamp_floor=vec3(.05,.048,.055);
varying vec3 wn;varying vec3 wp;
uniform float inst=0.;          // 1 = 重复零件（MultiMesh）：UV2 是每个点跟整件比的亮暗，整件多亮在 INSTANCE_CUSTOM.xy
void vertex(){
	mat3 m=mat3(MODEL_MATRIX);wn=m*(NORMAL/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2])));wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	UV2.x*=8.;          // 模型里灯光存成 0 到 1，乘回来
	if(inst>.5)UV2=vec2(UV2.x*INSTANCE_CUSTOM.x,min(UV2.y*INSTANCE_CUSTOM.y,1.));
}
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
	float ao=clamp(COLOR.a,0.,1.),day=UV2.y,lamp=UV2.x/(1.+.20*UV2.x)*1.10;
	// 洞外的暗面，跟车站、院子同一种算法
	vec3 sh=mix(shade_sky*vec3(1.05,1.02,1.12),shade_low,clamp(.18-n.y*.55,0.,.75));
	sh*=(1.+.12*max(n.y,0.)-.16*max(-n.y,0.))*mix(vec3(.62,.60,.68),vec3(1.05),ao);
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
	vec3 l=max(a*lit_k*sun_k*mix(.82,1.,ao),d);
	float w2=inner_air*(1.-exp(-far/22.))*(1.-day);d+=lamp_color*.42*lamp_power*w2*(1.-d);          // 洞里越远越有一点点灯光的雾
	vec3 s=before_tonemap(d),L=before_tonemap(l);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);L=lin_hex(L);
#endif
	ALBEDO=max(L-s,vec3(0.))*smoothstep(.10,.5,day);EMISSION=s;ROUGHNESS=1.;
}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,0.);}
