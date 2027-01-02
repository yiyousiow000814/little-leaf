shader_type spatial;
render_mode cull_disabled,specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://terrain/places/roof_age.gdshaderinc"
#include "res://look/palette.gdshaderinc"
#include "res://terrain/places/day.gdshaderinc"
varying vec3 st;
varying vec3 face;
void vertex(){
 st=VERTEX-vec3(5885.762,94.1,5862.968);
 face=NORMAL;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float seed(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void fragment(){
 vec3 n=normalize(face);
 if(!FRONT_FACING) NORMAL=-NORMAL;
 vec2 along=abs(n.y)>.97 ? vec2(1.,0.) : normalize(vec2(n.z,-n.x));
 float x=dot(st.xz,along);
 bool roof=abs(n.y)>.5;
 bool shed=st.z>20.;
 float h=roof?.214:.19;
 float y=roof ? st.y/max(.32,length(n.xz)) : st.y-.35;
 float r=floor(y/h);
 float w=roof?.156:3.55;
 float u=x+w*seed(vec2(57.,r));
 float k=seed(vec2(floor(u/w),r));
 float a=mod(y,h);
 float b=mod(u,w);
 float aa=clamp(max(fwidth(y),fwidth(x)),.0005,.18);
 float cut=min(min(a,h-a),min(b,w-b));
 float groove=(1.-smoothstep(.001-aa*.45,.006+aa*.45,cut))/(1.+aa*17.);
 float grain=sin((roof?b:a)*377.+k*6.+1.41*sin((roof?a:x)*9.+k))*exp(-aa*97.);
 float under=exp(-a*45.)/(1.+aa*23.);
 vec3 hue=roof?(shed?vec3(125.,143.,99.):vec3(134.,120.,94.)):(shed?vec3(120.,109.,104.):vec3(130.,116.,106.));
 hue*=1.+(k-.5)*(roof?.16:.079)-groove*.50-under*.21+grain*.03;
 if(roof){ // 木瓦，方的，16 x 21 厘米
    vec2 id;vec2 at=vec2(x,y);vec2 t=roof_tile(at,vec2(.16,.214),.006,id);
    hue=pow(roof_age(pow((shed?vec3(125.,143.,99.):vec3(138.,122.,97.))/255.,vec3(2.2)),st,at,id,t.y)*t.x,vec3(1./2.2))*255.;
 }
 ALBEDO=pow(hue/255.,vec3(2.2))*(roof?.531:.524);
 ROUGHNESS=.91;
 DD_FINISH(pow(hue/255.,vec3(2.2)),normalize(face),1.,vec3(0.))
 DD_NIGHT(pow(hue/255.,vec3(2.2)),normalize(face),1.)
}
void light(){
 float sun=clamp(dot(NORMAL,LIGHT),0.,1.)*ATTENUATION;
 DD_LIGHT((LIGHT_IS_DIRECTIONAL?LIGHT_COLOR*(vec3(.116,.11,.126)+vec3(.142)*sun):LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)*.318))
}
