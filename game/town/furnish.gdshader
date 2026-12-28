shader_type spatial;
render_mode cull_disabled;

uniform sampler2D pbr : filter_nearest, repeat_disable;
uniform sampler2DArray prints : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float pipe_extension = 0.0;
uniform float pipe_height = 2.6;
varying flat int material_row;

void vertex() {
    material_row = int(UV2.x + 0.5);
    if (VERTEX.y > pipe_height - 0.001) {
        VERTEX.y += pipe_extension;
    }
}

void fragment() {
    vec4 base = texelFetch(pbr, ivec2(0, material_row), 0);
    vec4 kind = texelFetch(pbr, ivec2(1, material_row), 0);
    vec4 glow = texelFetch(pbr, ivec2(2, material_row), 0);
    if (kind.x >= 0.0) {
        base *= texture(prints, vec3(UV, kind.x));
    }
    ALBEDO = base.rgb;
    ROUGHNESS = kind.z;
    METALLIC = kind.y;
    EMISSION = glow.rgb * glow.a;
#ifdef TRANSLUCENT
    ALPHA = base.a;
#endif
}
