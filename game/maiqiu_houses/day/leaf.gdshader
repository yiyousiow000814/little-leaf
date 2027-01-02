shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://maiqiu_houses/day/anime_color.gdshaderinc"
// 叶子、花、草：两面都看得到，背光的一面也透一点
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float detail_on=1.;
varying vec3 wn;
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;}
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
