shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
varying vec3 blade_color;
void vertex(){
 vec3 position=VERTEX;
 if(COLOR.a>.72 && COLOR.a<.85){
    position.x+=.018*sin(VERTEX.z*2.6+VERTEX.x+TIME*1.75);
 }
 float offset=dot(VERTEX.xz,vec2(.9079,-.4192));
 float z=dot(VERTEX.xz,vec2(.4192,.9079));
 float occlusion=1.-smoothstep(.15,.7,length(vec2(offset-5.9,max(0.,z-4.44))));
 float hay=length((vec2(offset,z)-vec2(6.95,5.97))*vec2(1.24,.91));
 occlusion=max(occlusion,1.-smoothstep(.65,1.14,hay));
 blade_color=pow(max(COLOR.rgb,vec3(0.)),vec3(2.2))*vec3(.89,.95,1.09)*(1.-.36*occlusion);
 POSITION=relative_clip(position,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 // Very thin blades can cover only one MSAA subsample. Never extrapolate
 // tip brightness into a luminous hot pixel at the centre of its neighbours.
 ALBEDO=clamp(blade_color,vec3(.014),vec3(.79));
 NORMAL=(VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz;
 ROUGHNESS=1.;
}
