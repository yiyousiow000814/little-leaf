shader_type spatial;
render_mode unshaded,depth_draw_never,cull_disabled,shadows_disabled;
#include "res://town/relative.gdshaderinc"

uniform sampler2D border : repeat_disable,filter_linear;
uniform sampler2D grain : repeat_enable,filter_linear_mipmap;
uniform vec4 sources[40];
uniform int count;
uniform float night;
uniform float daylight;
uniform float rain;
uniform float seconds;
varying vec3 w;
void vertex(){
 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 float x=((w.x-23412.)/543.*2175.+.5)/2176.;
 vec4 a=texture(border,vec2(x,1./6.));
 vec4 b=texture(border,vec2(x,.5));
 float edge=min(a.x-w.z,w.z-b.x);
 if(edge<.0)discard;
 vec3 ray=w-CAMERA_POSITION_WORLD;
 float reach=length(ray);
 if(reach>250.)discard;
 // Tangential ripples elongate the glint across, rather than along, the quay.
 vec2 flow=w.xz-vec2(23600.,13150.);
 vec2 uv=vec2(dot(flow,vec2(.95,-.31)),dot(flow,vec2(.31,.95)));
 vec2 drift=seconds*vec2(.28,-.38);
 float swell=texture(grain,(uv*vec2(.34,2.6)+drift)/512.).r;
 float ripple=texture(grain,(uv*vec2(1.7,14.)-drift*2.1)/512.).r;
 float r=swell*.56+ripple*.44;
 float bank=smoothstep(0.,5.,edge+.35*(swell-.5));
 float sheen=pow(1.-clamp(-ray.y/reach,.0,1.),3.);
 vec3 tint=mix(vec3(.013,.043,.09),vec3(.064,.30,.35),daylight);
 tint*=mix(.59,1.,bank)*(.85+.32*r);
 tint+=vec3(.045,.08,.123)*sheen*(.7+daylight)+vec3(.043,.086,.10)*smoothstep(.66,.87,r);
 if(night>.001 && ray.y<-.025){
   vec2 dir=normalize(ray.xz+vec2(.0001));
   vec2 side=vec2(-dir.y,dir.x);
   float sparkle=smoothstep(.23,.70,r)*(.67+.44*ripple);
   for(int i=0;i<count;i++){
     vec3 p=sources[i].xyz-w;
     float along=dot(p.xz,dir);
     if(along<=0.||along>24.)continue;
     float dx=dot(side,p.xz)+1.22*(r-.5);
     float dy=along-length(ray.xz)*p.y/max(-ray.y,.5);
     float core=exp(-abs(dx)*1.68-abs(dy)*.28);
     tint+=vec3(1.,.58,.255)*core*night*sparkle*sources[i].w;
   }
 }
 // Only tint the existing tide through this wall-to-wall aperture. Keep
 // shadows and surface movement from the underlying world water visible.
 ALBEDO=tint*(1.-rain*.19);
 ALPHA=(.73+.09*daylight)*smoothstep(.0,6.,min(w.x-23412.,23955.-w.x))*(1.-smoothstep(150.,250.,reach));
}
