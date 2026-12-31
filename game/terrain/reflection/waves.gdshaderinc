// Only the visible water passes bind this texture. It is never sampled
// from the reflection camera, not even by the underwater terrain.
uniform sampler2D quay_picture : filter_linear, repeat_disable;
uniform float quay_weight = 0.;
uniform float quay_rain = 0.;

vec3 reflect_shore(vec3 sea, vec2 screen, float height, float depth,
                   float distance_m, float horizon, float rolling, float sparkle) {
    float same_level = 1. - smoothstep(.12, .76, abs(height-leaf_water_height));
    float amount = quay_weight * same_level * (1. - smoothstep(250., 395., distance_m));
    float close = 1. - smoothstep(8., 63., distance_m);
    vec2 ripples = vec2(.016 * (rolling-.5) + .012 * close * (sparkle-.5),
        (.049 + .026 * horizon) * (rolling-.5) + .032 * close * (sparkle-.5));
    // Capillary waves in world space. Broad swells alone are almost
    // constant across the reflection of a 3 m skiff seen from its side.
    vec2 small = vec2(dot(p.xz,vec2(1.92,-.38)),dot(p.xz,vec2(2.46,14.5)));
    float crest = texture(pigment,(small+vec2(.34,1.48)*clock_s)/512.).r-.5;
    float crosswind = texture(pigment,(small.yx*vec2(1.65,1.86)-vec2(1.92,.24)*clock_s)/512.).r-.5;
    float broken = crest*.76 + crosswind*.42;
    ripples += close * vec2(.010*broken, .021*broken);
    // Calm sea-level moorings. Keep the broken river reflection upstream.
    float sea_level=1.-smoothstep(.03,.30,abs(height));
    ripples*=mix(1.,.68,sea_level);
    vec2 uv_picture = vec2(screen.x, 1.-screen.y) + ripples;
    vec4 picture = texture(quay_picture, uv_picture);
    vec2 edge = min(uv_picture, 1.-uv_picture);
    float alpha = amount * smoothstep(.0,.018,min(edge.x,edge.y)) * picture.a
        * (.49+.29*horizon+.091*sea_level) * (1.-.7*quay_rain) * smoothstep(.025,.76,depth);
    alpha *= 1. - .24*close*smoothstep(.12,.34,broken);
    // The transparent viewport stores premultiplied colour. Its lighting
    // is linear-tonemapped once, independent of the main camera's grade.
    return mix(sea, picture.rgb * (1.04/max(picture.a,.01)), alpha);
}
