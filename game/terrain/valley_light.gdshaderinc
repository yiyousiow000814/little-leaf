uniform sampler2D canyon_light : filter_nearest, repeat_disable;
const vec3 canyon_sun=vec3(-.650945,.650945,.390567);

float open_sky(vec3 v){
 vec2 u=(v.xz-vec2(13950.,6000.)+v.y*vec2(1.,-.6))*2.;
 vec2 texel=vec2(1./3584.,1./1824.);
 vec2 f=fract(u);
 vec2 a=(floor(u)+.5)*texel;
 vec4 depths=vec4(textureLod(canyon_light,a,0.).r,textureLod(canyon_light,a+vec2(texel.x,0),0.).r,
                  textureLod(canyon_light,a+vec2(0,texel.y),0.).r,textureLod(canyon_light,a+texel,0.).r);
 vec4 sky=1.-smoothstep(vec4(1.2),vec4(3.6),depths-v.y);
 return mix(mix(sky.r,sky.g,f.x),mix(sky.b,sky.a,f.x),f.y);
}
