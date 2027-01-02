shader_type spatial;
render_mode cull_disabled;
#include "res://town/relative.gdshaderinc"

uniform sampler2D timber : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float daylight = 1.;
uniform float surface_roughness = .8;

void vertex(){
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	// Keep the grain direction and plank divisions in the authored UVs.
	vec3 stain=texture(timber,UV).rgb*COLOR.rgb;
	float value=dot(stain,vec3(.28,.58,.14));
	vec3 tone=mix(stain,value*vec3(1.27,1.,.76),.24);
	ALBEDO=tone*vec3(.48,.497,.505);
	EMISSION=ALBEDO*daylight*vec3(.185,.18,.19);
	ROUGHNESS=surface_roughness;
	SPECULAR=.21;
}
