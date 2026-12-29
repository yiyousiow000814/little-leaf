// Southern pass. Soften the window beyond the old local colour page;
// inside it use world elevation at the ground or root, independent of LOD.
float thaw_influence(vec2 st) {
 vec2 d=abs(st-vec2(11352.,3740.));
 // Reach both bends of the contour without extending the whole band north.
 float west=(1.-smoothstep(115.,234.,abs(st.x-11082.)))*(1.-smoothstep(253.,392.,abs(st.y-3190.)));
 float pass=(1.-smoothstep(465.,640.,d.x))*smoothstep(3150.,3375.,st.y)*(1.-smoothstep(4220.,4430.,st.y));
 return max(west,pass);
}

float thaw_cover(vec3 foot) {
 // A small north-facing bias allows lower drifts in the shaded valley.
 float h=foot.y+clamp((3820.-foot.z)*.052,-20.,25.);
 // Both spurs drop faster than the regional slope. Blend the measured
 // shoulder into the local elevation, retaining the hollow and its ridges.
 float west=(1.-smoothstep(72.,185.,abs(foot.x-11082.)))*(1.-smoothstep(174.,332.,abs(foot.z-3290.)));
 float shoulder=172.5+.245*(3292.+clamp((11082.-foot.x)*1.15,-51.,131.)-foot.z);
 h=mix(h,shoulder,.70*west);
 float east=(1.-smoothstep(58.,156.,abs(foot.x-11661.)))*(1.-smoothstep(115.,258.,abs(foot.z-4025.)));
 h=mix(h,172.5+.26*(4025.-foot.z),.39*east);
 return smoothstep(103.,242.,h);
}

vec3 thaw_foliage(vec3 color, vec3 foot, float up, float fleck) {
 float local=thaw_influence(foot.xz);
 if(local<=0.)return color;
 float cover=thaw_cover(foot);
 float crest=smoothstep(.28,.96,cover+.27*up+.09*fleck);
 vec3 pine=mix(color,color*vec3(.62,.79,.96)+vec3(.07,.08,.13),cover);
 vec3 ice=mix(vec3(.57,.68,.77),vec3(.93,.96,1.),smoothstep(-.4,.8,up));
 return mix(color,mix(pine*.78,ice*.70,.84*crest),local*smoothstep(.015,.33,cover));
}
