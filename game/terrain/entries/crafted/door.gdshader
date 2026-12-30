shader_type spatial;
render_mode cull_disabled;
#include "res://town/relative.gdshaderinc"
// Same channels as the station sawmill texture. The ironwork is separate.
uniform sampler2D wood:filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 wood_tint = vec3(1.);
void vertex(){
    POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
    float board=step(.5,COLOR.a);
    vec3 grain=texture(wood,UV*vec2(.5,2.)).rgb;
    ALBEDO=COLOR.rgb*mix(vec3(1.),wood_tint,board)*(1.+(grain.b-.5)*.55*board);
    ROUGHNESS=mix(.48,.79,board);
    METALLIC=.37*(1.-board);
}
void light(){
    // Diffuse sky bounce in the deep reveal follows the scene sun. Never
    // use a fixed emission floor, so timber still goes dark after sundown.
    vec3 normal=dot(NORMAL,VIEW)<0. ? -NORMAL : NORMAL;
    float n=max(0.,dot(normal,LIGHT));
    float fill=LIGHT_IS_DIRECTIONAL ? .064 : 0.;
    float shade=LIGHT_IS_DIRECTIONAL ? smoothstep(.22,1.,ATTENUATION) : ATTENUATION;
    DIFFUSE_LIGHT+=LIGHT_COLOR*(.86*n*shade+fill)/PI;
    float edge=max(0.,dot(normal,normalize(LIGHT+VIEW)));
    SPECULAR_LIGHT+=LIGHT_COLOR*pow(edge,25.)*.06*shade;
}
