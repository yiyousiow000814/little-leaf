shader_type spatial;
render_mode unshaded,blend_mix,cull_disabled,depth_draw_never,shadows_disabled;
#include "res://town/relative.gdshaderinc"
// 外面那一整层玻璃。倒影是画出来的：天、云、远处的树线，几道斜光。从车里看几乎透明
uniform vec3 sky_lo:source_color=vec3(.72,.86,.95);
uniform vec3 sky_hi:source_color=vec3(.28,.52,.82);
uniform vec3 cloud:source_color=vec3(.97,.98,1.);
uniform vec3 land:source_color=vec3(.36,.46,.36);
uniform vec3 tint:source_color=vec3(.34,.50,.56);
uniform float tint_a=.12;uniform float base_a=.13;uniform float band_a=.16;uniform float fres=.80;
varying vec3 wn;varying vec3 vd;varying vec3 cp;
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*4375.8);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void vertex(){NORMAL=normalize(NORMAL+vec3(0.013,0.017,0.011)); // 同一个面上正反两个法线中间会变成零，那一点会发白
	wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);cp=VERTEX;vd=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-CAMERA_POSITION_WORLD;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 vec3 n=normalize(wn),V=normalize(vd);float c=-dot(n,V);bool inside=!FRONT_FACING;if(c<0.){n=-n;c=-c;}
 vec3 r=reflect(V,n);float az=atan(r.x,r.z);
 vec3 s=mix(sky_lo,sky_hi,smoothstep(.0,.75,r.y));float cl=smoothstep(.54,.58,vn(vec2(az*3.,r.y*5.))*.65+vn(vec2(az*8.,r.y*13.))*.35);s=mix(s,cloud,cl*.8);
 float ridge=.05+.07*vn(vec2(az*6.,2.))+.03*vn(vec2(az*22.,5.));s=mix(land*mix(.75,1.1,vn(vec2(az*18.,r.y*12.))),s,smoothstep(ridge-.008,ridge+.008,r.y));
 float f=pow(1.-clamp(c,0.,1.),2.8);
 float w=cp.x-.62*cp.y;float u=fract(w/5.7+.2)*5.7;float b=smoothstep(.0,.03,u)*(1.-smoothstep(.55,.58,u))+smoothstep(.80,.83,u)*(1.-smoothstep(.96,.99,u));u=fract(w/8.3+.62)*8.3;b=max(b,smoothstep(.0,.03,u)*(1.-smoothstep(.75,.78,u)));b*=smoothstep(.3,2.4,cp.y);
 float ra=clamp(base_a*smoothstep(-.02,.1,r.y)+fres*f,0.,.80);
 if(inside){ra=.03+.12*f;b*=.12;}
 float ta=inside?0.:tint_a;float A=1.-(1.-ta)*(1.-ra)*(1.-b*band_a);
 vec3 col=mix(tint*ta/(max(ta,.001)),s,ra/max(ra+ta*(1.-ra),.001));col=mix(col,vec3(1.),b*band_a/max(A,.001));
 ALBEDO=col;ALPHA=A;
}
