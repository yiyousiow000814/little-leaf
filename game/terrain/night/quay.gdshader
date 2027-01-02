shader_type spatial;
render_mode blend_add,unshaded,cull_disabled,depth_draw_never,shadows_disabled;
#include "res://town/relative.gdshaderinc"
uniform sampler2D border : repeat_disable,filter_linear;
uniform sampler2D grain : repeat_enable,filter_linear_mipmap;
uniform vec3 lamp : source_color=vec3(1.,.722,.4);
uniform vec3 wash : source_color=vec3(1.,.706,.408);
uniform vec4 mirrors[40];
uniform int count;
uniform float night;
uniform float wet;
varying vec3 w;
varying vec3 n;
void vertex(){
 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 n=MODEL_NORMAL_MATRIX*NORMAL;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
// Components are bank Z, coping height, distance along the bank and the
// signed-distance scale (zero across bridge and boarding gaps).
float strip(vec4 line,float s){
 float d=(w.z-line.x)*line.w*s-.30;
 if(line.w<.35||d<0.||d>3.4||abs(w.y-line.y)>.62)return 0.;
 float stop=smoothstep(.0,.10,abs(fract(line.z/4.6)-.5)-.015);
 float variation=.72+.55*textureLod(grain,vec2(line.z,3.)/57.,1.).r;
 float fall=.8*exp(-d/.34)+.3*exp(-d/1.15)+.055*exp(-d/2.8);
 return fall*mix(stop,1.,smoothstep(.15,1.6,d))*variation;
}
void fragment(){
 if(w.x<23412.||w.x>23955.||w.y<-.1||w.y>11.)discard;
 float x=((w.x-23412.)/543.*2175.+.5)/2176.;
 vec4 a=texture(border,vec2(x,1./6.));
 vec4 b=texture(border,vec2(x,.5));
 vec4 c=texture(border,vec2(x,5./6.));
 if(w.z>c.x+1.||w.z<b.x-5.)discard;
 vec3 light=vec3(0.);
 if(abs(n.y)>.55){
   c.x+=.30/max(c.w,.5);
   light+=lamp*.52*(strip(a,1.)+strip(b,-1.)+strip(c,-1.));
   if(wet>.01&&w.y>3.){
     vec3 ray=w-CAMERA_POSITION_WORLD;
     if(ray.y<-.025){
       float ripple=texture(grain,w.xz*vec2(.22,.52)).r;
       for(int i=0;i<count;i++){
         vec3 delta=mirrors[i].xyz-w;
         if(delta.y<.0||dot(delta,delta)>200.)continue;
         vec2 err=delta.xz+ray.xz*(delta.y/ray.y);
         light+=lamp*wet*mirrors[i].w*exp(-length(err)*(2.7+ripple))*mix(.32,1.2,ripple);
       }
     }
   }
 }else{
   vec4 edge=abs(a.x-w.z)<abs(b.x-w.z)?a:b;
   float drop=edge.y-w.y;
   if(edge.w>.45&&abs(w.z-edge.x)<.45&&drop>.38){
     float t=abs(fract(edge.z/9.)-.5)*9.;
     light+=wash*exp(-drop*.45-t*t/(1.2+drop*.8))*.39;
   }
 }
 ALBEDO=light*night;
}
