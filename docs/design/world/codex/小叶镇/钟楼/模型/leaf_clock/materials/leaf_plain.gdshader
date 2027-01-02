shader_type spatial;
render_mode cull_disabled,specular_disabled,ambient_light_disabled,skip_vertex_transform;
#include "res://leaf_clock/materials/day_night.gdshaderinc"
// 只在没有游戏的 look/grove.gd 时用（单独打开这个场景）。进了游戏，用游戏的树叶材质，颜色和季节跟旁边的树一样。
uniform sampler2D leaf:filter_linear_mipmap;
varying vec3 wn;varying vec4 tint;
void vertex(){
 vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;vec3 c=(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;
 float sw=CUSTOM0.w+.05*sin(TIME*1.3+wp.x*.7+wp.z*.5);c.xy+=mat2(vec2(cos(sw),sin(sw)),vec2(-sin(sw),cos(sw)))*CUSTOM0.xy;VERTEX=c;
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);tint=COLOR;NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
}
void fragment(){
 vec4 t=texture(leaf,UV);if(t.a<.42)discard;
 vec3 c=tint.rgb*(.86+.2*t.r);vec3 A,B;mai_pair(c*255.,c*vec3(150.,172.,178.)*mix(.72,1.05,tint.a),c*vec3(70.,92.,140.),1.,A,B);
 ALBEDO=A;EMISSION=B;ROUGHNESS=1.;NORMAL=normalize((VIEW_MATRIX*vec4(normalize(wn),0.)).xyz);
}
void light(){DIFFUSE_LIGHT+=smoothstep(-.1,.45,dot(NORMAL,LIGHT))*ATTENUATION*LIGHT_COLOR/PI;}
