float catmull(vec4 h, float t){
 float q=h.y+.5*t*((h.z-h.x)+t*((2.*h.x-5.*h.y+4.*h.z-h.w)+t*(3.*(h.y-h.z)+h.w-h.x)));
 return clamp(q,min(h.y,h.z),max(h.y,h.z));
}
// The drawn channel and the 6 m wet mask differ at sharp bends. Keep the
// mask on steep or very narrow channels. Ease only the visible bank profile.
float bank_distance(vec2 at){
 return (textureLod(banks,at,0.).r*255.-128.)*.1;
}
float shoreline(vec3 world){
 vec2 at=world.xz/extent;
 float s=bank_distance(at);
 float amount=1.-smoothstep(3.,10.5,abs(s));
 if(amount<=0.)return world.y;
 vec4 mask=textureLod(coast,at,0.);
 float level=textureLod(runoff,at,0.).r;
 float delta=world.y-level;
 amount*=smoothstep(0.,.10,mask.b)*(1.-smoothstep(2.8,5.4,abs(delta)));
 amount*=1.-smoothstep(.0,.02,mask.g);
 amount*=smoothstep(0.,1.5,level);
 float line=mix((.49-mask.b)*10.,s,.9);
 float relief=abs(bed(at+vec2(6.,0.)/extent)-bed(at-vec2(6.,0.)/extent))
             +abs(bed(at+vec2(0.,6.)/extent)-bed(at-vec2(0.,6.)/extent));
 float rapid=smoothstep(3.,8.,relief)*(1.-textureLod(banks,at,0.).g);
 float wetness=textureLod(zones,at,0.).a;
 line=mix(line,max(.7,line),rapid*smoothstep(.52,.92,wetness));
 float target=clamp(-line*.265,-1.7,1.6);
 if(delta<0. && wetness>.65)target=mix(target,min(delta,target),rapid);
 return world.y+clamp(target-delta,-1.65,1.65)*amount;
}
// Subdivide between original posts. Never move a source sample, a beach,
// a river channel, or a close-up edge adjoining a coarse mesh.
float inset_height(vec3 world,vec3 eye){
 vec2 post_index=(world.xz-3.)/6.;
 vec2 f=fract(post_index);
 if(min(f.x,1.-f.x)+min(f.y,1.-f.y)<.01)return world.y;
 float weight=1.-smoothstep(130.,332.,length(world-eye));
 if(weight<=0.)return world.y;
 vec4 shape=textureLod(shape_map,world.xz/extent,0.);
 weight*=smoothstep(.06,.23,shape.b)*smoothstep(.0,.06,shape.a);
 if(weight<=0.)return world.y;
 vec2 a=(floor(post_index)*6.+3.)/extent;
 vec2 d=6./extent;
 vec4 rows;
 for(int j=0;j<4;j++){
  vec2 b=a+vec2(0.,float(j-1)*d.y);
  vec4 row=vec4(bed(b-vec2(d.x,0)),bed(b),bed(b+vec2(d.x,0)),bed(b+vec2(2.*d.x,0)));
  rows[j]=catmull(row,f.x);
 }
 float rise=catmull(rows,f.y);
 float steep=smoothstep(.65,6.,abs(rows.z-rows.y)+abs(bed(a+d)-bed(a)));
 float rock=textureLod(minerals,world.xz/93.,4.).r-.5;
 float anchored=min(1.,(f.x*(1.-f.x)+f.y*(1.-f.y))*4.);
 return mix(world.y,rise+steep*rock*anchored*1.75,weight);
}
