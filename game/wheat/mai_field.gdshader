shader_type spatial;
render_mode world_vertex_coords, cull_disabled, ambient_light_disabled, specular_disabled;
#include "res://kit/breeze.gdshaderinc"
#include "res://terrain/snowline.gdshaderinc"
#define MAI_STALKS
varying float patch_tone;
#include "res://wheat/crops_vertex.gdshaderinc"
#include "res://terrain/places/mai_sun.gdshaderinc"
// The shared sheaf uses 0..0.118 of bend for the stem and 0.118..0.15
// for the head. Vary the whole clump rather than individual blades.
void fragment(){
    if (!FRONT_FACING) NORMAL=-NORMAL;
    float ear=smoothstep(.117,.118,UV.x);
    float fleck=1.;
    if(section==2){
        float strand=fract(sin(floor(UV.y*27.)*71.31)*913.59);
        if(UV.x>.118+.032*strand) discard;
        fleck=.94+.12*strand;
    }
    vec3 stalk=mix(vec3(163.,130.,63.),vec3(203.,166.,85.),smoothstep(.002,.06,UV.x));
    vec3 head=vec3(220.,181.,82.);
    vec3 lit=mix(stalk,head,ear);
    lit=mix(lit,mix(vec3(224.,198.,124.),vec3(239.,214.,140.),ear),max(0.,patch_tone)*.44);
    lit=mix(lit,mix(vec3(163.,130.,63.),vec3(189.,145.,63.),ear),max(0.,-patch_tone)*.36);
    float variation=.965+.05*COLOR.r;
    mai_pair(lit,lit*vec3(.625,.611,.71),vec3(84.,76.,64.),variation*fleck*ripple,ALBEDO,EMISSION);
    ROUGHNESS=.96-.27*rain;
}
void light(){
    if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(two_tone(vec3(0.,1.,0.),mat3(INV_VIEW_MATRIX)*LIGHT)*ATTENUATION);
    else DIFFUSE_LIGHT+=ATTENUATION*LIGHT_COLOR/PI;
}
