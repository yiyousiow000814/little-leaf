shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode unshaded,cull_disabled;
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
 vec3 hue=mix(vec3(.248,.456,.229),vec3(.625,.73,.297),INSTANCE_CUSTOM.g);
 if(id>.23)hue=mix(vec3(.131,.295,.225),vec3(.326,.525,.297),INSTANCE_CUSTOM.g);
 if(id>.56)hue=mix(vec3(.654,.191,.103),vec3(.956,.611,.192),INSTANCE_CUSTOM.g);
 if(id>.9)hue=mix(vec3(.871,.527,.578),vec3(1.,.863,.814),INSTANCE_CUSTOM.g);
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
 ALBEDO=pow(mix(c,vec3(.589,.81,.896),fog),vec3(2.2));
}
