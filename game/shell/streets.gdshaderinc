// Metre-anchored signed distances. Keep paint, brick and footway separate at all mip levels.

uniform sampler2D streets:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D signs:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D stone_map:filter_linear_mipmap,repeat_enable;
vec3 coursed(vec2 q,vec2 dims,vec3 base,float pitch,float wear){
 vec2 xy=q/dims;
 float mask=1.-smoothstep(.14,.67,max(fwidth(xy.x),fwidth(xy.y)));
 xy.x+=.5*mod(floor(xy.y),2.);
 vec2 gap=(.5-abs(fract(xy)-.5))*dims;
 float seed=n(floor(xy)*5.+.5);
 float d=min(gap.x,gap.y)+.007*(wear-.5);
 float edge=1.-smoothstep(.002,pitch,d);
 float roundness=1.-smoothstep(.002,.035,d);
 float lip=(fract(xy.x)<.5?1.:-1.)*(gap.x<gap.y?1.:0.)+(fract(xy.y)<.5?-1.:1.)*(gap.y<gap.x?1.:0.);
 return base*(1.+mask*(.116*(seed-.5)-edge*.224+lip*.073*roundness));
}
float mineral(vec2 u){
 vec4 chalk=texture(stone_map,u/4.17);
 vec4 pore=texture(stone_map,vec2(.6*u.x-.8*u.y,.8*u.x+.6*u.y)/1.53);
 return (chalk.g-.5)*.188+(pore.r-.5)*.103+(pore.g-.5)*.112;
}
vec3 slab_color(vec2 u,float grit){
 vec2 a=mat2(vec2(.976,.218),vec2(-.218,.976))*(u-vec2(5680.,15780.));
 return coursed(a,vec2(.82,.505),vec3(.882,.806,.683),.017,grit)*(1.+.63*mineral(u));
}
vec3 natural_soil(vec2 u,vec3 base,float site,float moss){
 float path=smoothstep(.10,.43,site);
 float aggregate=mineral(u);
 vec3 dust=mix(vec3(.747,.61,.43),vec3(.946,.832,.64),moss)*(1.+.7*aggregate);
 return mix(base,dust,path);
}
vec3 paving(vec2 u,vec3 base,float site,float dist,float grit,float moss){
 vec2 q=u-vec2(5680.,15780.);
 vec2 map=q/vec2(340.,224.);
 vec4 edge=(texture(streets,map)*255.-128.)/144.;
 float px=clamp(.65*max(length(dFdx(q)),length(dFdy(q))),.016,.34);
 float aggregate=mineral(u);
 vec3 c=natural_soil(u,base,site,moss);
 vec2 along=mat2(vec2(.976,.218),vec2(-.218,.976))*q;
 vec3 slabs=slab_color(u,grit);
 float walk=smoothstep(-px,px,edge.g);
 float trim=1.-smoothstep(.132-px,.132+px,abs(edge.g));
 c=mix(c,mix(slabs,vec3(.795,.732,.614)*(1.+.35*aggregate),trim),walk_surface?1.:walk);
 float fade=1.-smoothstep(18.,78.,dist);
 float curb=edge.r;
 float line=1.-smoothstep(.063,.081+px,abs(curb+.092));
 float road=smoothstep(-px,px,curb);
 float black=smoothstep(-px,px,edge.b);
 float inside=max(curb,0.);
 float verge=(1.-smoothstep(.1,.77,inside));
 float rut=smoothstep(.21,.51,inside)*(1.-smoothstep(.77,1.23,inside));
 vec3 macadam=vec3(.829,.807,.743)*(1.+.024*(grit-.5));
 macadam*=1.+aggregate*.115+(n(u*59.)-.5)*.052-.021*rut+.019*verge;
 vec3 sett=coursed(along,vec2(.354,.211),vec3(.687,.604,.497),.015,grit)*(1.+.7*aggregate);
 vec3 channel=vec3(.54,.522,.469)*(1.+.7*aggregate);
 float gully=(1.-smoothstep(.11-px,.17+px,inside));
 vec3 bed=mix(sett,macadam,black);
 float lip=abs(edge.b);
 float threshold=(1.-smoothstep(.094-px,.094+px,lip))*smoothstep(.06,.21,inside);
 vec3 sill=vec3(.707,.643,.538)*(1.+aggregate*.56+.093*(1.-smoothstep(.058,.083,lip)));
 bed=mix(bed,sill,threshold);

 float code=textureLod(signs,(floor(map*vec2(4080.,2688.))+.5)/vec2(4080.,2688.),0.).g;
 float drop=max(smoothstep(.552,.71,textureLod(signs,map,1.).g),step(.93,code));
 bed=mix(bed,channel,gully*.66*(1.-drop));
 // Keep the earlier unmeshed lots independent of the public slabs.
 float yard=(textureLod(signs,map,0.).r*255.-128.)/144.;
 if(raised && yard_id>=0 && yard_id<6 && yard>-.31){
  vec4 pore=texture(stone_map,vec2(.6*u.x-.8*u.y,.8*u.x+.6*u.y)/1.53);
  float seam=yard+.091*(pore.g-.5)+.124*(grit-.5);
  float edging=1.-smoothstep(.018,.215,seam);
  float fringe=1.-smoothstep(.0,.33,walk);
  vec3 tone=mix(vec3(.763,.695,.566),vec3(.835,.771,.666),.28+.42*moss+.22*grit);
  vec3 apron=coursed(along.yx,vec2(.403,.207),tone,.017,grit);
  apron*=1.+aggregate*.65-.059*edging;
  vec3 sand=mix(vec3(.61,.545,.362),vec3(.80,.719,.53),moss);
  vec3 verge_color=mix(base,sand,.26*smoothstep(-.093,.145,seam));
  vec3 paving_edge=mix(verge_color,apron,smoothstep(.002,.112,seam));
  c=mix(c,mix(apron,paving_edge,fringe),max(smoothstep(-.08,.012,seam),smoothstep(.605,.71,textureLod(signs,map,0.).g)*walk));
 }
 if(walk_surface && yard>-.19)c=slabs;
 bed*=1.-(1.-drop)*.26*(1.-smoothstep(.01,.19+px,inside));
 c=mix(c,bed,road);
 c=mix(c,coursed(along.yx,vec2(.291,.145),vec3(.794,.507,.38),.012,grit)*(1.+aggregate),smoothstep(-px,px,edge.a));
 if(code>.19 && code<.64 && fade>.01){
  float dots=smoothstep(.12,.34,length(fract(q*14.)-.5));
  float slits=smoothstep(.36,.5,abs(fract(along.y*9.)-.5));
  vec3 iron=mix(vec3(.191,.23,.22),vec3(.377,.393,.36),slits);
  vec3 warning=vec3(.923,.698,.362)*(1.084-.131*dots);
  c=mix(c,code>.38?warning:iron,fade*(1.-drop));
 }
 return c;
}
