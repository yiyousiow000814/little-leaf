// Ground detail is anchored to world metres. No material is bound to a district.
uniform sampler2D banks : filter_linear, repeat_disable;
uniform sampler2D minerals : filter_linear_mipmap_anisotropic, repeat_enable;
vec4 field(vec2 coord){return texture(minerals,coord);}
vec2 twist(vec2 v){return mat2(vec2(.8,.6),vec2(-.6,.8))*v;}
vec4 project_stone(vec3 q, vec3 weights){
 return field(q.zy)*weights.x+field(q.xz)*weights.y+field(q.xy)*weights.z;
}
#include "res://terrain/surface.gdshaderinc"
// Screen derivatives recover the two surface tangents at the current pixel.
vec3 bump(vec3 pos,vec3 norm,float relief){
 vec3 s=dFdx(pos),t=dFdy(pos);
 vec3 r=cross(t,norm),q=cross(norm,s);
 float det=dot(s,r);
 vec3 grad=(dFdx(relief)*r+dFdy(relief)*q)*sign(det)/max(abs(det),.00000001);
 vec3 displaced=norm-grad/(1.+length(grad)*.65);
 return dot(displaced,displaced)>1.e-10 ? normalize(displaced) : norm;
}

vec3 finish_ground(vec3 world,vec3 footprint_pos,vec3 normal,vec3 base,float distance_m,
                     float rock,float arid,float frost,float beach,float damp){
 vec3 weights=normal*normal;
 weights*=weights;
 weights/=max(dot(weights,vec3(1.)),.001);
 vec2 u=world.xz;
 float near=1.-smoothstep(45.,305.,distance_m);
 float far=1.-smoothstep(550.,2350.,distance_m);
 vec4 debris=field(twist(u)/7.63);
 vec4 heath=field(u/43.);
 vec4 sod=field(twist(u)/113.);
 vec4 fleck=field(u/2.41);
 vec3 q=world;
 q.y+=.043*world.x-.019*world.z;
 vec4 slab=project_stone(q/vec3(156.,96.,156.),weights);
 vec4 shard=project_stone(q/vec3(31.,18.,31.),weights);
 vec4 scree=project_stone(q/6.75,weights);
 // Broad bedding planes broken by fissures, with sandstone ledges in the canyon.
 float band=q.y*.082+(slab.b-.5)*.54+(shard.b-.5)*.14;
 float wav=sin(band*6.283);
 float seams=smoothstep(.56,.96,wav)*(.33+.67*shard.a);
 float block=slab.r*.69+shard.r*.31;
 float fissure=1.-smoothstep(.075,.30,block);
 float scatter=smoothstep(.39,.75,heath.b+.28*(sod.r-.5));
 float wet=smoothstep(.15,.66,damp+.22*(heath.r-.5));
 float gravel=max(beach,wet);
 float meadow=(1.-rock)*(1.-max(gravel,arid))*(1.-frost);
 vec2 wind=twist(u);
 float angle=wind.x*18.+3.*heath.b+debris.r*1.4+1.2*sin(.76*wind.y);
 float wind_shadow=smoothstep(.495,.66,heath.r*.51+debris.b*.28+sod.b*.21);
 angle+=4.2*sod.g+1.2*sin(wind.x*.73+heath.g*5.);
 float ripple=sin(angle)*wind_shadow*(1.-smoothstep(.7,3.,fwidth(angle)));
 float chip=debris.g-.5;
 float facet=(shard.r-.5)*.49+(scree.r-.5)*.13;
 float grains=(debris.a-.5)*.006+(fleck.b-.5)*.009;
 float terrain=mix(.016*heath.r+.017*debris.b+grains, .008*ripple+.48*grains,arid);
 terrain=mix(terrain,.042*chip+grains,gravel);
 terrain=mix(terrain,(slab.r-.5)*1.85+facet*.29-.081*seams-.15*fissure+.023*scree.g,rock);
 terrain=mix(terrain,.058*shard.b+.014*scree.r+.31*grains,frost);
 vec3 bumped=bump(footprint_pos,normal,terrain*far);
 float illumination=dot(bumped-normal,lightdir);
 vec3 c=base;
 c+=meadow*(vec3(.061,.034,-.018)*(scatter-.5)+vec3(.032,.052,.013)*(heath.r-.5));
 float blades=(debris.a-.5)*.12+(fleck.r-.5)*.13+(heath.a-.5)*.13;
 c*=1.+meadow*(near*blades+far*(sod.b-.5)*.185);
 c*=1.+arid*(1.-rock)*(.064*ripple+.062*(heath.r-.5)+.12*grains);
 c*=1.+gravel*(1.-rock)*(.25*chip+.10*(fleck.r-.5));
 float face=mix(.69,1.,smoothstep(.13,.57,block))-.15*fissure;
 c*=1.+rock*(1.-frost)*far*(face-.905+.085*(scree.b-.5)-.102*seams+.067*wav*arid);
 c=mix(c,c*vec3(.79,.85,.935),frost*smoothstep(.15,.76,-dot(normal,lightdir)+.34)*.7);
 c*=1.+illumination*mix(.54,.29,frost);
 c*=1.-wet*.13*(1.-frost);
 // Angular sky visibility on the sun side of a ridge. Exclude seafloor.
 float shade=0.;
 float spacing=9.;
 for(int k=0;k<7;k++){
   vec2 at=(world.xz+lightdir.xz*spacing)/extent;
   float above=bed(at)-world.y-spacing*lightdir.y;
   shade=max(shade,smoothstep(-.16,.32,(above-1.5)/spacing));
   spacing*=1.92;
 }
 c*=mix(vec3(1.),vec3(.631,.728,.856),shade*.94*far);
 return c;
}
