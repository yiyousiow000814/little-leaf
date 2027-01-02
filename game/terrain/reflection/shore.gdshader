shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
#include "res://terrain/reflection/clip.gdshaderinc"
varying float elevation;
uniform bool facade = false;
varying vec3 local;

void vertex() {
    local = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
    elevation = local.y;
}

void fragment() {
    if (water_cut(CAMERA_VISIBLE_LAYERS, elevation)) discard;
    vec3 paint = COLOR.rgb;
    if (!OUTPUT_IS_SRGB) paint = mix(paint/12.92, pow((paint+.055)/1.055,vec3(2.4)),
        step(vec3(.04045),paint));
    // Same rhythm as places/distant. The shore uses the actual far roof
    // surfaces instead of drawing every interior and every window reveal.
    if (facade) {
        vec3 facing = mat3(INV_VIEW_MATRIX) * NORMAL;
        vec2 along = normalize(vec2(facing.z,-facing.x) + vec2(.00001));
        vec2 uv = vec2(dot(local.xz,along)/3.23,local.y/3.19);
        vec2 pane = 1.-smoothstep(vec2(.16,.2),vec2(.23,.29),abs(fract(uv)-.5));
        paint *= 1.-.48*pane.x*pane.y*(1.-smoothstep(.14,.47,abs(facing.y)));
    }
    ALBEDO = paint * vec3(.585,.585,.595);
    ROUGHNESS = .91;
}
