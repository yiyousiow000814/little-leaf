shader_type spatial;
// 草根的颜色就是脚下地面的颜色，往上才变亮，所以草和地接得起来。
render_mode cull_disabled,fog_disabled,ambient_light_disabled,specular_disabled;
uniform float wind=0.;
uniform float reach=60.;
varying vec3 leaf_c;varying float up;varying float far;
#include "res://terrain/worldlight.gdshaderinc"
void vertex(){
 up=UV.y;vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;vec3 root=MODEL_MATRIX[3].xyz;
 far=distance(root,CAMERA_POSITION_WORLD);
 float keep=1.-smoothstep(reach*.72,reach,far+4.*fract(root.x*7.3+root.z*3.1));
 float s=sin(wind*1.7+root.x*.31+root.z*.23)+.5*sin(wind*3.1+root.x*.9);
 VERTEX.y*=keep;VERTEX.x+=s*.055*up*up*VERTEX.y;
 vec3 low=COLOR.rgb*vec3(.66,.78,.70),high=min(COLOR.rgb*vec3(1.13,1.10,1.0),vec3(1.));
 leaf_c=UV.x>.5?INSTANCE_CUSTOM.rgb:mix(low,high,smoothstep(.0,1.,up));
}
void fragment(){
 vec3 c=leaf_c;
 vec3 v=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
 v=world_air(v,far);
 float direct=.62*(1.-smoothstep(160.,250.,far));
 EMISSION=v*(1.-direct);ALBEDO=v*direct;
}
void light(){if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*(world_density<0.?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));}
