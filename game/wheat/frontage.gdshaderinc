// Hand-painted daylight gradients. Work in metres on the moving house.
// Glazing reflects a simplified sky over a cool interior. Let the lamp
// colour replace it after sunset instead of adding a second light source.
vec3 pane_colour(vec3 base,vec3 normal,vec3 eye,vec2 uv,float wash,float night){
 vec3 ray=reflect(-eye,normal);
 float sky=smoothstep(-.31,.53,ray.y+wash*.12);
 float band=dot(ray,vec3(3.4,5.1,2.4))+.14*wash;
 float glare=smoothstep(.71,.86,sin(band))*.18+.19*smoothstep(.96,.995,sin(band+.68));
 float foot=smoothstep(.04,.76,fract(uv.y*.339));
 vec3 shade=mix(base*vec3(.69,.79,.86),base*vec3(.92,1.03,1.14),foot);
 vec3 reflected=mix(vec3(.38,.58,.64),vec3(.88,.95,1.),sky);
 return mix(mix(shade,reflected,.085+.21*sky+glare),base,clamp(night,0.,1.));
}

vec3 shingle_colour(vec3 base,vec2 uv,float fibre){
 vec2 t=uv/vec2(.244,.164);
 float fade=1.-smoothstep(.18,.67,max(fwidth(t.x),fwidth(t.y)));
 t.x+=.5*mod(floor(t.y),2.);
 vec2 cell=fract(t);
 float roll=cos(cell.x*6.283185);
 float lip=smoothstep(.78,.97,cell.y+.035*roll);
 float joint=smoothstep(.44,.51,abs(cell.x-.5));
 float tint=fract(dot(mod(floor(t),127.),vec2(.317,.479)));
 float tile=.062*roll-.165*lip-.106*joint+.078*(tint-.5)+.036*fibre;
 return base*(1.+tile*fade);
}

vec3 wall_wash(vec3 base,float local_y,float wash,float pigment){
 float low=1.-smoothstep(.05,.88+.45*wash,local_y);
 float eave=smoothstep(.73,1.,fract((local_y+.05)*.3333));
 vec3 patina=mix(vec3(.75,.76,.81),vec3(1.),1.-low);
 return base*patina*(1.+.12*wash+.048*pigment-.051*eave);
}
