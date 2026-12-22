shader_type canvas_item;
render_mode blend_premul_alpha;

// Interpolate two complete orthographic exposures at one ground pivot.
// Mix coverage and premultiplied colour together, including at atlas seams.
uniform sampler2D following : source_color, filter_linear_mipmap, repeat_disable;
uniform vec4 uv_mapping;
uniform float phase;
varying vec4 tint;

void vertex() {
    tint = COLOR;
}

void fragment() {
    vec4 a = texture(TEXTURE, UV);
    vec4 b = texture(following, UV * uv_mapping.xy + uv_mapping.zw);
    vec4 result = mix(vec4(a.rgb * a.a, a.a), vec4(b.rgb * b.a, b.a), phase);
    COLOR = result * vec4(tint.rgb * tint.a, tint.a);
}
