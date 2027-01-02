shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform vec4 tint : source_color = vec4(1.0);
uniform bool encoded = false;
varying vec3 stone;

// Work in metres in all three directions so the wash continues across
// risers, mitres and rotated faces. Subtract the centre before interpolation.
uniform vec3 origin;
void vertex() {
    stone = mat3(MODEL_MATRIX)*VERTEX + (MODEL_MATRIX[3].xyz-origin);
    if (encoded && !OUTPUT_IS_SRGB) {
        COLOR.rgb = pow((COLOR.rgb+.055)/1.055,vec3(2.4));
    }
}

float colour_seed(vec3 v) {
    v=fract(v*vec3(.1031,.103,.0973));
    v+=dot(v,v.zyx+31.32);
    return fract((v.x+v.y)*v.z);
}

float wash(vec3 p, float span) {
    if (span>=1.) return 0.;
    vec3 a=floor(p), w=smoothstep(vec3(0.),vec3(1.),fract(p));
    vec3 b=vec3(1.,0.,0.);
    float low=mix(mix(colour_seed(a),colour_seed(a+b),w.x),
                  mix(colour_seed(a+b.yxz),colour_seed(a+b.xxy),w.x),w.y);
    a+=b.yyx;
    float high=mix(mix(colour_seed(a),colour_seed(a+b),w.x),
                   mix(colour_seed(a+b.yxz),colour_seed(a+b.xxy),w.x),w.y);
    return (mix(low,high,w.z)-.5)*(1.-smoothstep(.35,1.,span));
}

void fragment() {
    float footprint=length(fwidth(stone));
    float stain=wash(stone*vec3(1.13,2.3,1.13),footprint*2.3);
    float sediment=wash(stone*vec3(4.,13.,4.)+3.*stain,footprint*13.);
    float grit=wash(stone*51.,footprint*51.);
    float fleck=.10*sediment+.068*grit;
    ALBEDO=COLOR.rgb*tint.rgb*(1.+fleck+stain*vec3(.12,.15,.19));
    ROUGHNESS=.91+fleck;
}
