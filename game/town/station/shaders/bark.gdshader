shader_type spatial;
#include "res://town/station/shaders/crown.gdshaderinc"
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
vec3 hs(vec3 a){return vec3(a.x,-a.z,a.y);} // 房子坐标：x 往右，y 往屋里，z 往上
varying vec3 wn;varying vec3 lp;
void vertex(){
 lp=hs(VERTEX);
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 VERTEX=station_crown(VERTEX,MODEL_MATRIX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,false);
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*4375.8);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float ridge(vec2 u){float w=vn(u*vec2(6.,2.2));float a=abs(fract(u.x*13.+w+vn(u*vec2(3.,1.2)))-.5)*2.;return smoothstep(.05,.75,a)*(.75+.25*vn(u*vec2(30.,9.)));}
void fragment(){
 float r=ridge(UV),rx=ridge(UV+vec2(.006,0.)),ry=ridge(UV+vec2(0.,.012));vec3 n=normalize(wn);
 vec3 u=normalize(cross(vec3(0.,1.,.01),n));n=normalize(n+(u*(r-rx)+vec3(0.,1.,0.)*(r-ry))*.5);
 float nr=1.-smoothstep(3.,8.,length(VERTEX));float fi=vn(UV*vec2(60.,11.)+r*2.),f2=vn(UV*vec2(130.,30.));float ck=smoothstep(.10,.42,abs(vn(UV*vec2(26.,5.))-.5)*2.);
 n=normalize(n+u*(fi-vn((UV+vec2(.004,0.))*vec2(60.,11.)+r*2.))*1.5*nr);float br=fract(UV.x*13.);
 vec3 c=COLOR.rgb*COLOR.rgb*mix(vec3(.70,.63,.62),vec3(1.10,1.08,1.02),r)*(.86+.26*vn(UV*vec2(5.,.9)))*(1.+nr*((fi-.5)*.34+(f2-.5)*.16))*mix(1.,mix(.66,1.,ck),nr*.9);
 float ao=smoothstep(-.05,.35,lp.z)*.4+.6;ao*=mix(1.,.55,smoothstep(2.6,4.4,lp.z));
 ALBEDO=c*.36;EMISSION=c*shade_light(n)*ao;NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
 town_finish(max(c,vec3(.145,.071,.037)),ao,ALBEDO,EMISSION);
}
void light(){float n=dot(NORMAL,LIGHT);DIFFUSE_LIGHT+=smoothstep(-.05,.6,n)*ATTENUATION*LIGHT_COLOR/PI;}
