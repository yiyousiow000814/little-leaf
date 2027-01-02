shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode unshaded,cull_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
#include "res://look/autumn.gdshaderinc"
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform vec2 canopy_fade;
varying vec3 tint;
varying vec3 point;
varying float leaf;
void vertex(){
 vec3 seed=MODEL_MATRIX[3].xyz;
 float range=distance(seed,CAMERA_POSITION_WORLD);
 float radius=1.-smoothstep(canopy_fade.x,canopy_fade.y,range);
 float id=INSTANCE_CUSTOM.r;
 leaf=COLOR.r;
 // Legacy terrain has no planting survey. Random IDs must not pick seasons.
 vec3 hue=mix(vec3(.43,.55,.38),vec3(.66,.77,.50),.25*id+.75*INSTANCE_CUSTOM.g);
 vec2 bend=breeze_plant(seed,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,1.);
 VERTEX+=breeze_local(.2*bend*COLOR.g*COLOR.g, MODEL_MATRIX);
 VERTEX*=radius;
 point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 tint=mix(vec3(.351,.237,.164),hue*COLOR.r*(.85+COLOR.g*.44),step(.12,COLOR.r))*(1.-INSTANCE_CUSTOM.b*.41);
}
void fragment(){
 vec3 face=normalize(cross(dFdy(point),dFdx(point)));
 if(dot(face,CAMERA_POSITION_WORLD-point)<0.)face=-face;
 float diffuse=dot(face,vec3(-.806,.454,.405));
 vec2 uv=point.xy+vec2(point.z*.61,point.z*.29);
 float grain1=texture(grain,uv/112.).r;
 float grain2=texture(grain,uv/63.).r;
 vec3 c=tint*(.918+.239*diffuse+.362*(grain1-.5)+.273*(grain2-.5));
 float fog=1.-exp(-max(0.,distance(point,CAMERA_POSITION_WORLD)-100.)*.000285);
 vec3 hazed=mix(c,vec3(.589,.81,.896),fog);
 ALBEDO=leaf>.12 ? far_leaf(hazed) : pow(hazed,vec3(2.2));
}
