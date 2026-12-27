// Use a common wet edge on the ground and in the breakers. Colors are sRGB.
float swash(vec2 u){
 return .19+.069*sin(clock_s*1.46+wash(u*.072)*6.)+.077*(n(u*.91)-.5);
}
vec3 tide_ground(vec3 world,vec3 base,vec3 light,vec3 normal,float zone,float beach,float dist){
 vec2 u=world.xz;
 float alt=world.y;
 vec4 flecks=field(twist(u)/5.1);
 vec4 bars=field(twist(u)/46.);
 float granite=smoothstep(.18,.74,zone+(bars.b-.5)*.73+(flecks.r-.5)*.19);
 float wet=1.-smoothstep(.04,.57,alt-swash(u)+(flecks.b-.5)*.15);
 vec3 sand=mix(vec3(.895,.767,.58),vec3(1.,.925,.767),bars.b*.82+.16*flecks.r);
 float ripples=sin(dot(u,vec2(6.,12.)) + 9.*bars.b+2.*flecks.g);
 sand+=.023*(flecks.a-.45)+.009*ripples*(1.-smoothstep(7.,37.,dist));
 sand=mix(sand,vec3(.649,.572,.462)+.073*bars.r,wet*.82);
 vec3 pebble=mix(vec3(.454,.436,.407),vec3(.806,.746,.62),flecks.g);
 sand=mix(sand,pebble,granite*.71);
 float incline=smoothstep(.05,.36,1.-normal.y);
 vec3 rock=mix(base,vec3(.53,.502,.472)*light,.16);
 rock*=1.-.29*wet;
 vec3 c=mix(sand*mix(light,vec3(1.),.38),rock,incline);
 return mix(base,c,beach);
}
vec3 shelf(vec3 base,vec2 u,float depth,float weight,float d,float ray_y,float foam,float shade){
 vec2 swirl=twist(u);
 float spread=field(swirl/82.).b;
 float rock=field(swirl/27.).r;
 float ripple=field(u*vec2(.098,.205)+clock_s*vec2(.009,-.027)).b;
 float shelfwide=1.-smoothstep(3.,21.,depth+3.*(spread-.5));
 float sand=1.-smoothstep(.04,1.95,depth+.2*(ripple-.5));
 float reef=smoothstep(.27,.77,weight+.76*(spread-.5)+.20*(rock-.5))*smoothstep(0.,1.3,depth);
 vec3 lagoon=mix(vec3(.156,.558,.654),vec3(.518,.827,.772),smoothstep(.0,.8,spread)*.46+.47*(1.-smoothstep(1.,9.,depth)));
 lagoon=mix(lagoon,vec3(.794,.851,.696),sand*.88);
 lagoon=mix(lagoon,mix(vec3(.14,.439,.482),vec3(.437,.718,.617),rock),reef*.82);
 float motion=clock_s*1.41+spread*5.;
 float lip=depth+swash(u)*.55+(ripple-.5)*.32;
 float breakwater=smoothstep(.45,.89,weight);
 float white=1.-smoothstep(.06,.29+breakwater*(.9+.91*foam),lip);
 white*=.47+.68*foam;
 float surf=smoothstep(.76,.98,cos(lip*5.1+motion+.76*foam))*
      (1.-smoothstep(.23,2.55,lip))*smoothstep(.32,.62,foam+.16*ripple);
 float shimmer=smoothstep(.698,.854,.54*foam+.46*ripple);
 vec3 c=mix(base,lagoon,shelfwide*.93);
 c=mix(c,vec3(.714,.868,.937),.68*pow(1.-clamp(-ray_y,0.,1.),3.));
 c*=1.-.29*shade;
 c+=.078*(ripple+foam-1.)+.29*shimmer;
 return mix(c,vec3(.974,1.,.979),clamp(.80*white+.61*surf,0.,1.)*(1.-smoothstep(270.,920.,d)));
}
