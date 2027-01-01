shader_type spatial;
#include "res://terrain/tunnels/light.gdshaderinc"
varying vec3 site;
void vertex(){
    site=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    ALBEDO=COLOR.rgb;
    ROUGHNESS=.84;
    EMISSION=vec3(0.);
    illuminate(CAMERA_POSITION_WORLD,site,COLOR.rgb*.56,ALBEDO,EMISSION);
}
