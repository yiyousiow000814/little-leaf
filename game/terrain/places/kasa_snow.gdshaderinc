// R = settled height in 5 mm units. G = coverage on the same half-metre grid.
// Only the terrain itself rises. No second depth surface at the feather edge.
uniform sampler2D kasa_snow : filter_linear,repeat_disable,hint_default_black;
vec2 kasa_sample(vec2 p0){
 vec2 uv0=(p0-vec2(21384.,5820.))*2.+.5;
 if(any(lessThan(uv0,vec2(0.)))||any(greaterThan(uv0,vec2(2065.,1981.))))return vec2(0.);
 return textureLod(kasa_snow,uv0/vec2(2065.,1981.),0.).rg;
}
vec3 kasa_finish(vec3 base,vec2 position0,vec3 illum,vec3 normal0,float cloud,float fine,float detail){
 vec2 mask=kasa_sample(position0);
 vec2 rim=max(vec2(0.),abs(position0-vec2(21900.,6315.))-vec2(366.,345.));
 float local=1.-smoothstep(0.,150.,length(rim));
 if(local<=0.)return base;
 float thick=mask.r*1.275;
 float grain=.6*detail+.4*fine;
 float cover=smoothstep(.01,.93,mask.g+.14*(grain-.5)*(1.-mask.g));
 float pressed=1.-smoothstep(.04,.23,thick);
 float south=clamp(.5+1.9*normal0.z,0.,1.);
 vec3 clay=mix(vec3(.43,.37,.34),vec3(.65,.565,.49),.4*cloud+.6*grain);
 if(cover<1.){
  // Mottling in thawed soil, tied to world space and the original river bank.
  vec2 metres=position0-vec2(21900.,6315.);
  float sand=wash(metres*1.54), fleck=n(metres*8.);
  clay*=.78+.31*sand+.11*fleck;
  cover=smoothstep(.0,1.,cover+(sand-.5)*.4*min(1.,5.*cover));
 }
 vec3 winter=mix(vec3(.747,.803,.889),vec3(.91,.928,.963),.30*south+.38*cloud+.32*grain);
 winter=mix(winter,vec3(.743,.775,.826),pressed*.72);
 winter*=.969+.062*grain;
 // Keep a blue-grey shoulder in the skylight instead of clipping the slope
 // to flat white. Do not re-light the dry strip as summer grass.
 vec3 cold=winter*illum;
 float hi=max(max(cold.x,cold.y),cold.z);
 float excess=max(0.,hi-.75);
 cold*=min(1.,(.75+excess/(1.+3.*excess))/max(.01,hi));
 return mix(mix(base,clay*illum,local),cold,cover);
}
