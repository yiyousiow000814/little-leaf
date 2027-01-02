shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
uniform int mode;
varying vec3 p;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 if(mode==0){
   float lift=pow(.5+.5*sin(TIME*.047),6.);
   VERTEX.y+=19.*lift+6.*sin(.034*p.x+.02*p.z+TIME*.086);
 }else if(mode==3){
   VERTEX.x+=UV.y*(.55+.22*sin(TIME*.64+p.z));
 }
}
void fragment(){
 vec2 uv=p.xz;
 float t=TIME;
 vec3 light=mix(vec3(.22,.25,.44),vec3(.99,.99,1.),daylight);
 light=mix(light,vec3(1.,.62,.49),dusk*.68);
 if(mode==0){
  vec2 q=uv+vec2(1.7,.53)*t;
  float air=texture(grain,q/21800.).r;
  float wisps=texture(grain,(q+vec2(t*1.35,0.))/7500.).r;
  float shape=.74*air+.26*wisps;
  vec3 mist=mix(vec3(.55,.676,.887),vec3(.82,.925,1.),smoothstep(.31,.54,shape));
  mist+=.17*smoothstep(.528,.57,shape);
  ALBEDO=light*mist;
  ALPHA=(.48+.51*smoothstep(.235,.5,shape))*(1.-smoothstep(13040.,13330.,p.x-p.z*.38+110.*air));
 }else if(mode==3){
  float w=UV.y;
  vec2 q=vec2(UV.x*.028+p.z,UV.y*.047-t*.011);
  float drift=texture(grain,q).r;
  float v=abs(UV.x-.5+.125*sin(p.x+t*.5+w*4.)*w);
  ALPHA=.32*(1.-smoothstep(.02,.11+.43*w,v))*(1.-w)*smoothstep(.24,.57,drift);
  ALBEDO=light*vec3(.94,.91,.87);
 }else{
  vec3 view=normalize(CAMERA_POSITION_WORLD-p);
  float fresnel=pow(1.-abs(view.y),2.);
  float speck=texture(grain,uv/80.).r;
  float wash=texture(grain,uv/1760.).r;
  vec3 c=mix(vec3(.36,.685,.79),vec3(.98,.913,.88),wash+speck*.09);
  if(mode==1)c=mix(vec3(.57,.774,.814),vec3(1.,.84,.83),smoothstep(.26,.661,wash));
  c=mix(c,vec3(.79,.912,1.),fresnel);
  c+=.24*pow(max(0.,dot(view,reflect(-sun_dir,vec3(0.,1.,0.)))),12.);
  ALBEDO=light*c;
  ALPHA=.94;
 }
}
