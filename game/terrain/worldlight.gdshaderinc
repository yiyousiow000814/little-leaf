// Terrain and creek use painted, partly emissive palettes. Apply the same
// sun/moon balance and horizontal haze to them as to neighbouring buildings.
uniform vec3 lightdir=vec3(-.806,.454,.405);
uniform float sun_share=1.;
uniform vec3 world_tint=vec3(1.);
uniform vec3 world_mist : source_color=vec3(.589,.81,.896);
uniform float world_density=-1.;
vec3 world_air(vec3 value,float depth){
 if(world_density<0.)return value;
 vec3 tint=OUTPUT_IS_SRGB?pow(max(world_tint,vec3(.0)),vec3(.4545)):world_tint;
 return mix(world_mist,value*tint,exp(-world_density*depth));
}
