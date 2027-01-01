shader_type spatial;
render_mode world_vertex_coords,cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://kit/breeze.gdshaderinc"
#include "res://terrain/snowline.gdshaderinc"
#include "res://house_11082/materials/anime_color.gdshaderinc"
#include "res://look/autumn.gdshaderinc"
uniform float rain=0.;
varying vec3 tone;
varying float up;
void vertex(){
    vec2 bend=breeze_plant(VERTEX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,1.);
    VERTEX.xz+=UV.x*bend;
    VERTEX.y-=UV.x*(dot(bend,bend)*.11+rain*.23);
    up=normalize(NORMAL).y;
    tone=thaw_foliage(COLOR.rgb,MODEL_MATRIX[3].xyz,up,UV.y-.5);
}
void fragment(){
    if(!FRONT_FACING)NORMAL=-NORMAL;
    vec3 e,b;
    vec3 a=leaf_color(tone,.5,up,1.,e,b);
    EMISSION=e;
    ALBEDO=lamp_albedo(a);
    sun_over=over(b,a);
    ROUGHNESS=.96-.27*rain;
}
void light(){
    DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,1.);
}
