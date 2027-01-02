shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
varying vec3 p;
#include "res://kit/breeze.gdshaderinc"
void vertex() {
    p=VERTEX;
    vec3 at=(MODEL_MATRIX*vec4(p,1.)).xyz;
    VERTEX+=breeze_local(.10*COLOR.a*breeze_plant(at,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,.0),MODEL_MATRIX);
}
float hash(vec2 st) {
    vec3 f=fract(vec3(st.xyx)*vec3(.087,.163,.113));
    f+=dot(f,f.yzx+31.);
    return fract((f.x+f.y)*f.z);
}
float grain(vec2 p2) {
    vec2 t=fract(p2);
    vec2 q=floor(p2);
    t=t*t*(3.-2.*t);
    return mix(mix(hash(q),hash(q+vec2(1.,0.)),t.x),mix(hash(q+vec2(0.,1.)),hash(q+1.),t.x),t.y);
}
void fragment() {
    if (dot(NORMAL,VIEW)<0.) NORMAL=-NORMAL;
    vec2 plane=p.xz+vec2(.61,.21)*p.y;
    float patch=grain(plane*1.25);
    float cell=grain(vec2(p.x+p.z*.43+patch*.05,p.y*.067)*17.);
    float fine=grain(vec2(p.x*.42+p.z+cell*.03,p.y*.067)*66.);
    float moss=smoothstep(.62,.89,.56*patch+.31*cell+.13*fine);
    vec3 timber=pow(COLOR.rgb,vec3(2.16))*(.68+.38*patch+.26*cell+.13*fine);
    ALBEDO=mix(timber,vec3(.118,.19,.041),moss*.57);
    ALBEDO*=.7+.3*smoothstep(-.8,.6,NORMAL.x*.6+NORMAL.y);
    EMISSION=ALBEDO*.085;
    ROUGHNESS=.89;
}
