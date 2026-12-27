// Local Red Rock materials. All coordinates are in metres in the #740 world.
uniform sampler2D canyon_rim : filter_linear, repeat_disable;
uniform sampler2D canyon_map : filter_linear, repeat_disable;
uniform sampler2D canyon_contact : filter_linear, repeat_disable;
#include "res://terrain/valley_light.gdshaderinc"
uniform sampler2D contact_detail : filter_linear_mipmap, repeat_disable;
uniform sampler2D valley : filter_linear, repeat_disable;
vec3 sandstone(float k,float e){
 // Keep the eleven source beds. Pale sediment gives way to iron-rich
 // red sandstone, then a sun-bleached cap.
 vec3 c=vec3(205,169,133);
 c=mix(c,vec3(196,146,116),smoothstep(.02-e,.02+e,k));
 c=mix(c,vec3(187,110,84),smoothstep(.08-e,.08+e,k));
 c=mix(c,vec3(176,80,61),smoothstep(.17-e,.17+e,k));
 c=mix(c,vec3(138,58,46),smoothstep(.28-e,.28+e,k));
 c=mix(c,vec3(154,65,45),smoothstep(.39-e,.39+e,k));
 c=mix(c,vec3(196,100,72),smoothstep(.50-e,.50+e,k));
 c=mix(c,vec3(153,56,45),smoothstep(.60-e,.60+e,k));
 c=mix(c,vec3(180,76,55),smoothstep(.72-e,.72+e,k));
 c=mix(c,vec3(207,96,67),smoothstep(.84-e,.84+e,k));
 return mix(c,vec3(226,144,103),smoothstep(.965-e,.965+e,k))/255.;
}

vec3 gorge(vec3 v,vec3 face,vec3 base,vec4 m,float dist,bool outcrop){
 vec2 u=v.xz;
 vec4 shoulder=textureLod(canyon_rim,(u-vec2(13950.,6240.)+.5)/vec2(1572.,660.),0.);
 float apron=shoulder.g*smoothstep(10.,25.,v.y-m.b*255.);
 if(!outcrop && apron>0.){
  vec2 h=shoulder.ba*2.-1.;
  vec3 shelf=vec3(h.x,sqrt(max(.0001,1.-dot(h,h))),h.y);
  face=normalize(mix(face,shelf,apron));
 }
 float sky=open_sky(v);
 float height=v.y-m.b*255.;
 float wall=smoothstep(.09,.46,1.-face.y);
 if(outcrop)wall=wall_mix<.5?1.:max(wall,smoothstep(6.,17.,height));
 vec3 weights=face*face;
 weights*=weights;
 weights/=max(dot(weights,vec3(1.)),.001);
 vec4 broad=field(twist(u)/173.);
 vec4 detail=field(u/38.);
 vec4 chips=field(twist(u)/6.4);
 float dust=clamp(apron+(detail.b-.5)*.44+(broad.r-.5)*.52+(chips.r-.5)*.28,0.,1.);
 float slab=smoothstep(.16,.91,dust)*smoothstep(.0,.26,apron);
 wall=max(wall,slab);
 vec3 q=v;
 q.y+=1.27*(broad.b-.5)+.16*(detail.b-.5)+.044*(chips.r-.5);
 vec4 joints=project_stone(q/vec3(290.,718.,290.),weights);
 vec4 facets=project_stone(q/vec3(133.,31.,133.),weights);
 vec4 grain=project_stone(q/vec3(22.,6.,22.),weights);
 float bedline=q.y-m.b*255.;
 // Broad beds persist across the cut, including the newly exposed side canyons.
 float band_height=mix(67.,104.,smoothstep(14160.,14540.,u.x));
 float k=bedline/mix(max(48.,m.a*255.),band_height,.78);
 float seam=smoothstep(.64,.94,sin(bedline*1.86+.69*facets.b))*(1.-smoothstep(.3,1.6,fwidth(bedline)));
 float split=1.-smoothstep(.058,.24,joints.g+.061*(grain.b-.5));
 float crack=split*smoothstep(.14,.65,facets.b);
 // A soft termination along the joints avoids dark ruling all the way
 // through the beds. Vary the grain along the face of each ledge.
 float broken=smoothstep(.31,.76,facets.b+.25*(grain.r-.5));
 crack*=.28+.72*broken;
 vec4 lamina=project_stone(q/vec3(107.,15.,107.),weights);
 float parting=(1.-smoothstep(.07,.29,lamina.r))*(.25+.75*broken);
 float fracture=facets.r*.52+joints.r*.41+grain.r*.07;
 vec3 stone=sandstone(k,.008+.62*fwidth(k));
 // Use the long grain for sparse weather stains, fading into pale bedding
 // on protruding faces. Reuse the sampled rock fields at every distance.
 float oxide=smoothstep(.53,.81,joints.b+.27*(facets.g-.5)+.12*(detail.r-.5));
 float chalk=smoothstep(.5,.79,lamina.b+.19*(grain.r-.5));
 float band=smoothstep(.06,.24,k)*(1.-smoothstep(.86,1.06,k));
 stone*=1.+band*(chalk*vec3(.043,.147,.10)-oxide*vec3(.176,.098,.047));
 float lip=smoothstep(.51,.97,face.y);
 stone=mix(stone,vec3(.98,.672,.475),.48*lip);
 stone*=1.02+.31*(fracture-.5)+.17*(grain.b-.5)-.29*crack*(1.-.79*apron*lip)-.045*seam;
 float vertical=1.-smoothstep(.26,.84,abs(face.y));
 float vein=smoothstep(.3,.77,grain.b+.28*(facets.a-.5));
 stone*=1.+vertical*(.15*(lamina.r-.5)-.155*parting+.085*(vein-.5));
 // Broken sediment seams remain visible on the sheltered, lower wall.
 float footing=vertical*(1.-smoothstep(12.,39.,height));
 stone*=1.+footing*(.31*(grain.b-.5)-.09*parting+.18*(detail.b-.5));
 stone*=1.+.091*(chips.a-.5)*lip+.072*vertical*(grain.a-.5);
 stone*=1.-.27*smoothstep(.0,.44,-face.y);
 // The hard cap continues over the break of slope onto the sandy shoulder.
 vec4 flakes=field(twist(u)/298.);
 float fissure=(1.-smoothstep(.015,.14,flakes.g+.08*(detail.b-.5)))*smoothstep(.35,.65,detail.b);
 float worn=apron*lip;
 stone*=1.+worn*(.108*(flakes.g-.5)-.13*fissure-.079+.085*(chips.r-.5));
 stone=mix(stone,vec3(.88,.589,.413),worn*(.21+.24*(1.-slab)));
 vec4 vegetation=textureLod(valley,(u-vec2(13950.,6240.)+.5)/vec2(1572.,660.),0.);
 float gravel=vegetation.g;
 float blades=vegetation.r;
 float floor_weight=1.-smoothstep(5.,18.,height);
 vec3 sand=mix(vec3(.73,.443,.30),vec3(.965,.795,.556),.23+.48*broad.b+.23*detail.b);
 vec4 pebbles=field(twist(u)/5.8);
 vec3 bar=mix(vec3(.704,.534,.397),vec3(.931,.819,.679),chips.b*.72+detail.r*.34);
 bar*=1.+.15*(pebbles.b-.5)-.09*(1.-smoothstep(.02,.16,pebbles.g));
 // Ochre weathering on dry shelves fades into buff alluvium below.
 float weathered=smoothstep(3.,26.,height)*(.45+.38*detail.b);
 sand=mix(sand,vec3(.84,.518,.335),weathered);
 sand=mix(sand,bar,gravel);
 if(layer==4){
  float wet=1.-smoothstep(.0,1.25,water_margin+.48*(chips.r-.5));
  sand*=mix(vec3(1.),vec3(.67,.74,.75),wet);
 }
 sand*=1.+.16*(chips.g-.5)+.14*(detail.r-.5)+.12*(chips.a-.5);
 vec3 tint=mix(sand,stone,wall);
 float grass=smoothstep(.04,1.1,blades+blades*(.46*(detail.b-.5)+.81*(chips.b-.5)+.57*(pebbles.r-.5)));
 grass*=smoothstep(.61,.98,face.y);
 vec3 straw=mix(vec3(.55,.64,.335),vec3(.816,.733,.427),detail.b+.53*(broad.b-.5));
 straw*=1.+.21*(chips.g-.5)+.29*(pebbles.r-.5);
 tint=mix(tint,straw,grass*(.83-.35*wall));
 float rough=mix(.046*chips.g+.019*chips.r,fracture*.61-.051*seam-.09*crack+.083*lamina.r-.073*parting,wall);
 vec3 norm=bump(v,face,rough*(1.-.51*worn)*(1.-smoothstep(130.,800.,dist)));
 float light=max(0.,dot(norm,canyon_sun));
 float direct=sky*smoothstep(-.1,.32,dot(face,canyon_sun))*(.33+.67*light);
 vec3 bounce=tint*vec3(.61,.627,.72)+vec3(.039,.034,.071);
 // Cool the shaded rock slightly without tinting the sand or the wash.
 bounce+=wall*smoothstep(4.,18.,height)*vec3(.003,.009,.008);
 vec3 c=mix(bounce,tint*vec3(1.29,1.23,1.09),direct);
 c*=1.-.10*vertical*(1.-smoothstep(-.48,.38,dot(norm,canyon_sun)));
 c*=.76+.24*smoothstep(.0,10.,height)+.058*face.y;
 c*=1.-.19*smoothstep(.56,.8,joints.a)*smoothstep(.43,.67,facets.r)*wall;
 float contact=textureLod(canyon_contact,(u-vec2(13950.,6240.)+.5)/vec2(1572.,660.),0.).r;
 c*=1.-contact*(outcrop?.16:.46)*(1.-wall);
 if(!outcrop)c*=1.-.24*contact*worn;
 float roots=texture(contact_detail,(u-vec2(13950.,6240.)+.166667)/vec2(1572.,660.)).r;
 if(!outcrop)c*=1.-min(.64,.292*vegetation.b+.46*roots)*(1.-smoothstep(9.,27.,height));
 float rim=smoothstep(.15,.64,k);
 float rimrock=smoothstep(.24,.73,.65*broad.b+.27*detail.r+.21*chips.b);
 float exposed=max(wall,max(floor_weight,rim*(.21+.42*rimrock)));
 return mix(base,c,outcrop?1.:max(m.r*exposed,slab));
}
