shader_type spatial;
#include "res://terrain/reflection/clip.gdshaderinc"
#include "res://town/relative.gdshaderinc"
render_mode cull_back;
uniform vec4 pane : source_color;
void vertex(){
    POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
    if(water_cut(CAMERA_VISIBLE_LAYERS,(INV_VIEW_MATRIX*vec4(VERTEX,1.)).y))discard;
    ALBEDO=COLOR.rgb*pane.rgb*.34;
    ALPHA=pane.a;
    ROUGHNESS=.1;
}
