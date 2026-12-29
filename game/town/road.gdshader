shader_type spatial;
uniform bool graded=false;
render_mode cull_disabled,diffuse_lambert_wrap;
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
#include "res://kit/thunder/wet.gdshaderinc"
uniform int mode;
uniform bool wet_stone = false;
varying vec3 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}

// Keep the coast's coloured blocks legible at walking distance. Fade the
// small joints to flat colour on the harbour skyline and at grazing angles.
vec3 coastal_blocks(vec3 base, vec2 world, int kind) {
 vec2 size = vec2(.4,.3);
 vec2 uv = world;
 float radius = .013;
 float seam = .006;
 vec3 joint = vec3(.88,.86,.82);
 if(kind==11){size=vec2(.30,.26);seam=.009;}else if(kind==5){
  uv = mat2(vec2(.838,-.546),vec2(.546,.838))*world;
 }else if(kind==6 || kind==7){
  size = kind==6 ? vec2(.34,.30) : vec2(.40,.34);
  uv = mat2(vec2(.922,.387),vec2(-.387,.922))*world;
  radius = .076;
  seam = .008;
  joint = vec3(.78);
 }else if(kind==8){
  size = vec2(.9,.45);
  uv = world.yx;
  joint = vec3(.81,.83,.82);
 }else{
  size = vec2(2.1,.24);
  radius = .004;
  seam = .005;
  joint = vec3(.72,.68,.64);
 }
 float aa = max(.001,length(fwidth(uv))*.38);
 float row = floor(uv.y/size.y);
 float shift = kind==9 ? mod(row,3.)/3. : mod(row,2.)*.5;
 vec2 cell = uv/size+vec2(shift,0.);
 vec2 id = mod(floor(cell),257.);
 float tone = fract(dot(id,vec2(.353,.729))+.029*id.x*id.y);
 vec2 delta = (abs(fract(cell)-.5)-.5)*size+radius;
 float edge = length(max(delta,vec2(0.)))+min(max(delta.x,delta.y),0.)-radius;
 float visible = 1.-smoothstep(.014,.088,aa);
 float mortar = smoothstep(-seam-aa,-seam+aa,edge);
 vec3 tile = base*(.943+floor(tone*4.)*.034);
 if(kind==5 && tone>.93) tile = vec3(.812,.878,.886);
 return mix(base,mix(tile,base*joint,mortar),visible);
}

void fragment(){
 vec2 uv=mat2(vec2(.82,.572),vec2(-.572,.82))*p.xz;
 vec3 color=COLOR.rgb;
 if(mode==10){
  float wind=texture(grain,uv/217.).r;
  float dirt=texture(grain,uv/29.).r;
  color*=.95+.09*smoothstep(.29,.68,wind)+.064*(dirt-.48);
  color+=vec3(.047,.028,-.013)*(wind-.5);
 }else if(mode>=5){
  color=coastal_blocks(color,p.xz,mode);
 }else{
 float fleck=texture(grain,uv/13.).r-.5;
 color*=.981+.078*(texture(grain,uv/460.).r-.5)+.116*fleck;
 if(mode>0){
  float h=mode==3?.4:(mode==4?.11:.3);
  vec2 t=uv/h;
  if(mode==2){
   vec2 g=floor(t);
   if(mod(g.x+g.y,4.)>=2.) t=vec2(-t.y,t.x);
   t.x-=floor(t.y+4.)*-1.;
  }else{ t.x+=mod(floor(t.y),2.); }
  t.x*=.5;
  vec2 edge=abs(fract(t)-.5);
  float j=max((edge.x-.5)*2.,edge.y-.5);
  float atten=1.-smoothstep(7.,44.,distance(CAMERA_POSITION_WORLD,p));
  float joint=smoothstep(-.032,-.002,j);
  float band=texture(grain,floor(t)*.067).r-.5;
  if(graded){
   vec2 id=floor(t);float k=fract(sin(dot(mod(id,193.),vec2(12.98,78.23)))*4375.5);
   color*=vec3(1.0,.955,.875);
   color*=1.+(.17*(k-.5)+.13*band)*mix(.35,1.,atten)-.34*joint*atten;
   color=mix(color,color*vec3(1.05,.93,.82),step(.80,k)*.6);
   color=mix(color,color*vec3(.86,.92,1.02),step(k,.14)*.5);
   color*=1.-.13*smoothstep(.52,.66,texture(grain,uv/61.).r);
  }else color*=1.+.135*band-.247*joint*atten;
 }
 }
 if(graded && mode==0)color*=vec3(.80,.79,.80);
 ALBEDO=pow(max(color,vec3(.001)),vec3(2.13));
 ROUGHNESS=.944;
 if(storm_amount>0. || storm_wet>0.)storm_finish(p,vec3(0.,1.,0.),normalize(CAMERA_POSITION_WORLD-p),
    false,texture(grain,p.xz/54.).r,ALBEDO,ROUGHNESS);
 if(wet_stone){
  float damp=smoothstep(.21,.67,texture(grain,uv/21.).r);
  ALBEDO*=mix(.93,.66,damp);
  ROUGHNESS=mix(.51,.22,damp);
 }
}
