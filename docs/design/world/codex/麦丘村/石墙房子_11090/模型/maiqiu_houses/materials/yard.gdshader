shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://maiqiu_houses/materials/anime_color.gdshaderinc"
// 院子、院墙、石板路用：颜色在贴图里，tint 是材质自己的颜色（线性）；明暗跟房子的 surface 一样
uniform sampler2D albedo_tex:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform sampler2D normal_tex:filter_linear_mipmap_anisotropic,repeat_enable,hint_normal;
uniform vec3 tint=vec3(1.);uniform float normal_on=0.;
uniform float sun_on=1.;  // 0：窗后面的房间，不吃太阳
varying vec3 wn;varying float wy;
uniform float ground=0.;  // 院子地面的世界高度，脚本填
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;wy=(MODEL_MATRIX*vec4(VERTEX,1.)).y;}
void fragment(){
	vec3 a=hex_lin(texture(albedo_tex,UV).rgb)*tint*COLOR.rgb;
	NORMAL_MAP=texture(normal_tex,UV).rgb;NORMAL_MAP_DEPTH=normal_on;
	vec3 n=normalize(wn);vec3 e,al;
	// 磨圆的棱边：朝天那条亮一点，朝地那条暗一点，近看才有厚度
	a*=1.+.11*smoothstep(.12,.5,n.y)*(1.-smoothstep(.8,.95,n.y))-.12*smoothstep(.12,.5,-n.y);
	// 手绘的渐变：墙脚暖，往上慢慢变成天光的颜色；朝上的面最亮，朝下的面压暗
	vec3 sh=mix(shade_low,shade_sky,smoothstep(.0,3.2,wy-ground)*(1.-max(-n.y,0.))*.85+.15);
	sh*=1.+.12*max(n.y,0.)-.22*max(-n.y,0.);
	anime(a,sh,e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=sun_on*(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.);}
