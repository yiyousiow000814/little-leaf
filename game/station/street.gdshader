shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform int ground_layers=2;
uniform int kind=0;
varying vec3 wp;
varying vec3 wn;
varying vec3 dye;

float hash(vec2 p) {
 vec3 p3=fract(p.xyx*.1031);
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float noise2(vec2 p){
 vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);
}
float wash(vec2 uv){
 return .56*noise2(uv)+.265*noise2(uv*2.53)+.175*noise2(uv*5.8);
}
void vertex() {
 wp=VERTEX; wn=NORMAL;
 dye=OUTPUT_IS_SRGB?COLOR.rgb:pow(max(COLOR.rgb*.9478673+.0521327,vec3(0.)),vec3(2.4));
 if(kind==5 && COLOR.g>COLOR.r && VERTEX.y>0.){
  VERTEX.x+=.042*sin(TIME*1.34+VERTEX.z*.86)*sin(VERTEX.y*.955+VERTEX.x*.52);
  VERTEX.z+=.027*cos(TIME+VERTEX.x*.56+VERTEX.y*.83);
 }
}
void fragment(){
 vec3 color=dye;
 vec3 normal=normalize(wn);
 vec2 plane=abs(normal.y)>.67?wp.xz:(abs(normal.x)>.65?wp.zy:wp.xy);
 float grain=ground_layers>1?noise2(plane*45.):.5;
 float dab=ground_layers>0?wash(plane*1.33):noise2(plane*1.33);
 float shade=1.;
 ROUGHNESS=.86;
 SPECULAR=.21;
 if(kind==1){
  vec2 uv=wp.xz*vec2(1.15,1.71);
  uv.x+=mod(floor(uv.y),2.)*.5;
  vec2 f=abs(fract(uv)-.5);
  float rim=max(f.x,f.y); float fw=max(fwidth(uv.y),.006);
  float line=smoothstep(.48-fw*.55,.49+fw*.55,rim);
  float edge=smoothstep(.441-fw,.478+fw,rim);
  shade=.965+.094*(hash(floor(uv))-.5)+.084*(dab-.5)+.039*(grain-.5);
  shade+=.046*edge-.26*line;
  color*=vec3(.803,.781,.752);
 }else if(kind==2){
  color*=vec3(.82,.887,.94);
  shade=.96+.137*(grain-.5)+.135*(dab-.5);
  shade-=.135*smoothstep(.6,.78,wash(plane*.38));
 }else if(kind==3){
  float t=wash(plane*.409);
  color=mix(vec3(.21,.415,.186),vec3(.617,.706,.249),.25+t*.6);
  shade=.87+.24*dab+.08*grain;
 }else if(kind==4){
  float ripple=wash(plane*vec2(.98,8.31)+TIME*vec2(.45,.34));
  color=mix(vec3(.067,.31,.39),vec3(.316,.785,.734),wash(plane*.14));
  shade=.78+ripple*.46;
  color+=vec3(.34,.42,.386)*smoothstep(.717,.78,ripple);
  ROUGHNESS=.29;
 }else if(kind==5){
  float m=wash(wp.xz*.685+wp.y*.215);
  color*=mix(vec3(.623,.771,.92),vec3(1.28,1.16,.864),m);
  shade=.827+.254*dab+.096*grain;
  shade+=.15*smoothstep(.2,.85,normal.y);
  BACKLIGHT=color*.46;
 }else{
  float ay=abs(normal.y);
  shade=.925+.119*dab+.043*grain;
  if(ay>.43 && ay<.935 && color.r<.825 && (color.b<color.r*.82 || (color.g>color.r && color.b>.073 && color.r<.45))){
   vec2 slope=normalize(normal.xz);
   vec2 uv=vec2(dot(wp.xz,vec2(slope.y,-slope.x))/.49,dot(wp.xz,slope)/.534);
   uv.x+=.5*mod(floor(uv.y),2.);
   vec2 f=fract(uv);
   float edge=abs(f.x-.5);
   float lip=f.y+.087*edge*edge;
   float detail=clamp(1.25-max(fwidth(uv.x),fwidth(uv.y))*3.2,0.,1.);
   float local=.93+.205*(hash(floor(uv))-.5)+.081*f.y+.084*cos((f.x-.34)*6.28);
   local-=.215*smoothstep(.419,.5,edge);
   local+=.113*smoothstep(.875,.945,lip)-.239*smoothstep(.964,1.,lip);
   local-=.172*(1.-smoothstep(0.,.147,f.y));
   shade*=mix(.906,local,detail);
   color*=vec3(.84,.909,1.04);
   color=mix(color,vec3(.363,.191,.124),.045);
  }else if(color.r>color.b*1.65 && color.r<.63 && color.g<.365){
   float fiber=wash(plane*vec2(3.,62.)+dab*.93);
   shade*=.875+.251*fiber;
   ROUGHNESS=.627;
  }else if(color.g>color.r*1.093 && color.b>.059){
   shade*=.91+.17*wash(plane*vec2(7.,22.));
   ROUGHNESS=.50;
  }else if(color.r>.6 && color.g>.44 && color.b<.31){
   shade*=1.04;
   ROUGHNESS=.39;
  }else if(ay<.1 && color.r>.58){
   shade*=.924+.096*wash(plane*.46)+.056*noise2(plane*6.73);
  }
  if(kind==6 && ay>.996 && (INV_VIEW_MATRIX*vec4(NORMAL,0.)).y<0. && color.r>color.g*1.3){
   color=mix(color,vec3(.754,.62,.44),.62);
   shade=.946+.08*dab;
  }else if(kind==6 && ay>.996 && color.g>color.r*1.125 && color.r>.20 && color.b>.235){
   vec2 uv=vec2(wp.x+wp.z,wp.x-wp.z)*1.21;
   vec2 q=abs(fract(uv)-.5);
   float fw=max(.002,max(fwidth(uv.x),fwidth(uv.y)));
   float border=smoothstep(.474-fw*.47,.493+fw*.47,max(q.x,q.y));
   vec3 stone=mix(color*.83,vec3(.89,.771,.571),mod(dot(floor(uv),vec2(1.)),2.));
   stone*=.95+.18*(wash(wp.xz*2.3)-.35);
   color=mix(color*.646,stone,1.-border*.73);
   ROUGHNESS=.41;
  }else if(kind==6 && ay>.996 && color.r>color.g*1.4){
   vec2 uv=wp.xz*vec2(3.67,.48);
   uv.y+=hash(vec2(floor(uv.x),0.));
   vec2 f=abs(fract(uv)-.5);
   vec2 dw=max(fwidth(uv),vec2(.001));
   float cut=max(1.-smoothstep(.009,.028+dw.x,(.5-f.x)),1.-smoothstep(.0004,.006+dw.y,(.5-f.y)));
   float veins=wash(uv*vec2(12.,2.3)+vec2(dab*2.,0.));
   shade*=mix(.93,.914+.144*veins+.14*(hash(floor(uv))-.5)-.32*cut,1.-smoothstep(.075,.34,dw.x));
   ROUGHNESS=.57;
  }
  if(ay<.03 && color.r>.49 && color.g>.32 && color.g>color.b*1.11){
   shade*=.94+.107*wash(plane*1.81)+.081*(noise2(plane*32.)-.5);
  }
  if(dye.r>.94 && dye.g>.486 && dye.b<.23)EMISSION=color*.81;
 }
 float cloud=wash(wp.xz*.088+vec2(-wp.y*.057,wp.y*.104)+TIME*.013);
 float sky=smoothstep(.24,.64,cloud);
 vec3 soft=mix(vec3(.723,.821,.962),vec3(1.08,1.047,.969),sky);
 ALBEDO=color*shade*soft;
}
