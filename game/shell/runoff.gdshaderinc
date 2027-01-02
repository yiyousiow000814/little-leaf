// The wet film forms before the hollows fill. Water concentrates at the
// bottom of the camber. Project local descent onto the kerb tangent.
uniform vec4 storm; // rain, wet film, depth, time
uniform vec2 drains[8];

float border(vec2 p){
 return (textureLod(streets,p/vec2(340.,224.),0.).r*255.-128.)/144.;
}
float bed(vec2 p){
 return textureLod(heightmap,(p+vec2(223.5,69.5))/vec2(739.,613.),0.).r;
}
vec4 runoff(vec2 p){
 float edge=border(p);
 vec2 x=vec2(.13,0.),z=x.yx;
 vec2 slope=vec2(bed(p-5.*x)-bed(p+5.*x),bed(p-5.*z)-bed(p+5.*z));
 vec2 tangent=normalize(vec2(border(p+z)-border(p-z),border(p-x)-border(p+x))+vec2(.0001));
 vec2 flow=tangent*dot(tangent,slope);
 float nearest=25.;
 vec2 sink=vec2(0.);
 for(int i=0;i<8;i++){
  vec2 diff=drains[i]-p;
  float d=dot(diff,diff);
  if(d<nearest){sink=diff; nearest=d;}
 }
 flow=mix(flow,normalize(sink+.0001)*.11,1.-smoothstep(.05,4.,nearest));
 float strip=1.-smoothstep(.10,.36,abs(edge-.16));
 strip=max(strip,1.-smoothstep(.09,.4,nearest));
 float speed=smoothstep(.002,.069,length(flow));
 vec2 dir=normalize(flow+vec2(.00001));
 float hollows=.58*n(p*.73)+.29*n(p*2.31)+.13*n(p*6.2)+strip*.17-.1*speed;
 float pool=smoothstep(.78-storm.z*.32,.83-storm.z*.32,hollows)*storm.z;
 float stream=strip*speed*storm.z;
 float t=storm.w;
 vec2 offset=p*9.-dir*fract(t*.18)*21.;
 float v=mix(n(offset),n(offset+dir*21.),smoothstep(.0,1.,fract(t*.18)));
 vec2 ripple=vec2(0.);
 for(int i=0;i<2;i++){
  vec2 uv=p*2.7+float(i)*49.3;
  vec2 cell=floor(uv);
  float phase=fract(t*1.53+n(cell)*18.);
  vec2 delta=fract(uv)-.5+.33*(vec2(n(cell+4.),n(cell+18.))-.5);
  float wave=length(delta)-phase*.32;
  ripple+=normalize(delta+.0001)*sin(74.*wave)*exp(-270.*wave*wave)*(1.-phase);
 }
 return vec4(max(pool,stream*(.73+.27*v)),ripple*storm.x*.124+dir*(v-.5)*stream*.18,stream*smoothstep(.59,.87,v)*(.48+.52*n(p*36.)));
}
