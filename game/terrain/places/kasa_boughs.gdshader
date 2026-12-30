shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled, specular_disabled;
varying vec3 paint;
void vertex() {
    vec3 stem=MODEL_MATRIX[3].xyz;
    vec2 offset=max(abs(stem.xz-vec2(21900.,6315.))-vec2(366.,345.),vec2(0.));
    float frost=1.-smoothstep(0.,150.,length(offset));
    // Survey factors scale the plant alone. Snow depth is in world metres.
    // Kasa 13275 sits under the north-west side of one low bough.
    // Shorten just those branch ends nearest the lantern, up to its cap.
    if (distance(stem.xz,vec2(21823.9,6128.3))<.05) {
        vec2 axis=normalize(vec2(-1.4,-.8));
        vec2 offset_m=(mat3(MODEL_MATRIX)*VERTEX).xz;
        float side=abs(dot(offset_m,vec2(axis.y,-axis.x)));
        float clip=(1.-smoothstep(.64,1.51,side))*(1.-smoothstep(.52,.69,VERTEX.y));
        float pull=max(0.,dot(axis,offset_m)-.67)*.93*clip;
        VERTEX+=breeze_local(-axis*pull,MODEL_MATRIX);
    }
    vec3 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    vec2 wind=breeze_plant(world,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,1.);
    VERTEX+=breeze_local(wind*(.083*max(0.,VERTEX.y)),MODEL_MATRIX);
    VERTEX.y+=UV.x*frost/max(.1,length(MODEL_MATRIX[1].xyz));
    vec3 albedo=pow(COLOR.rgb,vec3(2.2));
    vec3 white=mix(vec3(.336,.445,.564),vec3(.574,.649,.795),max(0.,NORMAL.y));
    paint=mix(albedo,white,clamp(UV.y*frost,0.,1.));
}
void fragment(){
    ALBEDO=paint;
    ROUGHNESS=1.;
}
