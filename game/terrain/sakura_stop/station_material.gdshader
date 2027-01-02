shader_type spatial;
render_mode cull_disabled,specular_disabled,ambient_light_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 樱花车站：shade_sky (.68,.69,1.0)，shade_low (.80,.78,.90)，lit_k (.97,.94,.86)
uniform sampler2D tex:source_color,hint_default_white,filter_linear_mipmap_anisotropic,repeat_enable;
uniform bool tex_on=false;   // 有贴图的材质才打开。没有 UV、没有贴图的石、铜、漆面一律不读 tex，有的显卡读了会变全黑
uniform float wall_from=-1000.; // 靠轨道的月台侧墙：这个高度以下、朝旁边的面，照设计图压暗一点
varying vec3 spot;
varying vec3 wn;
void vertex(){spot=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);}
void fragment(){
 vec3 t=vec3(1.);
 if(tex_on){t=texture(tex,UV).rgb;if(OUTPUT_IS_SRGB)t=hex_lin(t);}
 vec3 a=COLOR.rgb*t,e,b;
 if(spot.y<wall_from && abs(wn.y)<.5 && abs(spot.z-13106.)<2.6)a*=mix(vec3(.62,.58,.68),vec3(.80,.76,.82),smoothstep(-1.3,0.,spot.y-wall_from));
 float up=.5+.5*(FRONT_FACING?wn.y:-wn.y);
 anime(a,mix(shade_low,shade_sky,up),e,b);
 EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(b,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.);}
