shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
varying vec3 wn;varying vec3 wp;
void vertex(){wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float ln(float x,float w){float d=abs(fract(x-.5)-.5);float f=fwidth(x);return (1.-smoothstep(w,w+f,d))*clamp(w*2./max(f,1e-5),0.,1.);}
void fragment(){
 vec3 v=normalize(CAMERA_POSITION_WORLD-wp);vec3 n=normalize(wn);bool back=dot(n,v)<0.;
 vec2 c=UV*vec2(6.,10.);vec2 id=floor(c);float q=h1(id+floor(COLOR.a*28.)*7.);
 // 电池片：深蓝，每一片差一点点；一格里有三条很细的银线
 vec3 deep=mix(vec3(.030,.060,.155),vec3(.052,.110,.235),q*.55+UV.y*.45)*COLOR.r;
 float gap=max(ln(c.x,.018),ln(c.y,.018));float bus=ln(c.x*3.+.5,.02);
 deep=mix(deep,vec3(.010,.018,.05),gap*.85);deep=mix(deep,vec3(.30,.38,.50),bus*.35*(1.-gap));
 vec3 r=reflect(-v,n);float f=.05+.80*pow(1.-clamp(dot(n,v),0.,1.),4.);
 vec3 sky=mix(vec3(.62,.80,.95),vec3(.12,.34,.80),smoothstep(.0,.75,r.y));float cl=smoothstep(.50,.72,fb(r.xz/max(r.y+.25,.2)*1.7+3.));sky=mix(sky,vec3(.95,.97,1.),cl*.75);
 vec3 col=deep+sky*f*1.15+sky*.045;
 if(back){col=vec3(.42,.47,.55)*.55+vec3(.25,.21,.15)*.35;}
 ALBEDO=back?vec3(.2):deep*.6;EMISSION=col*.86*(fill/.76);NORMAL=normalize((VIEW_MATRIX*vec4(back?-n:n,0.)).xyz);
}
void light(){float n=max(dot(NORMAL,LIGHT),0.);DIFFUSE_LIGHT+=n*ATTENUATION*LIGHT_COLOR/PI;vec3 h=normalize(LIGHT+VIEW);DIFFUSE_LIGHT+=pow(max(dot(NORMAL,h),0.),180.)*6.*ATTENUATION*LIGHT_COLOR;}
