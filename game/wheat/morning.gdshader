shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform sampler2D noise_map : repeat_enable,filter_linear_mipmap;
uniform sampler2D lots : repeat_disable,filter_linear_mipmap;
uniform int ground_layers=2;
uniform int mode;
uniform vec4 extent;
uniform float glow;
#include "res://wheat/frontage.gdshaderinc"
#include "res://kit/thunder/wet.gdshaderinc"
uniform vec3 mill_axis;
uniform float mill_roll = 0.;
varying float height_above_sill;
varying vec3 pos;
varying vec3 norm;
float mottling(vec2 st){return texture(noise_map,st/512.).r;}
void vertex(){
 if(mill_roll>0. && COLOR.r>.78 && COLOR.g>.67){
    vec3 axis=normalize(mill_axis);
    vec3 ux=normalize(cross(vec3(0.,1.,0.),axis));
    vec2 q=vec2(dot(VERTEX,ux),VERTEX.y);
    float arm=round((atan(q.y,q.x)-.18)/1.5707963)*1.5707963+.18;
    vec3 side=ux*cos(arm)+vec3(0.,sin(arm),0.);
    float u=dot(VERTEX,side);
    VERTEX+=mill_roll*((.16-.91*u)*side+axis*(.09*sin(u*4.)+.1*u));
 }
 height_above_sill=VERTEX.y;
 pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
}
void fragment(){
 vec2 p=pos.xz;
 vec3 n=normalize(norm);
 float dist=distance(CAMERA_POSITION_WORLD,pos);
 float a=mottling(p*.65)+.53*(ground_layers>0?mottling(p*3.):.5)+.23*(ground_layers>1?mottling(p*15.):.5)-.88;
 vec3 c=COLOR.rgb;
 if(mode==0){
  vec2 uv=(p-extent.xy)/extent.zw;
  c=texture(lots,uv).rgb;
  float blades=ground_layers>0?mottling(p*vec2(32.,14.)):.5;
  float straw=smoothstep(.73,.89,c.r)*(1.-smoothstep(.39,.54,c.b));
  c*=.949+.175*a+.088*(blades-.5)+.101*(mottling(p*.134)-.5);
  c+=vec3(.071,.056,.022)*straw*sin((p.x*.858-p.y*.514)*5.1);
 }else if(mode==1||mode==2){
  vec2 uv=mat2(vec2(.844,.536),vec2(-.536,.844))*p;
  uv/=mode==1?vec2(.362,.206):vec2(.652,.468);
  uv.x+=mod(floor(uv.y),2.)*.5;
  vec2 joint=abs(fract(uv)-.5);
  float bevel=max(joint.x,joint.y);
  float seam=smoothstep(.457,.51,bevel)*(1.-smoothstep(8.,33.,dist));
  c*=.957+.121*(mottling(floor(uv)*3.)-.5)+.103*a-.208*seam;
 }else if(mode==3){
  c*=.98+.092*a+.097*((ground_layers>0?mottling(p*28.):.5)-.5);
 }else if(mode==4){
  vec2 uv=p;
  float d=dot(n.xz,n.xz);
  if(d>.02)uv=vec2(dot(normalize(vec2(n.z,-n.x)),p),pos.y);
  c*=.975+.072*(mottling(uv*vec2(3.,14.))-.5)+.121*(mottling(uv*.84)-.5);
  if(abs(n.y)>.15&&abs(n.y)<.96){
   c=shingle_colour(c,vec2(uv.x,height_above_sill),a);
  }
 }else if(mode==5){
  c*=.94+.19*a+.135*(mottling((p+pos.y)*6.)-.5);
  c=mix(c,vec3(.787,.852,.389),.11*max(0.,n.y));
 }
 if(mode==6||mode==7||mode==8||mode==12){
  vec2 uv=vec2(dot(normalize(vec2(n.z,-n.x)+.0001),p),pos.y);
  if(mode==6){
   vec2 stone=uv/vec2(.52,.243);
   stone.x+=floor(stone.y)*.418;
   vec2 joint=abs(fract(stone)-.5);
   c*=.99+.186*(mottling(floor(stone)*8.)-.5)-.19*smoothstep(.423,.501,max(joint.x,joint.y))*(1.-smoothstep(9.,31.,dist));
  }
  if(mode==7)c*=.963+.117*mottling(uv*vec2(70.,6.));
  if(mode==12)c*=.868+.236*mottling(uv*vec2(111.,17.));
  c*=.976+.13*a+.061*mottling(uv*52.);
 }
 if(mode==8)c=wall_wash(c,height_above_sill,a,mottling(p*18.)-.5);
 if(mode==9)c=pane_colour(c,n,normalize(CAMERA_POSITION_WORLD-pos),vec2(p.x,height_above_sill),a,glow);
 if(mode==9||mode==10){
  float room=glow*room_power(pos-MODEL_MATRIX[3].xyz);
  EMISSION=vec3(1.,.55,.185)*room;
  c=mix(c,vec3(.97,.74,.46),min(1.,room));
 }
 if(mode==11){
  c+=.113*(mottling(p*vec2(4.,17.)+TIME*1.8)-.5);
 }
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.13));
 ROUGHNESS=mode==11?.26:.91;
 if(storm_amount>0. || storm_wet>0.)storm_finish(pos,n,normalize(CAMERA_POSITION_WORLD-pos),
    mode==0 || mode==5,mottling(pos.xz*9.),ALBEDO,ROUGHNESS);
}