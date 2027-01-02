shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never;
uniform float clock_s;
uniform float aerial;
#include "res://terrain/worldlight.gdshaderinc"
uniform sampler2D pigment : filter_linear_mipmap, repeat_enable;
#include "res://terrain/valley_light.gdshaderinc"
varying vec3 p;
void vertex(){p=VERTEX;}

float field(vec2 q){return texture(pigment,q/512.).r-.5;}

void fragment(){
 float depth=UV.y;
 vec3 eye=CAMERA_POSITION_WORLD-p;
 float dist=length(eye);
 float sun=open_sky(p);
 float t=clock_s;
 vec2 local=p.xz-vec2(13950.,6240.);
 // Reflections breathe in place. No world-axis drift across bends.
 float wide=field(local*vec2(.64,.85));
 float bend=field(local*vec2(.93,1.6));
 float pool=smoothstep(.046,.49,depth+.052*wide);
 float shoal=1.-smoothstep(.01,.148,depth);
 float sky=1.-clamp(eye.y/dist,0.,1.);
 float bend_light=field(local*vec2(.24,.48)+wide*.23);
 vec3 pale=vec3(.648,.798,.637);
 vec3 jade=vec3(.296,.597,.558);
 vec3 c=mix(pale,jade,pool);
 c=mix(c,vec3(.184,.507,.506),.57*pool*smoothstep(-.08,.24,bend_light));
 // A few large planes of light, softer on the sheltered side of the gorge.
 float patch=smoothstep(.027,.112,wide*.72+bend*.28);
 c+=vec3(.057,.056,.045)*patch;
 c=mix(c,vec3(.693,.868,.848),sky*sky*.291);
 c*=mix(vec3(.737,.77,.80),vec3(1.),sun);
 float shimmer=.5+.5*sin(1.14*t+12.*field(local*.93));
 float light=(.026+.058*shimmer)*smoothstep(.13,.39,field(local*vec2(2.2,6.4)))*sun;
 c=mix(c,vec3(.977,1.,.905),light);
 float haze=(1.-exp(-max(0.,dist-100.)*.000152))*(1.-aerial);
 if(world_density<0.)c=mix(c,vec3(.589,.81,.896),haze);
 ALBEDO=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
 ALBEDO=world_air(ALBEDO,distance(p,CAMERA_POSITION_WORLD));
 ALPHA=smoothstep(.0,.035,depth)*min(.978,.65+.18*pool-.33*shoal+.35*light);
}
