shader_type spatial;
render_mode unshaded;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 灯罩：自己发光，颜色跟照在墙上的是同一盏灯
void fragment(){vec3 c=before_tonemap(mix(vec3(1.,.80,.46),vec3(1.,.93,.76),pow(max(dot(NORMAL,VIEW),0.),1.5))*.92);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	c=lin_hex(c);
#endif
	ALBEDO=c;}
