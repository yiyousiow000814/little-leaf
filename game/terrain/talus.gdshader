shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D canyon_map : filter_linear,repeat_disable;
uniform sampler2D shape_map : filter_linear,repeat_disable;
uniform sampler2D ground : filter_linear,repeat_disable;
uniform sampler2D runoff : filter_linear,repeat_disable;
uniform sampler2D coast : filter_linear,repeat_disable;
uniform sampler2D zones : filter_linear,repeat_disable;
uniform sampler2D banks : filter_linear,repeat_disable;
uniform sampler2D minerals : filter_linear_mipmap,repeat_enable;
uniform sampler2D pigment : filter_nearest,repeat_enable;
uniform float span;
uniform float cell;
uniform float radius;
varying vec3 pos;
varying vec3 color;
varying float exposure;
varying float local_height;
const vec2 extent=vec2(28008.,17604.);
float h(vec2 at){return textureLod(ground,at/extent,0.).r;}
float bed(vec2 st){return textureLod(ground,st,0.).r;}
#include "res://terrain/surface.gdshaderinc"
float post(vec2 pt,vec3 eye){
 vec3 world=vec3(pt.x,h(pt),pt.y);
 world.y=inset_height(world,eye);
 return shoreline(world);
}
// The same triangle diagonal and bank curve as the 2 m detail mesh.
float anchor_y(vec2 at,vec3 eye){
 vec2 base=floor((at-3.)*.5)*2.+3.;
 vec2 f=(at-base)*.5;
 float y=post(base+vec2(2,0),eye)*min(f.x,1.-f.y)+post(base+vec2(0,2),eye)*min(f.y,1.-f.x);
 if(f.x+f.y<=1.)return y+(1.-f.x-f.y)*post(base,eye);
 return y+(f.x+f.y-1.)*post(base+2.,eye);
}
void vertex(){
 // Wrap a fixed pool by whole cells outside the fade radius. The seed stays
 // fixed per world cell, including when the camera crosses the grid origin.
 vec2 eye=CAMERA_POSITION_WORLD.xz;
 vec2 index=floor(eye/cell)+INSTANCE_CUSTOM.xy;
 vec2 key=(index+floor(cell*7.)+vec2(.5))/512.;
 vec4 r=vec4(textureLod(pigment,key,0.).r,textureLod(pigment,key+.125,0.).r,
             textureLod(pigment,key+.231,0.).r,textureLod(pigment,key+.42,0.).r);
 vec4 r2=vec4(textureLod(pigment,key+.541,0.).r,textureLod(pigment,key+.638,0.).r,
              textureLod(pigment,key+.755,0.).r,textureLod(pigment,key+.83,0.).r);
 vec2 at=(index+vec2(.5)+(r.xw-.5)*1.15)*cell;
 vec2 uv=at/extent;
 vec4 coast_data=textureLod(coast,uv,0.);
 float inland=(textureLod(banks,uv,0.).r*255.-128.)*.1;
 vec4 zone=textureLod(zones,uv,0.);
 float y=h(at);
 vec3 anchor=vec3(at.x,y,at.y);
 float d=distance(anchor,CAMERA_POSITION_WORLD);
 float window=1.-smoothstep(min(220.,span*.31),min(320.,span*.455),d);
 float side=abs(inland+2.);
 float bank=(1.-smoothstep(1.,5.,side))*smoothstep(-2.,.2,inland+3.);
 vec2 slope=vec2(h(at+vec2(3,0))-h(at-vec2(3,0)),h(at+vec2(0,3))-h(at-vec2(0,3)))/6.;
 float grade=length(slope);
 float ridges=smoothstep(.27,.56,grade)*(1.-smoothstep(.83,1.34,grade));
 float patches=textureLod(minerals,at/219.,0.).b;
 float clusters=smoothstep(.50,.72,patches);
 float density=mix(ridges*(.024+.57*clusters),.31+.65*clusters,bank);
 float size=radius*window*smoothstep(.0,.11,density-r2.g)*(.26+.78*r.z*r.z);
 if(coast_data.g>.001 || zone.a>.4 || y<4. || y>560. || (bank<.02 && grade<.25))size=0.;
 if(zone.r>.4 && grade<.44 && bank<.05)size=0.;
 if(radius>2. && bank>.0)size*=.45;
 // Sheltered sand has only small cobbles. On headlands, detached slabs
 // cluster around a common outcrop. Baked navigable corridors have zero weight.
 float littoral=zone.b;
 if(radius>5.)size=0.;
 if(littoral>.008 && y<16. && y>-9. && (grade<3.4 || radius>5.)){
   float coast_patch=textureLod(minerals,at/92.,0.).r;
   float patch=smoothstep(.36,.69,.53*patches+.47*coast_patch);
   float force=smoothstep(.08,.83,littoral);
   float chance=(.06+.94*patch)*littoral*(radius>5.?.72:1.13);
   float fade=1.-smoothstep(3.,16.,y);
   if(radius>5.){
     chance=max(chance,smoothstep(.1,1.15,grade)*littoral);
     chance*=smoothstep(.20,.72,littoral);
   }
   float strength=smoothstep(.0,.12,chance-r2.g)*fade;
   float range=1.-smoothstep(span*.29,span*.455,d);
   size=radius*(.41+.58*r.z)*range*strength*(.42+.58*force);
   if(y<0. && y+size*1.15<0.)size=0.;
 }
 // The sculpted valley has its own anchored, sunlit scree.
 size*=1.-smoothstep(.0,.68,textureLod(canyon_map,(at-vec2(13950.,6240.)+.5)/vec2(1572.,660.),0.).r);
 if(size<.022){
  VERTEX=vec3(0.);
  pos=vec3(0.);color=vec3(0.);local_height=0.;exposure=0.;
 }else{
  // Sink the underside into the visible bank profile. Keep talus close to the surface.
  y=anchor_y(at,CAMERA_POSITION_WORLD);
  float a=r2.b*19.;
  mat2 rot=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)));
  vec3 v=VERTEX;
  v.xz=rot*(v.xz*vec2(1.28,.84));
  v.y*=.54+.62*r.g;
  if(littoral>.008 && y<16.){
    v.y*=radius>5. ? (.98+smoothstep(.24,1.8,grade)*.71) : 1.28;
    v.xz+=vec2(.22,-.15)*v.y;
  }else{v.y-=dot(slope,v.xz)*.55;}
  vec3 center=vec3(at.x,y-size*.37,at.y);
  pos=center+v*size;
  VERTEX=pos;
  local_height=v.y;
  vec3 cool=mix(vec3(.541,.533,.49),vec3(.751,.728,.677),r.a);
  color=mix(cool,mix(vec3(.531,.29,.18),vec3(.862,.683,.483),r.a),zone.r);
  if(littoral>.008 && y<16.){
    color=mix(vec3(.367,.39,.39),vec3(.729,.686,.597),.31*r.a+.41*v.y+.28);
    color*=.70+.30*smoothstep(.14,.92,pos.y);
    color=mix(color,vec3(.869,.916,.812),.64*(1.-smoothstep(.0,.16,abs(pos.y))));
  }
  color=mix(color,vec3(.918,.939,.978),smoothstep(475.,590.,y)*smoothstep(.1,.6,v.y));
  exposure=(.91+.16*r2.a)*(1.-.26*coast_data.r);
 }
}
void fragment(){
 vec3 normal=normalize(cross(dFdy(pos),dFdx(pos)));
 if(dot(normal,CAMERA_POSITION_WORLD-pos)<0.)normal=-normal;
 float sun=dot(normal,vec3(-.806,.454,.405));
 float light=.849+.27*max(sun,0.)+.103*normal.y;
 vec3 c=color*exposure*light*mix(.79,1.,smoothstep(.02,.58,local_height));
 if(radius>5.){
    vec3 w=normal*normal;
    vec3 u=pos*vec3(.024,.057,.024);
    u.y+=.06*u.x-.11*u.z;
    vec4 grit=texture(minerals,u.zy)*w.x+texture(minerals,u.xz)*w.y+texture(minerals,u.xy)*w.z;
    c=mix(vec3(.36,.39,.423),vec3(.706,.662,.589),grit.b*.56+.24*grit.r+.14*normal.y)*light;
    c*=exposure*(.69+.31*smoothstep(-.04,2.2,pos.y));
    c=mix(c,vec3(.85,.946,.918),.74*(1.-smoothstep(.01,.23,abs(pos.y))));
 }
 float fog=1.-exp(-max(0.,distance(pos,CAMERA_POSITION_WORLD)-100.)*.000152);
 ALBEDO=pow(mix(c,vec3(.589,.81,.896),fog),vec3(2.2));
}
