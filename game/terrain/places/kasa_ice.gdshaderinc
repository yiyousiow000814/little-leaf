// Grounded, broken plates only within reach of a snowy bank.
// Using the water surface itself keeps the cracks fixed on a sloped river.
vec3 kasa_ice(vec3 water,vec2 st,float distance0,float mottling,float detail){
 vec2 r=vec2(2.96,0.);
 float bank=max(max(kasa_sample(st+r).g,kasa_sample(st-r).g),
                max(kasa_sample(st+r.yx).g,kasa_sample(st-r.yx).g));
 if(bank<.075)return water;
 vec2 at=mat2(vec2(.92,.38),vec2(-.38,.92))*(st-vec2(21900.,6315.))*vec2(3.04,4.13);
 vec2 cell=floor(at);
 float near0=8.,next0=8.,tone=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
  vec2 id=cell+vec2(float(i),float(j));
  vec3 h=fract(id.xyx*vec3(.1031,.103,.0973));
  h+=dot(h,h.yzx+33.33);
  vec2 seeds=fract((h.xx+h.yz)*h.zy);
  vec2 delta=id+.19+.62*seeds-at;
  float d=dot(delta,delta);
  if(d<near0){next0=near0;near0=d;tone=seeds.y;}
  else next0=min(d,next0);
 }
 float width=.067+.004*distance0;
 float gap=sqrt(next0)-sqrt(near0);
 float cover=smoothstep(.11,.64,bank)*smoothstep(.49,.71,tone+.4*(detail-.5)+.3*(mottling-.5));
 float rim=1.-smoothstep(.07,.21,gap);
 cover*=1.-smoothstep(.34,.55,near0);
 vec3 glass=mix(vec3(.45,.70,.81),vec3(.86,.945,.985),.12*tone+rim*.8);
 if(OUTPUT_IS_SRGB)glass=pow(glass,vec3(.4545));
 return mix(water,world_air(glass,distance0),.63*cover*smoothstep(.015,.015+width,gap)*(1.-smoothstep(14.,49.,distance0)));
}
