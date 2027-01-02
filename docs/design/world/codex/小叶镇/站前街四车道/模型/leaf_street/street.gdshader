shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_disabled;
#include "res://terrain/places/mai_sun.gdshaderinc"
#include "res://town/relative.gdshaderinc"
uniform vec3 col;uniform int kind=0;varying vec3 wp;varying vec3 wn;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=mat3(MODEL_MATRIX)*NORMAL;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void fragment(){
 vec3 n=normalize(wn);vec3 c=col;float a=vn(UV*.45),b=vn(UV*6.);
 c*=1.+(a-.5)*.07+(b-.5)*.035;
 if(kind==2||kind==3||kind==4){
  vec2 z=kind==2?vec2(.80,.55):kind==3?vec2(.55,.55):vec2(.42,.21);vec2 p=UV/z;if(mod(floor(p.y),2.)>.5)p.x+=.5;vec2 i=floor(p),f=p-i;
  vec2 fw=fwidth(UV/z);float fade=1.-smoothstep(.22,.75,max(fw.x,fw.y));
  c*=1.+(h(i+17.)-.5)*.09*mix(.35,1.,fade);vec2 w=vec2(.008,.008)/z;vec2 e=min(f,1.-f);vec2 l=1.-smoothstep(w,w+fw*1.2+.004,e);c=mix(c,c*vec3(.76,.74,.76),max(l.x,l.y)*fade);}
 if(kind==1){float g=vn(UV*38.);c*=.985+.03*g;}
 if(kind==5){c*=.9+.2*vn(UV*2.5);}
 if(kind==6){vec2 p=fract(UV/.15)-.5;float fw=fwidth(UV.x)/.15;c*=1.-.14*smoothstep(.34,.30,length(p))*(1.-smoothstep(.3,.9,fw));}
 vec3 A,B;mai_pair(c*255.,c*vec3(176.,181.,211.),c*vec3(81.,99.,148.),1.,A,B);
 ALBEDO=A;EMISSION=B;NORMAL=normalize(mat3(VIEW_MATRIX)*n);ROUGHNESS=1.;
}