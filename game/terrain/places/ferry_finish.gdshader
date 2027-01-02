shader_type spatial;
render_mode cull_disabled,specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://terrain/places/roof_age.gdshaderinc"
#include "res://look/palette.gdshaderinc"
#include "res://terrain/places/day.gdshaderinc"
uniform int kind;
varying vec3 st;
varying vec3 face;
void vertex(){
 st=VERTEX-vec3(10094.94,51.51,8619.2);
 face=NORMAL;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float seed(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void fragment(){
 vec3 n=normalize(face);
 if(!FRONT_FACING) NORMAL=-NORMAL;
 vec2 along=abs(n.y)>.97 ? vec2(1.,0.) : normalize(vec2(n.z,-n.x));
 float x=dot(st.xz,along);
 bool hall=st.z>12.;
 float y=st.y+(hall?.62:0.);
 vec3 hue=(hall?vec3(226.,208.,168.):vec3(220.,199.,156.));
 if(kind==0){
    hue*=1.+.014*sin(x*2.+sin(y*3.))*sin(y*5.3-x*.39);
 }else{
    bool tile=kind==1;
    if(tile)y/=max(.25,length(n.xz));
    float h=tile?.265:.246;
    float r=floor(y/h);
    float u=x+seed(vec2(r,7.));
    float k=floor(u/1.135);
    float split=.34+seed(vec2(r,k))*.455;
    float b=mod(u,1.135);
    float a=mod(y,h);
    float id=k*2.+step(split,b);
    float joint=min(min(b,1.135-b),abs(b-split));
    float crown=0.;
    float aa=clamp(max(fwidth(y),fwidth(x)),.0005,.2);
    if(tile){
       id=floor(u/.22);
       b=mod(u,.22);
       joint=min(b,.22-b);
       crown=.054*sin(28.56*b)*exp(-aa*15.);
       a=mod(a+.009*sin(b*14.28),h);
    }
    float groove=(1.-smoothstep(.001-aa*.4,(tile?.008:.015)+aa*.45,min(joint,min(a,h-a))))/(1.+aa*10.);
    hue=tile?(hall?vec3(171.,103.,80.):vec3(162.,90.,71.)):vec3(159.,146.,122.);
    hue*=1.+.109*(seed(vec2(r,id))-.5)+crown-.415*groove-.17*exp(-a*39.)/(1.+aa*15.);
 }
 if(kind==1){ // 陶瓦 19 x 21 厘米，下边圆角
    vec2 id;vec2 at=vec2(x,st.y/max(.25,length(n.xz)));
    vec2 t=roof_tile(at,vec2(.19,.21),.05,id);
    vec3 base=pow((hall?vec3(171.,103.,80.):vec3(168.,98.,78.))/255.,vec3(2.2));
    hue=pow(roof_age(base,st,at,id,t.y)*t.x,vec3(1./2.2))*255.;
 }
 vec3 clay=pow(hue/255.,vec3(2.2));
 float grey=dot(clay,vec3(.26,.65,.09));
 ALBEDO=mix(clay,vec3(grey),kind==1?.435:.267)*(kind==0?.355:.524);
 ROUGHNESS=.93;
 DD_FINISH(pow(hue/255.,vec3(2.2)),normalize(face),1.,vec3(0.))
 DD_NIGHT(pow(hue/255.,vec3(2.2)),normalize(face),1.)
}
void light(){
 float sun=clamp(dot(NORMAL,LIGHT),0.,1.)*ATTENUATION;
 DD_LIGHT((LIGHT_IS_DIRECTIONAL?LIGHT_COLOR*(vec3(.114,.125,.165)+vec3(.10)*sun):LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)*.318))
}
