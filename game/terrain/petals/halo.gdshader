shader_type spatial;
// #740 b081c648 / halo for the two high/low street styles.
render_mode blend_add, unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "dusk.gdshaderinc"
uniform vec3 hue : source_color = vec3(1.,.7,.4); uniform float power = .3;
uniform vec2 size = vec2(1.);
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    VERTEX = transpose(mat3(MODEL_MATRIX)) * (INV_VIEW_MATRIX[0].xyz * VERTEX.x * size.x + vec3(0.,VERTEX.y * size.y,0.));
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){ float d = length(UV-.5)*2.; ALBEDO = lit*hue*power*pow(clamp(1.-d,0.,1.),2.2); }
