shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://maiqiu_houses/materials/anime_color.gdshaderinc"
// 顶点颜色 = 材质本身的颜色（线性，色号表里的 #RRGGBB）；detail 只有很轻的深浅，平均值是 1
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float detail_on=1.;
uniform float sun_on=1.;  // 0：窗后面的房间，不吃太阳
uniform float lamp=0.;    // 只给窗后面的房间：晚上开灯 1，关灯 0。脚本的 set_lamps 来填
varying vec3 wn;varying float wy;
uniform float ground=0.;  // 院子地面的世界高度，脚本填
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;wy=(MODEL_MATRIX*vec4(VERTEX,1.)).y;}
void fragment(){
	vec3 d=hex_lin(texture(detail,UV).rgb);
	vec3 a=COLOR.rgb*mix(vec3(1.),d,detail_on);
	vec3 n=normalize(wn);vec3 e,al;
	// 磨圆的棱边：朝天那条亮一点，朝地那条暗一点，近看才有厚度
	a*=1.+.11*smoothstep(.12,.5,n.y)*(1.-smoothstep(.8,.95,n.y))-.12*smoothstep(.12,.5,-n.y);
	// 手绘的渐变：墙脚暖，往上慢慢变成天光的颜色；朝上的面最亮，朝下的面压暗
	vec3 sh=mix(shade_low,shade_sky,smoothstep(.0,3.2,wy-ground)*(1.-max(-n.y,0.))*.85+.15);
	sh*=1.+.12*max(n.y,0.)-.22*max(-n.y,0.);
	anime(a,sh,e,al);
	if(lamp>.01){ // 开灯：暖黄，靠天花板最亮，往下慢慢暗，不是一块平的亮板
		vec3 warm=before_tonemap(min(pow(a,vec3(.8))*vec3(1.10,.70,.33)*mix(.55,1.,smoothstep(.2,2.6,wy-ground)),vec3(1.)));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
		warm=lin_hex(warm);
#endif
		e=max(e,warm*lamp);
	}
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=sun_on*(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.);}
