shader_type spatial;
render_mode cull_disabled,unshaded;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform vec3 warm:source_color=vec3(1.,.82,.55);uniform float power=1.;
void vertex(){POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){ALBEDO=warm*power;}
