shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 屋里用：太阳不照，只吃挂灯。颜色来自模型的顶点颜色，detail 只有很轻的深浅。
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform vec3 room_shade=vec3(.56,.50,.50);   // 灯照不到的地方
uniform vec3 room_light=vec3(1.04,.965,.84);  // 灯下
varying vec3 wn;
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;}
void fragment(){
	vec3 a=COLOR.rgb*hex_lin(texture(detail,UV).rgb);vec3 n=normalize(wn);
	// 朝上的面亮一点，朝下的面是地板反上来的暖光
	vec3 sh=room_shade*(1.+.16*max(n.y,0.))*mix(vec3(1.),vec3(.92,.84,.76),max(-n.y,0.));
	vec3 d=pow(a,vec3(1.1))*sh*mix(vec3(1.),day_sky,.5);
	vec3 s=before_tonemap(d),l=before_tonemap(max(a*room_light,d));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);l=lin_hex(l);
#endif
	EMISSION=s;ALBEDO=max(l-s,vec3(0.));ROUGHNESS=1.;
}
void light(){
	if(!LIGHT_IS_DIRECTIONAL){
		float d=dot(NORMAL,LIGHT)*.5+.5;
		DIFFUSE_LIGHT+=vec3(smoothstep(.42,.80,d)*smoothstep(.0,.85,ATTENUATION*LIGHT_COLOR.r/PI)*.62);
	}
}
