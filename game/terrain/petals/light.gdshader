shader_type spatial;
// #740 e5067615 / light for the first two street lamps.
render_mode cull_disabled, unshaded, shadows_disabled;
#include "dusk.gdshaderinc"
uniform vec3 hue : source_color = vec3(1.);
uniform float power = 1.6;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){ ALBEDO = mix(vec3(.85),hue*power,lit); }
