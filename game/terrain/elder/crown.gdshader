shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform sampler2D spray_map:filter_linear_mipmap_anisotropic,repeat_disable;
uniform float daylight;
uniform float dusk;
uniform vec3 sun_dir;
varying vec3 world;
varying vec3 norm;
#include "res://town/relative.gdshaderinc"
void vertex(){
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
}
void fragment(){
 vec2 plane=world.xz + vec2(.43,.32)*world.y;
 float patch=textureLod(grain,plane/1700.,4.5).r;
 vec3 c=pow(max(COLOR.rgb,vec3(.01)),vec3(2.18));
 if(!FRONT_FACING) NORMAL=-NORMAL;
 // #740 6914b995, elder.gdshader, ElderLeaves core (mode 1).
   // COLOR.a is openness to the sky, continuous around the whole crown.
   // Three painted tones share it with the leaf noise, so the change from
   // light to shade wanders through the leaves instead of drawing a line.
   vec3 side=abs(norm)+.001;
   side/=side.x+side.y+side.z;
   float leaf=texture(grain,world.xz/41.).r*side.y+texture(grain,world.xy/41.).r*side.z+texture(grain,world.zy/41.).r*side.x;
   float spray=texture(grain,world.xz/190.+world.y*vec2(.0031,-.0023)).r;
   float open=COLOR.a+.5*(spray-.5)+.42*(leaf-.5)+.95*(texture(grain,world.xz/88.+world.y*vec2(.013,-.009)).r-.5)+.16*(patch-.5)+.5*(dot(normalize(norm),normalize(sun_dir))-.3)*daylight;
   c*=.8;
   // At dusk the leaves settle towards the evening light, not neon green.
   c=mix(c,vec3(dot(c,vec3(.3,.6,.1)))*vec3(1.16,1.,.8),.3*dusk);
   vec3 shade=c*vec3(.13,.33,.42);
   vec3 body=c*vec3(.55,.74,.55);
   vec3 sunlit=c*vec3(1.42,1.14,.62);
   vec3 tone=mix(shade,body,smoothstep(.27,.5,open));
   tone=mix(tone,sunlit,smoothstep(.6,.84,open));
   // 里面厚的地方也画上叶子,走近不是一块平的绿色
   vec3 gn=abs(normalize(cross(dFdx(world),dFdy(world))))+.001;vec3 lw=pow(gn,vec3(3.));lw/=lw.x+lw.y+lw.z;vec3 wp=world/7.;
   vec2 l1=.25+.5*abs(fract(wp.xz*.5)*2.-1.),l2=.25+.5*abs(fract(wp.xy*.5+.3)*2.-1.),l3=.25+.5*abs(fract(wp.zy*.5+.6)*2.-1.);
   vec4 lf=textureGrad(spray_map,l1,dFdx(wp.xz)*.5,dFdy(wp.xz)*.5)*lw.y+textureGrad(spray_map,l2,dFdx(wp.xy)*.5,dFdy(wp.xy)*.5)*lw.z+textureGrad(spray_map,l3,dFdx(wp.zy)*.5,dFdy(wp.zy)*.5)*lw.x;
   tone*=clamp(.62+.8*lf.g,.6,1.4)*mix(.8,1.,lf.a)*vec3(1.12,1.04,.76);
   float air=(1.-exp(-max(length(CAMERA_POSITION_WORLD-world)-35.,0.)/330.))*.50*daylight;
   ALBEDO=tone*(1.-air);
   EMISSION=tone*mix(vec3(.03,.1,.14),vec3(.1,.17,.12),daylight)*(1.-air)+vec3(.235,.420,.400)*air;
 ROUGHNESS=.91;
}
