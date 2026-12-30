shader_type spatial;
#include "res://town/relative.gdshaderinc"
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled;
void vertex(){POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){vec2 p=abs(UV-.5)*2.;ALBEDO=vec3(.07,.06,.11);ALPHA=.62*(1.-smoothstep(.72,1.,p.y))*(1.-smoothstep(.93,1.,p.x));}
