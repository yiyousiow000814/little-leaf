shader_type spatial;
render_mode unshaded,blend_mix,depth_draw_never,shadows_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 消防箱的玻璃门：很清，只有一道宽的柔光
uniform vec3 lamp_color=vec3(1.,.78,.50);uniform float lamp_power=.9;uniform vec3 lamp_floor;
void fragment(){float s=UV.x*.62+UV.y*.5;float b=smoothstep(.30,.42,s)*(1.-smoothstep(.52,.62,s))+.5*smoothstep(.68,.72,s)*(1.-smoothstep(.76,.80,s));vec3 c=before_tonemap(mix(vec3(.55,.66,.63),mix(lamp_color,vec3(1.),.6),b)*.8);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	c=lin_hex(c);
#endif
	ALBEDO=c;ALPHA=.07+.16*b;}
