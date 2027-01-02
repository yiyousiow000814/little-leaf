shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
#include "res://terrain/places/mai_sun.gdshaderinc"
#include "res://town/relative.gdshaderinc"
#include "res://kit/thunder/wet.gdshaderinc"
uniform float evening=0.;
uniform float afternoon=0.;
uniform sampler2DArray maps : filter_linear_mipmap_anisotropic, repeat_enable;
#define DD_SWITCH
#include "res://terrain/places/day.gdshaderinc"
varying vec3 point;
varying vec3 face;
void vertex(){
 point=VERTEX;
 face=NORMAL;
 POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
float pick(vec2 p){
 vec3 v=fract(p.xyx*vec3(.1031,.11369,.13787));
 v+=dot(v,v.yzx+19.19);
 return fract((v.x+v.y)*v.z);
}
void fragment(){
 vec2 st=UV;
 float width=max(.0001,max(fwidth(st.x),fwidth(st.y)));
 float type=round(COLOR.r*2.);
 float road=1.-step(.5,type);
 float curb=1.-abs(type-1.);
 float pavement=step(1.5,type);
 float channel=road*(1.-smoothstep(.34-width*.5,.34+width*.5,st.y));
 bool harbour=point.x>24000.;
 float row=floor(max(0.,st.y-.17)/.57);
 // Lay alternate courses in a running bond. All measurements are metres.
 float pitch=.65+.39*pick(vec2(row,3.7));
 vec2 size=mix(vec2(.17),vec2(.945,4.),curb);
 size=mix(size,vec2(pitch,.57),pavement);
 vec2 pos=st;
 pos.x+=pavement*mod(row,2.)*.45;
 pos.y=mix(pos.y,point.y+1.,curb);
 pos.y-=pavement*.17;
 vec2 cell=floor(pos/size);
 if(harbour && road>.5 && channel<.5){
    vec2 q=point.xz-vec2(24103.58,13212.95);
    pos=vec2(dot(q,vec2(.96,-.28)),dot(q,vec2(.28,.96)));
    size=vec2(.70,.35);
    pos.x+=.35*mod(floor(pos.y/.35),2.);
    cell=floor(pos/size);
 }
 vec2 gap=abs(fract(pos/size+.5)-.5)*size;
 float seam=min(gap.x,mix(gap.y,2.,curb));
 if(harbour && road>.5)width=max(.0001,max(fwidth(point.x),fwidth(point.z)));
 float aa=clamp(width*.44,.0008,.06);
 float close=1.-smoothstep(.025,.10,width);
 float joint=1.-smoothstep(.002-aa,.006+aa,seam);
 float bevel=1.-smoothstep(.004-aa,.015+aa,seam);
 float stone=curb+pavement+channel;
 if(harbour)stone=1.;
 vec2 world=point.xz-vec2(8880.,7040.);
 float grain=texture(maps,vec3(world/1.17,5.)).b-.5;
 float cloud=texture(maps,vec3(world/3.6,4.)).a-.5;
 vec3 paving=mix(vec3(.82,.77,.69),vec3(.7,.64,.55),curb);
 paving=mix(paving,vec3(.565,.527,.487),channel);
 if(harbour && road>.5 && channel<.5){
    float k=pick(cell);
    paving=(k<.25?vec3(190.,185.,177.):k<.5?vec3(176.,171.,163.):k<.75?vec3(204.,199.,192.):vec3(185.,180.,170.))/255.;
 }
 paving*=1.+.10*(pick(cell)-.5)+grain*.055+cloud*.034;
 paving*=1.-(.37*joint+.11*bevel)*close;
 float edge=1.-smoothstep(.0,.25,st.y);
 vec3 rgb=mix(vec3(.608,.612,.639)*(1.+.031*grain+.012*cloud),paving,stone);
 if(point.x>10642. && point.x<10753. && road>.5){
    float worn=1.-smoothstep(.20,.58,abs(abs(st.y-3.)-.81));
    vec2 patch1=abs(point.xz-vec2(10710.9,6864.))-vec2(2.,.8);
    vec2 patch2=abs(point.xz-vec2(10702.3,6869.7))-vec2(2.,.8);
    float patch=1.-smoothstep(-aa,aa,min(max(patch1.x,patch1.y),max(patch2.x,patch2.y)));
    float tone=(1.-.07*worn)*(1.-.18*patch)*(1.+.061*grain+.037*cloud);
    rgb=mix(vec3(182.,181.,176.)*tone/255.,paving,channel);
    float drain=abs(mod(st.x+3.8,18.)-9.);
    float metal=(1.-smoothstep(.323-aa,.323+aa,drain))*(1.-smoothstep(.121-aa,.121+aa,abs(st.y-.171)));
    float slots=(1.-smoothstep(.016-aa,.016+aa,abs(fract(drain/.067)-.5)*.067))*(1.-smoothstep(.079,.093,abs(st.y-.171)));
    rgb=mix(rgb,vec3(.36,.35,.34)*(1.-.73*slots),metal);
 }
 if(point.x>7744. && point.x<7804. && road>.5)
    rgb=mix(vec3(.687,.681,.643)*(1.+.055*grain+.045*cloud),paving,channel);
 if(point.x<6000.){
    float sand=1.+.066*grain+.044*cloud;
    vec3 kind=mix(vec3(.667,.637,.571)*sand,paving,channel);
    rgb=mix(kind,paving*(1.+.155*(pick(cell+3.2)-.5)),max(curb,pavement));
 }
 if(point.x>10078. && point.x<10124. && road>.5)rgb=mix(vec3(.69,.654,.583)*(1.+.078*grain+.069*cloud),paving,channel);
 if(COLOR.g>.8)rgb=vec3(1.14,1.11,1.058);
 if(COLOR.b>.2){
    vec2 local=point.xz-vec2(10708.,6873.);
    vec2 tile=vec2(dot(local,vec2(.987,.16)),dot(local,vec2(-.16,.987)));
    tile.x+=.39*mod(floor(tile.y/.4),2.);
    vec2 d=abs(fract(tile/vec2(.78,.4)+.5)-.5)*vec2(.78,.4);
    float line=min(d.x,d.y);
    rgb=mix(vec3(.84,.744,.602),vec3(.92,.853,.739),step(.75,COLOR.b));
    rgb*=1.-.34*(1.-smoothstep(.004-aa,.008+aa,line))*close;
 }
 rgb*=1.-.13*edge*(1.-curb);
 vec3 n=normalize(face);
 float h=-stone*close*(bevel*.0028+joint*.0015)-channel*.006;
 vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);
 vec3 vn=normalize(mat3(VIEW_MATRIX)*n);
 vec3 u=cross(dy,vn),v=cross(vn,dx);
 float det=dot(dx,u);
 vec3 gradient=(u*dFdx(h)+v*dFdy(h))*sign(det)/max(abs(det),1e-7);
 NORMAL=normalize(vn-clamp(gradient,vec3(-.42),vec3(.42)));
 ALBEDO=pow(rgb,vec3(2.2))*vec3(.364,.411,.438);
 // Keep the stone midtones legible under the cobalt sky.
 ALBEDO*=mix(vec3(1.),vec3(1.,.87,.54),evening);
 EMISSION=vec3(.019,.014,.012)*evening*rgb;
 // A horizontal street catches more sky and less direct sun than
 // the west-facing plaster. Fade the colour split with the weather.
 if(!harbour){
    float blend=1.-smoothstep(38.,57.,length(point.xz-vec2(8886.,7043.)));
    vec3 fill=ALBEDO*mix(vec3(.255,.258,.348),vec3(.286,.262,.295),blend);
    float sand=pick(floor(world*73.))-.5;
    float weave=(1.-smoothstep(.017,.052,width))*sand+.5*grain;
    ALBEDO*=1.+blend*afternoon*road*(1.-channel)*(.14*weave+.037*cloud);
    ALBEDO*=mix(vec3(1.),mix(vec3(.61,.64,.76),vec3(.66,.645,.69),blend),afternoon);
    EMISSION+=fill*afternoon;
 }
 if((point.x>10642. && point.x<10753.) || (point.x>7744. && point.x<7804.)){
    ALBEDO*=vec3(1.255,1.17,.873);
    EMISSION+=rgb*afternoon*vec3(.133,.10,.052);
 }
 if(point.x>7744. && point.x<7804. && COLOR.g<.8){
    // Return to the village paving over the final two bays.
    vec2 margin=min(point.xz-vec2(7745.,4996.),vec2(7803.,5074.)-point.xz);
    float tie=smoothstep(0.,16.,min(margin.x,margin.y));
    vec3 outside=mix(vec3(.101,.091,.072),vec3(.031,.031,.029),road);
    ALBEDO=mix(outside,ALBEDO,tie);
    EMISSION*=tie;
 }
 if(point.x<6000.){
    // Follow the through road past the side street. A rectangular fade
    // across the bend darkened one pavement and the white crossing marks.
    float tie=smoothstep(1.,26.,min(point.z-5784.,5928.-point.z));
    float marking=step(.8,COLOR.g);
    vec3 outside=mix(vec3(.31,.195,.096),vec3(.133,.131,.116),road);
    outside=mix(outside,vec3(.54,.49,.38),marking);
    ALBEDO=mix(outside,ALBEDO*vec3(1.13,1.074,.98),tie);
    EMISSION=(EMISSION+vec3(.121,.093,.044)*afternoon)*tie;
 }
 if(point.x>10078. && point.x<10124. && COLOR.g<.8){
    float tie=smoothstep(0.,13.,min(point.z-8586.,8711.-point.z));
    if(road>.5) tie=smoothstep(0.,23.,min(point.z-8586.,8711.-point.z));
    ALBEDO=mix(mix(vec3(.32,.24,.172),vec3(.031,.031,.029),road),ALBEDO,tie);
    EMISSION=(EMISSION+vec3(.089,.066,.037)*afternoon)*tie;
 }
 ROUGHNESS=.87;
 if(OUTPUT_IS_SRGB)ALBEDO=pow(ALBEDO,vec3(.4545));
 if(leaf_town>0.){
    vec3 a,b;
    mai_pair(rgb*255.,rgb*vec3(170.,177.,207.),rgb*vec3(76.,96.,139.),1.,a,b);
    ALBEDO=mix(ALBEDO,a,leaf_town*(1.-mai_cycle.y));
    EMISSION=mix(EMISSION,b,leaf_town);
 }
 DD_FINISH(hex_lin(rgb),n,1.,vec3(0.))
 if(storm_wet>0. || storm_amount>0.)storm_finish(point,n,normalize(CAMERA_POSITION_WORLD-point),false,rgb.r,ALBEDO,ROUGHNESS);
}
#ifdef DD_LIT
void light(){DD_LIGHT(dd_burley(NORMAL,LIGHT,VIEW,ROUGHNESS)*ATTENUATION*LIGHT_COLOR/PI)}
#endif
