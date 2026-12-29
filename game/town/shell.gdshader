shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://town/relative.gdshaderinc"

uniform vec4 tint : source_color;
uniform float surface_roughness;
uniform vec3 light_color : source_color = vec3(0.0);
uniform float energy = 0.0;
varying vec4 paint;

void vertex() {
    // Match the sRGB vertex paint on the existing house and glass banks.
    paint = COLOR;
    if (!OUTPUT_IS_SRGB) {
        paint.rgb = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + .055) / 1.055, vec3(2.4)), step(vec3(.04045), COLOR.rgb));
    }
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
    ALBEDO = paint.rgb * tint.rgb;
    ROUGHNESS = surface_roughness;
    EMISSION = light_color * energy;
#ifdef PANE
    ALPHA = paint.a * tint.a;
#endif
}
