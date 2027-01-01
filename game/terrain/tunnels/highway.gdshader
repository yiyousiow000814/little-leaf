shader_type spatial;
render_mode cull_disabled;
#include "res://terrain/tunnels/light.gdshaderinc"
#include "res://town/relative.gdshaderinc"
varying vec3 site;
void vertex(){
    POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
    site=VERTEX;
}
void fragment(){
    NORMAL=FRONT_FACING?NORMAL:-NORMAL;
    vec3 base=pow(max(COLOR.rgb,vec3(0.)),vec3(2.2));
    ALBEDO=OUTPUT_IS_SRGB?COLOR.rgb:base;
    ROUGHNESS=.92;
    EMISSION=vec3(0.);
    illuminate(CAMERA_POSITION_WORLD,site,base,ALBEDO,EMISSION);
}
