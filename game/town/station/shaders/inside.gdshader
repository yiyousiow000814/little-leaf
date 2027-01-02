shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
// 店里和橱窗里的东西：窗口进来的天光，越往里越暗；吊灯是暖的
uniform vec3 lamps[4];uniform int nl=0;uniform float through=.0;
vec3 hs(vec3 a){return vec3(a.x,-a.z,a.y);} // 房子坐标：x 往右，y 往屋里，z 往上
varying vec3 wn;varying vec3 lp;varying vec3 ln;
void vertex(){lp=hs(VERTEX);ln=hs(NORMAL);wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
uniform vec3 portal=vec3(0.);
void fragment(){
 // Only the rear wall and the baked, closed panel. Keep the swung door
 // and jamb in the interior stream, without rebuilding the product mesh.
 float recess=portal.x-lp.y;
 // Cut the last 30 cm tile row at the retained room slab. Keep the
 // walking surface intact on this side, even inside the doorway.
 if(portal.x>0. && recess<0. && abs(lp.z)<.001 && ln.z>.99)discard;
 if(portal.x>0. && recess>=-.008 && recess<.070 && lp.z>.0001){
   if(abs(lp.x-portal.y)<.475 && lp.z<2.15)discard;
   // 17450 has its mock door on the opposite side. Its oak back
   // is exactly coplanar with the plaster. Exclude the oak on both
   // faces, including bevels, retaining the pale wall and dado.
   if(portal.z>.5 && abs(lp.x+portal.y)<.58 && COLOR.b<.42 && lp.z<2.26)discard;
 }
 vec3 n=normalize(ln),c=COLOR.rgb*COLOR.rgb;float ao=COLOR.a;vec3 V=normalize(hs((inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz)-lp);
 if(UV2.y>1.5){ALBEDO=vec3(0.);EMISSION=c*UV2.y*.42;}
 else{
 float out_=1.-smoothstep(-.10,.12,lp.y);
 float d=exp(-max(lp.y-.15,0.)/1.35)*mix(1.,.72,smoothstep(1.7,2.7,lp.z));
 vec3 day=mix(vec3(.96,.93,.88),vec3(.74,.70,.68),1.-d)*(.13+.80*d)*(.55+.45*max(0.,dot(n,normalize(vec3(0.,-.75,.65)))))*day_sky;
 vec3 wm=vec3(0.),sp=vec3(0.);
 for(int i=0;i<nl;i++){vec3 v=lamps[i]-lp;float r=length(v);v/=r;float k=1./(1.+r*r*.85);wm+=vec3(1.,.70,.40)*k*(.30+.70*max(0.,dot(n,v)));sp+=vec3(1.,.8,.55)*k*pow(max(0.,dot(n,normalize(v+V))),60.);}
 vec3 ins=day+wm*mix(1.15,1.4,evening)*(1.-.45*d*(1.-evening))+vec3(.13,.08,.042)*evening*min(1.,float(nl));   // 天黑了，灯照满整间店
 vec3 li=mix(ins,shade_light(normalize(wn)),out_);float f=pow(1.-clamp(abs(dot(n,V)),0.,1.),4.);
 vec3 cc=c*mix(vec3(.55,.42,.40),vec3(1.),smoothstep(.1,.9,ao));
 EMISSION=cc*(li*mix(.42,1.05,ao)+through*.25*(d+out_)*ao*day_sky)+UV.x*(sp*.8+(f*.45+.35*pow(max(0.,dot(n,normalize(vec3(-.35,-.70,.62)))),24.))*vec3(.85,.92,1.)*day_sky*(.25+.75*d));
 ALBEDO=cc*.42*max(out_,smoothstep(.55,.05,lp.y));}
 NORMAL=normalize((VIEW_MATRIX*vec4(normalize(wn),0.)).xyz);ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);float l=smoothstep(-.1,.5,n)+through*smoothstep(0.,.8,-n);DIFFUSE_LIGHT+=l*ATTENUATION*LIGHT_COLOR/PI;}
