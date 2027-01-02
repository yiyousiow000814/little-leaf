shader_type spatial;
uniform bool graded=false;
uniform int ground_layers=2;
#include "res://kit/thunder/wet.gdshaderinc"
render_mode diffuse_lambert_wrap;
uniform sampler2D dem : filter_nearest,repeat_disable;
uniform sampler2D lots : filter_linear_mipmap,repeat_disable;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform vec4 extent;
uniform bool sand;
uniform bool forest=false;
uniform bool snow_country=false;
uniform bool canyon;
uniform bool upper_slope = false;
varying vec3 cliff;
varying vec2 p;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
 vec2 q=(p-extent.xy+.5)/(extent.zw+1.);
 vec2 d=1./(extent.zw+1.);
 if(!upper_slope){
   VERTEX.y=textureLod(dem,q,0.).r;
   NORMAL=normalize(vec3(textureLod(dem,q-vec2(d.x,0.),0.).r-textureLod(dem,q+vec2(d.x,0.),0.).r,2.,
 textureLod(dem,q-vec2(0.,d.y),0.).r-textureLod(dem,q+vec2(0.,d.y),0.).r));
 }
 cliff=vec3(p.x,VERTEX.y,p.y);
}
void fragment(){
 vec3 c=texture(lots,(p-extent.xy)/extent.zw).rgb;
 if(upper_slope){
    float h=texture(dem,(p-extent.xy+.5)/(extent.zw+1.)).r;
    float t=smoothstep(.12,3.4,cliff.y-h);
    c=mix(c,COLOR.rgb,t);
 }
 // Keep the coarse wash and the same average tint at every setting.
 float detail=texture(grain,p/728.).r;
 detail+=ground_layers>0?.52*texture(grain,p/95.).r:.26;
 detail+=ground_layers>1?.31*texture(grain,p/19.).r:.155;
 c*=.983+.219*(detail-.915);
 if(sand && ground_layers>0){
   float ripple=dot(p,vec2(.826,.57))+.31*sin(p.x*1.8+p.y*.7)+.26*detail;
   float tint=texture(grain,p/115.).r-.5;
   float close=1.-smoothstep(9.,38.,distance(p,CAMERA_POSITION_WORLD.xz));
   c*=1.+.078*tint+close*(.019*cos(13.74*ripple)+.076*(texture(grain,p/7.4).r-.5));
 }
 // Cool undercuts, warm grass tips and broken strata at exposed banks.
 // Use the surface gradient, leaving paving, water and level sand alone.
 vec3 face_n=normalize(cross(dFdx(cliff),dFdy(cliff)));
 float steep=1.-smoothstep(.39,.86,abs(face_n.y));
 if(snow_country){
   vec3 up=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
   steep=1.-smoothstep(.30,.62,abs(up.y));
 }
 float green=smoothstep(.012,.14,c.g-c.b)*smoothstep(-.06,.052,c.g-c.r);
 float patch=texture(grain,p/236.).r-.5;
 float tips=ground_layers>0?texture(grain,p*vec2(.043,.112)).r:.5;
 float under=1.-smoothstep(.28,.54,tips+patch*.38);
 c+=green*(vec3(.045,.041,-.02)*smoothstep(.57,.68,tips+patch*.42)
      -vec3(.047,.036,.008)*under)*(.38+.62*(1.-smoothstep(20.,96.,distance(cliff,CAMERA_POSITION_WORLD))));
 if(!canyon && steep>.002){
   float along=dot(p,vec2(.77,.64));
   float h=cliff.y+.42*sin(.56*along)+1.05*patch;
   float fleck=ground_layers>0?texture(grain,vec2(along*.022,h*.079)).r:.5;
   float row=h*.52+.29*fleck;
   float seam=smoothstep(.8,.995,fract(row));
   float band=.034*floor(fleck*4.)+.032*cos(floor(row)*2.1)-.078*seam;
   vec3 pigment=mix(vec3(.55,.48,.425),vec3(.81,.612,.42),sand?1.:.23)+band;
   if(snow_country) pigment=vec3(.327,.395,.503)+band*.55;
   c=mix(c,pigment,steep*.77);
 }
 if(canyon){
   vec3 n=normalize(cross(dFdx(cliff),dFdy(cliff)));
   float exposure=1.-smoothstep(.31,.76,abs(n.y));
   float face=dot(cliff.xz,vec2(.71,.704));
   float lift=1.65*sin(.056*face)+.4*sin(.14*face)+.46*texture(grain,p/455.).r;
   float band=cliff.y+lift;
   float y=band*.258+.12*sin(band*.8)+.085*sin(.15*face);
   float lip=1.-smoothstep(.0,.06,abs(fract(y)-.091));
   float rock=ground_layers>0?texture(grain,vec2(face*.002,band*.009)).r:.5;
   vec3 layers=mix(vec3(.59,.286,.204),vec3(.818,.459,.316),.34+.23*cos(floor(y)*2.317)+.29*rock);
   layers*=.955+.083*smoothstep(.16,.29,fract(y))-.094*lip+.096*(rock-.5);
   c=mix(c,layers,exposure);
 }
 if(graded){
    c=mix(c,c*vec3(1.0,1.02,.70),smoothstep(.0,.1,c.g-c.b));
    if(ground_layers>1) c*=1.-.16*smoothstep(.45,.62,texture(grain,p/33.).r)*smoothstep(.0,.1,c.g-c.b);
 }
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.13));
 if(forest){
    float s=texture(grain,p/840.).r*.57;
    s+=ground_layers>0?.31*texture(grain,p/133.).r:.155;
    s+=ground_layers>1?.12*texture(grain,p/22.).r:.06;
    ALBEDO*=mix(vec3(.22,.42,.56),vec3(1.36,1.13,.72),smoothstep(.40,.68,s));
    EMISSION=ALBEDO*.045;
 }
 ROUGHNESS=.91;
 if(storm_amount>0. || storm_wet>0.){
    float rough=.91;
    storm_finish(cliff,vec3(0.,1.,0.),normalize(CAMERA_POSITION_WORLD-cliff),true,0.,ALBEDO,rough);
 }
}
