shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled,unshaded;
#include "res://town/station/shaders/light.gdshaderinc"
void vertex(){POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){ALBEDO=mix(COLOR.rgb*.72*day_sky,vec3(1.5,.98,.46),evening);}
