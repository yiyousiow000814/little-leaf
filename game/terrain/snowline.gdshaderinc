// Southern pass. Soften the window beyond the old local colour page;
// inside it use world elevation at the ground or root, independent of LOD.
float thaw_influence(vec2 st) {
 vec2 d=abs(st-vec2(11352.,3740.));
 return (1.-smoothstep(465.,640.,d.x))*(1.-smoothstep(365.,590.,d.y));
}

float thaw_cover(vec3 foot) {
 // A small north-facing bias allows lower drifts in the shaded valley.
 float h=foot.y+clamp((3820.-foot.z)*.052,-20.,25.);
 return smoothstep(103.,242.,h);
}

vec3 thaw_foliage(vec3 color, vec3 foot, float up, float fleck) {
 float local=thaw_influence(foot.xz);
 if(local<=0.)return color;
 float cover=thaw_cover(foot);
 float crest=smoothstep(.35,.96,cover+.27*up+.09*fleck);
 vec3 pine=mix(color,color*vec3(.62,.79,.96)+vec3(.07,.08,.13),cover);
 vec3 ice=mix(vec3(.57,.68,.77),vec3(.93,.96,1.),smoothstep(-.4,.8,up));
 return mix(color,mix(pine*.63,ice*.69,.82*crest),local);
}
