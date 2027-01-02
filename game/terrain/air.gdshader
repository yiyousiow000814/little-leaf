shader_type sky;
uniform sampler2D pigment : filter_linear_mipmap,repeat_enable;
float n(vec2 p){return textureLod(pigment,p/512.,0.).r;}
uniform float evening=0.;
void sky(){
 vec3 r=EYEDIR;
 float t=max(0.,r.y);
 vec3 c=mix(vec3(.647,.834,.912),vec3(.112,.453,.804),pow(t,.57));
 vec2 st=r.xz*1.97/(t+.093);
 float f=n(st)*.52+n(st*2.81)*.26+n(st*5.6)*.14+n(st*14.21)*.08;
 vec3 cloud=mix(vec3(.777,.851,.927),vec3(1.,.997,.927),smoothstep(.539,.765,f));
 c=mix(c,cloud,smoothstep(.506,.598,f)*smoothstep(.0,.086,t));
 c+=vec3(.373,.208,.107)*pow(max(0.,dot(r,vec3(-.806,.454,.405))),9.);
 if(evening>.5){
  float rim=pow(t,.68);
  vec3 dusk=mix(vec3(.993,.742,.487),vec3(.384,.329,.531),smoothstep(.05,.86,rim));
  dusk=mix(dusk,mix(vec3(1.,.825,.559),vec3(.811,.518,.477),rim),smoothstep(.496,.59,f));
  vec3 night=mix(vec3(.396,.41,.599),vec3(.086,.097,.224),rim);
  night+=.076*smoothstep(.54,.672,f);
  c=evening>1.5?dusk:night;
 }
 COLOR=pow(c,vec3(2.2));
}
