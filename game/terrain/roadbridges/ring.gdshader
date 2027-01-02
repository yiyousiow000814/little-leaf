shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://terrain/paving/grain.gdshaderinc"
varying vec2 site;
void vertex() {
    POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
    site=VERTEX.xz;
}
void fragment() {
    vec3 base=COLOR.rgb;
    if(abs(base.r-116./255.)<.001) base=vec3(.473,.494,.508);
    if(base.r>.99) base=vec3(.972,.961,.874);
    base+=pavement_noise(site,1.-smoothstep(12.,68.,length(VERTEX)));
    vec3 n=normalize(cross(dFdy(VERTEX),dFdx(VERTEX)));
    NORMAL=faceforward(n,-VIEW,n);
    ALBEDO=pow(max(base,vec3(.005)),vec3(2.12));
    ROUGHNESS=.93;
}
