shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://maiqiu_houses/materials/anime_color.gdshaderinc"
// 叶子、花、草：两面都看得到，背光的一面也透一点
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float detail_on=1.;
varying vec3 wn;
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;}
void fragment(){
	vec3 d=hex_lin(texture(detail,UV).rgb);
	vec3 a=COLOR.rgb*mix(vec3(1.),d,detail_on);
	vec3 n=normalize(wn);vec3 e,al;
	// 一团叶子：上面亮、偏黄，下面深、偏青
	float u=smoothstep(-.7,.9,n.y);
	a*=mix(vec3(.66,.80,.90),vec3(1.16,1.10,.92),u);
	anime(a,shade_sky*mix(.80,1.12,u),e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,1.);}
