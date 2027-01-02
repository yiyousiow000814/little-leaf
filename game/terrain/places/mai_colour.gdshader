shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://town/surface_life.gdshaderinc"
#include "res://look/palette.gdshaderinc"

varying vec3 place;

void vertex(){
    place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
    vec3 n=mat3(INV_VIEW_MATRIX)*(dot(NORMAL,VIEW)<0.?-NORMAL:NORMAL);
    vec3 bent=n;
    vec3 base=COLOR.rgb;
    // Source colours for quarry stone and cut stone in the wheat archive.
    if (distance(base,vec3(179.,169.,148.)/255.)<.004) {
        base=vec3(196.,181.,145.)/255.;
    } else if (distance(base,vec3(188.,176.,151.)/255.)<.004 || distance(base,vec3(220.,210.,184.)/255.)<.004) {
        base=vec3(216.,204.,176.)/255.;
    }
    vec3 pigment=hex_lin(base);
    surface_life(place,n,length(VERTEX),pigment,bent);
    NORMAL=normalize(mat3(VIEW_MATRIX)*bent);
    ALBEDO=out_lin(pigment);
    ROUGHNESS=.89;
}
void light(){
    float gain=LIGHT_IS_DIRECTIONAL ? two_tone(NORMAL,LIGHT) : max(0.,dot(NORMAL,LIGHT));
    DIFFUSE_LIGHT+=gain*ATTENUATION*LIGHT_COLOR/PI;
}
