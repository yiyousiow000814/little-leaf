shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://maiqiu_houses/day/anime_color.gdshaderinc"
#include "res://maiqiu_houses/day/coat_house.gdshaderinc"
// 房子外面。顶点颜色 RGB = 材质本身的颜色（线性，色号表里的 #RRGGBB），A = 烤好的软影（1 亮，0 暗）；detail 只有很轻的深浅，平均值是 1
// 光和画面的数字都在 res://maiqiu_houses/day/day.gd，不写在这里
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float detail_on=1.;
uniform float wood_on=0.;  // 1：木头这一类料；里面刷了漆的（绿、红、白）自己认出来，不套木头的颜色
uniform float joint=0.;    // 1：石缝。顶点颜色是旁边石头的颜色，深多少由 q_joint、q_line 管
varying vec3 wn;varying vec3 at;
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;at=VERTEX;q_w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
	float dist=length(VERTEX);vec3 a=clamp(COLOR.rgb,0.,1.);float ao=clamp(COLOR.a,0.,1.);
	float wood=wood_on*smoothstep(.10,.30,(a.r-a.b)/max(a.r,.02))*smoothstep(1.06,1.25,a.r/max(a.g,.02))*(1.-smoothstep(3.0,4.5,a.r/max(a.g,.02)))*(1.-smoothstep(.45,.65,a.r));
	float k=min(detail_on*mix(q_detail,1.15,q_wood*wood)*q_line,1.3)*(1.-q_fade*(1.-exp(-dist/mix(14.,34.,q_wood*wood))));
	a*=mix(vec3(1.),hex_lin(texture(detail,UV).rgb),k);
	a=q_joint_col(a,joint,dist);
	vec3 n=normalize(wn),sh,e,al;
	a*=1.+.11*smoothstep(.12,.5,n.y)*(1.-smoothstep(.8,.95,n.y))-.12*smoothstep(.12,.5,-n.y); // 磨圆的棱边，近看才有厚度
	coat(a,sh,n,at,dist,ao,wood);
	anime_q(a,sh,dist,max(n.y,0.),e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.)*(LIGHT_IS_DIRECTIONAL?q_rim_k(NORMAL,VIEW,normalize(wn).y):1.);}
