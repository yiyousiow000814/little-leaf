shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://town/relative.gdshaderinc"
uniform float spin;
uniform float roll;
const vec3 mill_axis=vec3(.572790117,.08715574,.81505543);
vec3 turn(vec3 v){
    return v*cos(spin)+cross(mill_axis,v)*sin(spin)+mill_axis*dot(mill_axis,v)*(1.-cos(spin));
}
void vertex(){
 if(roll>0. && COLOR.r>.78 && COLOR.g>.67){
    vec3 axis=normalize(mill_axis);
    vec3 ux=normalize(cross(vec3(0.,1.,0.),axis));
    vec2 q=vec2(dot(VERTEX,ux),VERTEX.y);
    float arm=round((atan(q.y,q.x)-.18)/1.5707963)*1.5707963+.18;
    vec3 side=ux*cos(arm)+vec3(0.,sin(arm),0.);
    float u=dot(VERTEX,side);
    VERTEX+=roll*((.16-.91*u)*side+axis*(.09*sin(u*4.)+.1*u));
 }

    VERTEX=turn(VERTEX);
    NORMAL=turn(NORMAL);
    POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
    ALBEDO=OUTPUT_IS_SRGB?COLOR.rgb:pow(COLOR.rgb,vec3(2.2));
    ROUGHNESS=.9;
}
