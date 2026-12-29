shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
uniform float clock_s;
uniform float aerial;
#include "res://terrain/worldlight.gdshaderinc"
uniform sampler2D pigment : filter_linear_mipmap, repeat_enable;
#include "res://terrain/valley_light.gdshaderinc"
varying vec3 p;
varying vec3 rounded;
varying vec3 stone_local;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 rounded=vec3(0.);
 stone_local=VERTEX;
 if(INSTANCE_CUSTOM.w<0.){
  rounded=normalize(MODEL_NORMAL_MATRIX*(VERTEX*vec3(1.,2.9,1.72)));
 }else{
  float t=clock_s*1.77+p.x*.426+p.z*.237+INSTANCE_CUSTOM.w;
  vec2 wind=vec2(.048,.019)*COLOR.a*(sin(t)+.45*sin(t*1.74));
  p.xz+=wind;
  VERTEX=(inverse(MODEL_MATRIX)*vec4(p,1.)).xyz;
 }
 COLOR.rgb*=INSTANCE_CUSTOM.rgb;
}
void fragment(){
 vec3 n=normalize(cross(dFdy(p),dFdx(p)));
 if(dot(n,CAMERA_POSITION_WORLD-p)<0.)n=-n;
 bool pebble=dot(rounded,rounded)>.05;
 if(pebble)n=normalize(mix(n,normalize(rounded),.52));
 float leaf=smoothstep(.0,.16,COLOR.a);
 float sky=open_sky(p);
 float sun=max(0.,dot(n,canyon_sun));
 float grain=texture(pigment,(p.xz+vec2(.27,-.63)*p.y)*13./512.).r;
 vec3 c=COLOR.rgb*(1.+(pebble?.018:.125)*(grain-.5));
 c*=mix(vec3(.59,.634,.744),vec3(1.08,1.05,.963),sky);
 c*=pebble?.797+.237*smoothstep(.18,.6,sun):mix(.808+.274*sun,.974+.07*sun,leaf);
 if(pebble){
  // Block in one warm top plane, a darker foot and a broken mineral band.
  float y=stone_local.y+.066*stone_local.x-.048*stone_local.z;
  float band=smoothstep(.115,.149,y+.035*sin(stone_local.z*12.));
  float crown=smoothstep(.185,.222,y+.043*stone_local.x);
  c*=.79+.106*band+.09*crown+.065*smoothstep(.04,.17,y);
  c+=vec3(.052,.046,.04)*smoothstep(.66,.91,sun)*sky;
 }
 float haze=(1.-exp(-max(0.,distance(p,CAMERA_POSITION_WORLD)-100.)*.000152))*(1.-aerial);
 if(world_density<0.)c=mix(c,vec3(.589,.81,.896),haze);
 ALBEDO=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
 ALBEDO=world_air(ALBEDO,distance(p,CAMERA_POSITION_WORLD));
}
