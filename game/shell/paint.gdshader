shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform sampler2D sun_map : filter_linear,repeat_disable;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform sampler2D lots : filter_linear_mipmap,repeat_disable;
uniform sampler2D heightmap : filter_linear,repeat_disable;
uniform bool ground=false;
uniform bool cobble=false;
uniform float back_edge;
uniform bool walk_surface=false;
uniform int ground_layers=2;
uniform int yard_id=-1;
uniform vec4 driveway;
uniform bool raised=false;
uniform bool traffic_paint=false;
uniform bool verge_fixture=false;
uniform bool leaves=false;
uniform bool tuft=false;
uniform bool house=false;
uniform bool shell_sand=false;
uniform float lantern=0.;
uniform float hanger=0.;
uniform float gust=0.;
uniform float seconds;
varying vec3 pos;
varying vec3 axis;
varying vec2 chart;
void vertex(){
 pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 if(hanger>0.){
  float phase=seconds*3.45+pos.x*1.17+.65*pos.z;
  VERTEX.xz+=vec2(.17*sin(phase),.10*sin(phase*.83))*gust*clamp(hanger-pos.y,0.,1.2);
 }
 if(leaves){
  float phase=seconds*1.88+.44*pos.x+.27*pos.z;
  float pulse=sin(phase)+.46*sin(phase*1.81+.35*pos.z)+.23*sin(seconds*3.71-pos.x*.66);
  if(tuft){
   float bend=pow(max(0.,VERTEX.y),1.65);
   VERTEX.xz+=bend*vec2(.21*pulse,.124*sin(phase));
   VERTEX.y*=1.-smoothstep(55.,80.,distance(pos,CAMERA_POSITION_WORLD));
  }else{
   VERTEX.xz+=vec2(.019,.012)*pulse*(.6+.4*sin(pos.y*1.28));
  }
 }
 chart=(pos.xz-vec2(5457.,15711.))/vec2(738.,612.);
 if(ground && !raised){
  vec2 inv=1./vec2(739.,613.);
  vec2 q=(pos.xz-vec2(5457.,15711.)+.5)*inv;
  VERTEX.y=textureLod(heightmap,q,0.).r;
  pos.y=VERTEX.y;
  vec2 a=vec2(inv.x,0.),b=vec2(0.,inv.y);
  NORMAL=normalize(vec3(textureLod(heightmap,q-a,0.).r-textureLod(heightmap,q+a,0.).r,
              2.,textureLod(heightmap,q-b,0.).r-textureLod(heightmap,q+b,0.).r));
 }
 axis=abs(NORMAL);
}
float n(vec2 q){return texture(grain,q/512.).r;}
#include "res://shell/streets.gdshaderinc"
#include "res://shell/runoff.gdshaderinc"
uniform float twilight;
uniform bool dynamic_sun;
void fragment(){
 vec2 u=pos.xz;
 vec2 p=(axis.y>.67 || yard_id>=6)?u:vec2(axis.x>axis.z?pos.z:pos.x,pos.y);
 float fog=1.-exp(-max(0.,distance(pos,CAMERA_POSITION_WORLD)-40.)*.00113);
 vec3 c=COLOR.rgb;
 float stone=n(p*1.12)*.61+n(p*3.6)*.26+n(p*15.5)*.13;
 if(ground){
  vec3 tile=texture(lots,chart).rgb;
  float broad=n(u*.038)*.47+n(u*.117)*.32+n(u*.411)*.21;
  float sand=1.-smoothstep(1.3,3.35,pos.y+2.8*(broad-.5)+.87*(stone-.5));
  c=mix(vec3(.191,.448,.321),vec3(.768,.825,.365),.36*stone+.64*broad);
  c=mix(c,vec3(.363,.618,.281),tile.g);
  vec3 strand=mix(vec3(.942,.808,.587),vec3(1.,.929,.756),stone);
  strand*=.69+.31*smoothstep(.18,.84,pos.y+.14*(stone-.5));
  c=mix(c,strand,sand);
  float wet=1.-smoothstep(.03,.46,pos.y+.051*(stone-.5));
  c*=mix(vec3(1.),vec3(.815,.867,.901),.67*wet);
  if(pos.y<0.)c=mix(strand,vec3(.109,.354,.327),min(1.,tile.b*1.72+.25*stone));
  float breakup=texture(stone_map,u/15.35).a;
  float coverage=smoothstep(.07,.93,breakup+.68*(broad-.5)+.25*(stone-.5));
  vec3 summer=mix(vec3(.265,.519,.313),vec3(.743,.778,.371),.67*coverage+.33*stone);
  c=mix(c,summer,(1.-sand)*.5);
  float wear=1.-smoothstep(.0,.08,tile.r);
  if(ground_layers>1)c*=1.+wear*(.066*(n(u*12.)-.5)+.082*(n(u*31.)-.5)+.071*(n(u*57.)-.5));
  if(pos.y>.5 && tile.b>.02){
   float chips=ground_layers>0?n(u*71.):.5;
   float halo=smoothstep(.06,.54,tile.b+.25*(stone-.5)+.31*(broad-.5));
   vec3 marl=mix(vec3(.699,.561,.381),vec3(.932,.835,.641),.5*broad+.5*stone);
   c=mix(c,marl+.125*(chips-.5)+.18*smoothstep(.715,.96,chips),halo);
  }
  vec3 turf=c;
  c=paving(u,c,tile.r,distance(pos,CAMERA_POSITION_WORLD),stone,broad);
  if(yard_id>=6){
   vec2 d=u-driveway.xy;
   float side=abs(dot(d,vec2(-driveway.w,driveway.z)));

   float chips=n(u*43.)*.58+.42*n(u*16.);
   // Match the actual cut courses. Outside the bedding use the same grass
   // as the adjacent field, with a narrow, uneven strip of exposed soil.
   float margin=min(1.465-side,dot(d,driveway.zw)-back_edge);
   float soil=margin+.26*(stone-.5)+.101*(chips-.5)+.115*(n(u*5.)-.5);
   float packed=smoothstep(-.097,.032,soil);
   float grit=smoothstep(-.033,.075,margin);
   vec3 earth=mix(vec3(.466,.402,.242),vec3(.699,.638,.42),chips);
   vec3 fines=mix(vec3(.522,.465,.358),vec3(.744,.684,.558),chips);
   // The survey includes both garden lawn and compacted sandy yards.
   // Continue the underlying material through the perimeter skirt.
   NORMAL=mat3(VIEW_MATRIX)*vec3(0.,1.,0.);
   vec3 verge=natural_soil(u,turf,tile.r,broad);
   vec3 joint=mix(mix(verge,earth,packed),fines,grit);
   float throat=(textureLod(streets,(u-vec2(5680.,15780.))/vec2(340.,224.),0.).g*255.-128.)/(-144.);
   c=mix(slab_color(u,stone),joint,smoothstep(-.08,.045,throat));
  }
  float sand_grain=ground_layers>0?n(u*42.1)*.66+.34*n(u*19.1):.48;
  float bands=sin(u.x*3.98+u.y*2.77+stone*6.6+4.*broad);
  c*=.873+.234*stone+.081*(sand_grain-.48)+.019*sand*bands;
  c*=1.-.081*smoothstep(.03,.22,tile.r)*(1.-smoothstep(.41,.64,tile.r));
 }else{
  float grain1=n(p*vec2(2.,25.)+n(p*3.)*.61);
  float lime=house?smoothstep(.69,.82,COLOR.g)*smoothstep(.79,.94,COLOR.r):0.;
  c*=mix(.86+.19*stone+.091*grain1,.963+.074*stone,lime);
  if(!FRONT_FACING)NORMAL=-NORMAL;
  if(leaves){
   vec3 up=(VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz;
   NORMAL=normalize(mix(NORMAL,up,tuft?.94:.55));
  }else if(shell_sand){
   float grit=n(u*64.);
   c=COLOR.rgb*(.88+.23*(stone-.5)+.18*(grit-.5))+.075*smoothstep(.72,.89,grit);
  }else if(cobble){
   c=COLOR.rgb*(.84+.142*(stone-.5)+.107*(n(u*55.)-.5));
  }else{
   float wood=smoothstep(.042,.197,c.r-c.g)*(1.-smoothstep(.59,.97,c.g));
   float vein=n(p*vec2(14.,2.2)+vec2(.54*sin(p.y*3.),0.));
   c*=1.+(1.-lime)*wood*(.23*(vein-.5)+.033*sin(vein*13.));
  }
 }
 vec2 sun_uv=chart+vec2(.658,-.613)*pos.y/vec2(738.,612.);
 float shadow=0.;
 float radius=ground?.65:.58;
 if(!dynamic_sun)for(int j=-1;j<=1;j++){
  for(int i=-1;i<=1;i++){
   float caster=textureLod(sun_map,sun_uv+vec2(float(i),float(j))*radius/vec2(5166.,4284.),0.).r*24.;
   shadow+=smoothstep(.21,.55,caster-pos.y)/9.;
  }
 }
 if(ground){
  float occlusion=textureLod(sun_map,chart,0.).g;
  c*=1.-.257*occlusion;
 }else{
  vec3 face=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
  float sun=dot(face,normalize(vec3(-.658,1.,.613)));
  c*=mix(vec3(.797,.851,.93),vec3(1.11,1.074,.968),smoothstep(-.22,.88,sun));
  if(!leaves && !house && axis.y>.38 && axis.y<.949 && c.g<c.r*1.36){
   vec2 slope=normalize(face.xz);
   vec2 uv=vec2(dot(pos.xz,vec2(slope.y,-slope.x))*2.96,pos.y*3.42);
   uv.x+=.5*mod(floor(uv.y),2.);
   float visible=1.-smoothstep(.16,.77,fwidth(uv.x)+fwidth(uv.y));
   float edge=smoothstep(.39,.49,abs(fract(uv.x)-.5));
   c*=1.+visible*(.117*(n(floor(uv)*4.6)-.5)+.093*cos(uv.x*6.283)-.076*edge);
  }
 }
 c*=mix(vec3(1.),house?vec3(.743,.723,.70):vec3(.62,.691,.773),shadow*(1.-fog)*(.74+.26*smoothstep(37.,66.,distance(pos,CAMERA_POSITION_WORLD))));
 if(leaves){
  float facing=dot(normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz),normalize(vec3(-.658,1.,.613)));
  c*=mix(vec3(.788,.906,.923),vec3(1.091,1.064,.935),smoothstep(.14,.92,facing));
  vec2 twig=vec2(pos.x*.81+pos.z*.58,pos.y*.89+pos.x*.198-pos.z*.327);
  float shapes=smoothstep(.27,.77,n(twig*8.3)+.25*(n(twig*23.)-.5));
  c*=1.+(shapes-.5)*.257+(n(twig*3.)-.5)*.22;
  c+=vec3(.047,.043,.004)*smoothstep(.33,.8,stone);
 }
 if(!verge_fixture && !ground && !leaves && c.r>.89 && c.g>.73 && c.b<.615)c+=vec3(.132,.082,.038);
 if(verge_fixture){
  // Unglazed ochre concrete and cast iron. No lamp tint or lacquer.
  c=COLOR.rgb*(.965+.081*(n(u*25.)-.5)+.046*(n(u*67.)-.5));
  c*=mix(.69,1.,smoothstep(.65,.96,axis.y));
  c*=1.-.10*storm.y-.22*shadow;
 }
 if(traffic_paint){
  float weather=n(u*9.)*.46+n(u*33.)*.35+n(u*64.)*.19;
  float scuff=1.-smoothstep(.169,.313,weather);
  NORMAL=mat3(VIEW_MATRIX)*vec3(0.,1.,0.);
  c=vec3(1.,.976,.87)*mix(.92,1.,smoothstep(.21,.54,weather))*(1.-.17*shadow);
  c=mix(c,vec3(.36,.37,.33),.39*scuff);
  c=mix(c,vec3(.47,.49,.46),.12*(1.-smoothstep(6.,7.,length(u-vec2(5708.55,15909.15)))));
 }
 vec3 color=pow(max(c,vec3(.0)),vec3(2.2));
 ALBEDO=color*(1.-fog);
 ROUGHNESS=.96;
 SPECULAR=0.;
 EMISSION=(color*(verge_fixture?0.:.104)+vec3(.44,.684,.796)*fog)*(1.-.89*twilight);
 if(!ground && !leaves && length(COLOR.rgb*255.-vec3(255.,223.,135.))<5.)EMISSION+=vec3(4.,2.72,.96)*max(twilight,lantern);
 if(storm.y>.001 && (raised || traffic_paint || cobble)){
  vec4 w=raised?runoff(u-vec2(5680.,15780.)):vec4(.16,0.,0.,0.);
  float level=w.x*(walk_surface?.51:1.);
  ALBEDO*=1.-.30*storm.y-.16*level;
  SPECULAR=.39*storm.y+.32*level;
  ROUGHNESS=mix(.96,.62,storm.y)-level*.49;
  NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(w.y,0.,w.z)*level);
  EMISSION+=vec3(.16,.245,.34)*(.64*w.w+.97*level*length(w.yz)*storm.x);
 }
}
