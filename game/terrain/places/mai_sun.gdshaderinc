// A11. The two columns in the survey are display sRGB, not linear
// albedo. Make the shadow pass add only the difference between them.
#ifndef MAI_PALETTE_DEFINED
#include "res://look/palette.gdshaderinc"
#endif
global uniform vec4 mai_cycle;
global uniform float leaf_town;
float mai_zone(vec2 p) {
    vec2 excess=max(abs(p-vec2(7386.,8598.))-vec2(336.,312.),vec2(0.));
    return max(leaf_town,mai_cycle.x*(1.-smoothstep(0.,75.,length(excess))));
}
void mai_pair(vec3 sun, vec3 shade, vec3 moon, float surface_detail, out vec3 base, out vec3 dark) {
    vec3 warm=mix(vec3(1.),vec3(1.,.79,.58),mai_cycle.z);
    float night=mai_cycle.y;
    vec3 bright=mix(sun*warm,moon,night);
    vec3 dim=mix(shade*sqrt(warm),moon*vec3(.79,.8,.86),night);
    bright=mix(bright,dim,mai_cycle.w*.87);
    dark=out_hex(clamp(dim*surface_detail/255.,vec3(0.),vec3(1.)));
    base=max(out_hex(clamp(bright*surface_detail/255.,vec3(0.),vec3(1.)))-dark,vec3(0.));
}
