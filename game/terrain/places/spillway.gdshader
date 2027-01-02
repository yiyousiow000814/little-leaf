shader_type spatial;
render_mode cull_disabled, specular_disabled, ambient_light_disabled;
uniform float daylight=1.;
uniform float dusk=0.;
uniform float rain=0.;

float hash21(vec2 v) {
    vec3 h=fract(vec3(v.xyx)*vec3(.1031,.11369,.13787));
    h+=dot(h,h.yzx+19.19);
    return fract((h.x+h.y)*h.z);
}
float grain(vec2 p) {
    vec2 g=floor(p);
    vec2 f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash21(g),hash21(g+vec2(1.,0.)),f.x),
               mix(hash21(g+vec2(0.,1.)),hash21(g+1.),f.x),f.y);
}
void fragment() {
    float u=UV.x;
    float t=UV.y;
    float v=sqrt(t+.05);
    float eddy=grain(vec2(9.*u,2.2*v-.78*TIME));
    float x=u+.032*(eddy-.5);
    float strand=grain(vec2(34.*x,3.4*v-1.9*TIME));
    float run=grain(vec2(69.*x,7.8*v-4.35*TIME));
    float fall=smoothstep(.012,.38,t);
    float spray=smoothstep(.76,.995,t+.15*(run-.5)+.19*(eddy-.5));
    vec3 top=vec3(.183,.452,.403);
    vec3 blue=mix(top,vec3(.145,.383,.439),fall);
    float ribbon=smoothstep(.49,.80,.64*strand+.24*run+.12*eddy);
    float foam=clamp(.045+.35*ribbon*fall+.22*smoothstep(.77,.92,run)*fall+.64*spray,0.,1.);
    vec3 tint=mix(blue,vec3(.678,.902,.916),foam);
    tint*=mix(vec3(.066,.11,.22),vec3(1.),daylight)*(1.-.23*rain);
    tint=mix(tint,tint*vec3(1.25,.86,.81),dusk);
    EMISSION=OUTPUT_IS_SRGB?pow(tint,vec3(.4545)):tint;
    ALBEDO=vec3(0.);
}
