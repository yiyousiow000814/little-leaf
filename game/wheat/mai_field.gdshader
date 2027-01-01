shader_type spatial;
render_mode world_vertex_coords, cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://kit/breeze.gdshaderinc"
#include "res://terrain/snowline.gdshaderinc"
#include "res://wheat/crops_vertex.gdshaderinc"
#include "res://terrain/places/mai_sun.gdshaderinc"
void fragment(){
    if (!FRONT_FACING) NORMAL=-NORMAL;
    float ear=smoothstep(.114,.119,UV.x);
    float fleck=1.;
    if(section==2){
        float strand=fract(sin(floor(UV.y*27.)*71.31)*913.59);
        if(UV.x>.118+.032*strand) discard;
        fleck=.94+.12*strand;
    }
    vec3 lit=mix(vec3(211.,168.,81.),vec3(229.,183.,78.),ear);
    vec3 shade=mix(vec3(132.,103.,59.),vec3(143.,112.,57.),ear);
    float variation=.93+.09*COLOR.r;
    if(section==2){lit=vec3(223.,177.,76.);shade=vec3(139.,108.,55.);}
    mai_pair(lit,shade,vec3(84.,76.,64.),variation*fleck*ripple*mix(.77,1.,smoothstep(.0,.09,UV.x)),ALBEDO,EMISSION);
    ROUGHNESS=.96-.27*rain;
}
void light(){
    if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(two_tone(vec3(0.,1.,0.),mat3(INV_VIEW_MATRIX)*LIGHT)*ATTENUATION);
    else DIFFUSE_LIGHT+=ATTENUATION*LIGHT_COLOR/PI;
}
