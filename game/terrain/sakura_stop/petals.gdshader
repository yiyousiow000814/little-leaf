shader_type spatial;
render_mode cull_disabled,specular_disabled,ambient_light_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 樱花瓣。fall=0 落在地上不动；fall=1 慢慢飘下来，飘到底再从上面来，不用每帧在脚本里算。
// INSTANCE_CUSTOM：x 起点 0..1，y 落得多快 0..1，z 打转的方向，w 这一片能飘多高（米）
uniform float fall=0.;
uniform float reach=16.;                 // 多少米以外没有花瓣，petals.gd 跟着画质设置传
uniform vec3 wind=vec3(.34,0.,.20); // 米每秒
uniform vec4 gust=vec4(0.);         // 车经过：x 车头在车站里的位置，y 车尾，z 力度 0..1
varying vec3 wn;
mat3 turn(vec3 a){
 vec3 s=sin(a),c=cos(a);
 return mat3(vec3(c.y*c.z,c.y*s.z,-s.y),vec3(s.x*s.y*c.z-c.x*s.z,s.x*s.y*s.z+c.x*c.z,s.x*c.y),vec3(c.x*s.y*c.z+s.x*s.z,c.x*s.y*s.z-s.x*c.z,c.x*c.y));
}
void vertex(){
 vec3 n=NORMAL;
 float small=1.-smoothstep(reach*.72,reach,distance(MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD));
 if(fall>.5){
  float high=INSTANCE_CUSTOM.w,speed=mix(.28,.52,INSTANCE_CUSTOM.y);
  float age=fract(INSTANCE_CUSTOM.x+TIME*speed/high);       // 0 在最上面，1 落地
  float t=TIME+INSTANCE_CUSTOM.x*61.;
  float side=INSTANCE_CUSTOM.z*2.-1.;
  mat3 r=turn(vec3(t*1.3*side+INSTANCE_CUSTOM.y*6.,t*.7,sin(t*1.9)*.9));
  float there=smoothstep(0.,.06,age)*(1.-smoothstep(.95,1.,age));
  VERTEX=r*VERTEX*there*small;n=r*n;
  vec3 drift=wind*(age-.5)*high/speed*.55;
  VERTEX+=vec3(sin(t*1.1)*.22,high*(1.-age),cos(t*.83+side)*.20)+drift;
 }else{
  VERTEX*=small;
 if(gust.z>0.){
  float x=MODEL_MATRIX[3].x;
  float near=smoothstep(6.,0.,max(gust.y-x,x-gust.x))*gust.z*(1.-INSTANCE_CUSTOM.w);
  float t=TIME*7.+INSTANCE_CUSTOM.x*40.;
  VERTEX+=vec3(sin(t)*.10,abs(sin(t*.7))*.32,cos(t*.9)*.12)*near;
 }
 }
 wn=normalize(MODEL_NORMAL_MATRIX*n);NORMAL=n;
}
void fragment(){
 vec3 e,b,a=hex_lin(COLOR.rgb);
 float up=.5+.5*(FRONT_FACING?wn.y:-wn.y);
 anime(a,mix(vec3(.88,.86,.98),vec3(.94,.92,1.),up),e,b); // 花瓣薄，会透光，所以暗面比石头亮
 EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(b,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,1.);}
