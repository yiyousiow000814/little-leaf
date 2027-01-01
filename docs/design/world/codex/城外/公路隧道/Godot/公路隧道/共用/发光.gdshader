shader_type spatial;
render_mode unshaded,shadows_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 灯罩和反光片：自己发亮。灯罩的颜色跟照在墙上的是同一盏灯
uniform vec3 lamp_color=vec3(1.,.78,.50);uniform float lamp_power=.9;uniform vec3 lamp_floor;
uniform float own=0.;          // 1 = 用顶点颜色（反光片）
void fragment(){float k=pow(max(dot(NORMAL,VIEW),0.),1.2);vec3 c=mix(mix(lamp_color,vec3(1.),.30),mix(lamp_color,vec3(1.),.78),k)*.93;c=mix(c,hex_lin(COLOR.rgb)*.95,own);c=before_tonemap(c);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	c=lin_hex(c);
#endif
	ALBEDO=c;}
