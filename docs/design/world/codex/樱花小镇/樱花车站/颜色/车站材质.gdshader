shader_type spatial;
render_mode cull_disabled,specular_disabled,ambient_light_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 樱花车站：shade_sky (.68,.69,1.0)，shade_low (.80,.78,.90)，lit_k (.97,.94,.86)
uniform sampler2D tex:source_color,hint_default_white,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 wn;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);}
void fragment(){
 vec3 t=texture(tex,UV).rgb;
 if(OUTPUT_IS_SRGB)t=hex_lin(t);
 vec3 a=COLOR.rgb*t,e,b;
 float up=.5+.5*(FRONT_FACING?wn.y:-wn.y);
 anime(a,mix(shade_low,shade_sky,up),e,b);
 EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(b,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.);}
