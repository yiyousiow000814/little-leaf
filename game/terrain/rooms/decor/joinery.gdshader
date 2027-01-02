shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://town/relative.gdshaderinc"
varying vec3 local;
uniform vec4 paint:source_color;
uniform int axis;
void vertex(){
    local=VERTEX*vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz));
    POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
    if(axis==3){
        ALBEDO=COLOR.rgb;
        ROUGHNESS=.38;
        METALLIC=.34;
    }else{
        vec2 uv=(axis==1?local.yx:local.xy);
        float r=uv.x+.003*sin(uv.y*4.+uv.x*23.)+.0019*sin(uv.y*9.-uv.x*33.);
        float band=r*171.+.9*sin(r*27.);
        float g=.036*sin(band)+.022*cos(band*2.01)+.012*sin(band*3.7);
        float s=1.-smoothstep(.002,.010,fwidth(r));
        ALBEDO=paint.rgb*(1.+s*g+.032*sin(r*43.+uv.y*.7));
        ROUGHNESS=.77;
    }
}
