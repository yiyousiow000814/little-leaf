shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled,unshaded;
uniform sampler2D ground:filter_linear,repeat_disable;
uniform sampler2D habitat:filter_linear,repeat_disable;
uniform sampler2D banks:filter_linear,repeat_disable;
uniform sampler2D zones:filter_linear,repeat_disable;
uniform sampler2D coast:filter_linear,repeat_disable;
uniform sampler2D shape_map:filter_linear,repeat_disable;
uniform sampler2D minerals:filter_linear_mipmap,repeat_enable;
uniform sampler2D runoff:filter_linear,repeat_disable;
uniform sampler2D grain:filter_nearest,repeat_enable;
uniform float spacing;
uniform float radius;
varying vec3 color;
const vec2 extent=vec2(28008.,17604.);
float bed(vec2 at){return textureLod(ground,at,0.).r;}
#include "res://terrain/surface.gdshaderinc"
void vertex(){
 vec2 eye=CAMERA_POSITION_WORLD.xz;
 vec2 cell=floor(eye/spacing)+INSTANCE_CUSTOM.xy;
 vec2 key=(cell+.5)/512.;
 float jitter=textureLod(grain,key,0.).r;
 float choice=textureLod(grain,key+.31,0.).r;
 float rng=textureLod(grain,key+.779,0.).r;
 vec2 at=(cell+vec2(jitter,choice))*spacing;
 vec2 uv=at/extent;
 float y=bed(uv);
 vec4 place=textureLod(habitat,uv,0.);
 float s=bank_distance(uv);
 float wet=1.-smoothstep(.22,6.27,abs(s));
 float cluster=textureLod(minerals,at/66.,2.).b+.5*textureLod(minerals,at/18.,2.).g;
 float density=clamp((cluster-.45)*1.74+.52*wet,.0,1.);
 float dist=length(CAMERA_POSITION_WORLD-vec3(at.x,y,at.y));
 float k=(1.-smoothstep(.64,1.,dist/(spacing*radius)))*smoothstep(rng-.19,rng+.06,density)*smoothstep(.58,.94,place.a);
 if(y<3.35 || k<.012 || textureLod(zones,uv,0.).a>.01){
  VERTEX=vec3(0.);
  color=vec3(0.);
 }else{
  float a=rng*41.71;
  float light=textureLod(coast,uv,0.).r;
  vec3 stem=VERTEX;
  stem.xz=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*stem.xz;
  stem.xz*=spacing;
  vec2 bend=breeze_plant(vec3(at.x,y,at.y),MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
  stem.xz+=.10*bend*smoothstep(.0,.4,stem.y);
  stem.y*=.58+choice*.93+wet*.56;
  vec3 root=vec3(at.x,y,at.y);
  root.y=shoreline(vec3(at.x,inset_height(root,CAMERA_POSITION_WORLD),at.y))-.08;
  VERTEX=root+stem*k;
  vec3 tip=mix(vec3(.842,.813,.403),vec3(.526,.732,.273),place.g);
  color=mix(vec3(.274,.443,.196),tip,COLOR.r);
  if(COLOR.g>.6 && cluster>.92 && choice>.53)color=rng>.3?vec3(.999,.909,.631):vec3(.979,.697,.211);
  color*=1.02-.37*light-.36*place.r+.17*(jitter-.5);
 }
}
void fragment(){ALBEDO=pow(color,vec3(2.2));}
