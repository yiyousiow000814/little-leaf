shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://maiqiu_houses/day/anime_color.gdshaderinc"
// 跟 11082 的 leaf 同一种画法，多了风。叶子、花、草：两面都看得到，背光的一面也透一点
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float detail_on=1.;
uniform vec2 wind=vec2(.85,.53);   // 风往哪边、多大；1 是平常的好天气
uniform float bend=.05;            // 一米高的地方最多歪多少米
uniform float base_y=-9.;          // 根在哪个高度；-9：高度写在 UV.x
uniform float span=.7;             // 多高算「梢」
vec3 sway(vec3 p,float h){          // 一阵一阵的风，从一边走到另一边；越靠梢越歪，根不动
	vec2 d=wind/max(length(wind),.01);float q=dot(p.xz,d),k=clamp(h/span,0.,1.5);
	float gust=.55+.45*sin(TIME*.37-q*.55)*sin(TIME*.23-q*.21+1.3);
	float s=sin(TIME*1.35-q*1.1+p.x*.9)+.45*sin(TIME*2.3-q*1.9+p.z*1.7);
	vec2 o=(d*(.45+.55*s)+vec2(-d.y,d.x)*.28*sin(TIME*1.7+p.x*2.1+p.z*1.3))*gust*bend*k*k*length(wind);
	return vec3(o.x,-dot(o,o)*.6/span,o.y);
}
varying vec3 wn;
void vertex(){
	vec3 at=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;float h=base_y<-8.?UV.x:max(0.,VERTEX.y-base_y);
	VERTEX+=sway(at-NODE_POSITION_WORLD,h)*mat3(MODEL_MATRIX);
	wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;}
void fragment(){
	vec3 n=normalize(wn),e,al;float dist=length(VERTEX),u=mix(.5,smoothstep(-.7,.9,n.y),q_leaf);
	vec3 a=COLOR.rgb*mix(vec3(1.),hex_lin(texture(detail,UV).rgb),detail_on*q_detail);
	a*=mix(vec3(.74,.86,.92),vec3(1.26,1.18,.96),u);
	a=max(mix(vec3(dot(a,vec3(.3,.6,.1))),a,q_sat),vec3(0.));
	vec3 sh=mix(shade_sky,vec3(.50,.56,.58),q_side*.7)*mix(.80,1.12,u);
	a*=mix(1.,.80,smoothstep(60.,160.,dist)*q_side);
	anime_q(a,sh,dist,max(n.y,0.),e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,1.);}
