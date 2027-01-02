shader_type spatial;
render_mode cull_disabled,specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/palette.gdshaderinc"
#include "res://terrain/places/day.gdshaderinc"
varying vec3 st;
varying vec3 face;
void vertex(){
 st=VERTEX-vec3(7762.,78.72,5035.30);
 face=NORMAL;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float seed(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
void fragment(){
 vec3 n=normalize(face);
 if(!FRONT_FACING) NORMAL=-NORMAL;
 vec2 along=abs(n.y)>.97 ? vec2(1.,0.) : normalize(vec2(n.z,-n.x));
 float x=dot(st.xz,along);
 float y=mod(st.y,1.25);
 float r=floor(st.y/1.25)*5.;
 float base=0.;
 float height=.21;
 if(y>.92){base=.92;height=.33;r+=4.;}
 else if(y>.75){base=.75;height=.17;r+=3.;}
 else if(y>.46){base=.46;height=.29;r+=2.;}
 else if(y>.21){base=.21;height=.25;r+=1.;}
 float offset=x+.62*seed(vec2(r,61.));
 float block=floor(offset/.98);
 float u=mod(offset,.98);
 float split=.26+.46*seed(vec2(r,block));
 float seam=min(min(u,.98-u),abs(u-split));
 seam=min(seam,min(y-base,height+base-y));
 float aa=clamp(max(fwidth(x),fwidth(st.y)),.0001,.055);
 float mortar=1.-smoothstep(.002-aa*.4,.009+aa*.4,seam);
 vec3 ochre=vec3(195.,180.,142.)/255.;
 ochre*=1.+.10*(seed(vec2(r,block*2.+step(split,u)))-.5);
 ochre*=1.-mortar*.465;
 ALBEDO=pow(ochre,vec3(2.2))*.684;
 ROUGHNESS=.91;
 DD_FINISH(pow(ochre,vec3(2.2)),normalize(face),1.,vec3(0.))
 DD_NIGHT(pow(ochre,vec3(2.2)),normalize(face),1.)
}
void light(){
 float sun=clamp(dot(NORMAL,LIGHT),0.,1.)*ATTENUATION;
 DD_LIGHT((LIGHT_IS_DIRECTIONAL?LIGHT_COLOR*(vec3(.101,.09,.088)+vec3(.204)*sun):LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)*.318))
}
