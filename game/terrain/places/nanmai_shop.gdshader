shader_type spatial;
render_mode cull_disabled, specular_disabled, ambient_light_disabled;
uniform float evening=0.;
#include "res://town/relative.gdshaderinc"
#include "res://look/palette.gdshaderinc"
varying vec3 pos;
float rand_cell(vec2 pt) {
 vec3 q=fract(pt.xyx*vec3(.1031,.103,.0973));
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
void vertex(){
 pos=VERTEX;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 int kind=int(round(COLOR.a*10.));
 vec3 base=pow(clamp(COLOR.rgb,vec3(0.),vec3(1.)),vec3(2.2));
 if(!FRONT_FACING)NORMAL=-NORMAL;
 if(kind==2 || kind==4 || kind==10){
    vec2 pitch=kind==2 ? vec2(.24,.085) : (kind==10 ? vec2(.5,.665) : vec2(.64,.17));
    vec2 q=UV/pitch;
    vec2 aa=clamp(fwidth(q)*pitch,.0001,.038);
    if(kind!=10)q.x+=.5*mod(floor(q.y),2.);
    vec2 edge=(.5-abs(fract(q)-.5))*pitch;
    float joint=kind==2?.004:.005;
    vec2 line=1.-smoothstep(vec2(joint)-aa*.57,vec2(joint)+aa*.57,edge);
    base*=.89+.2*rand_cell(floor(q));
    vec3 grout=kind==2 ? vec3(1.,.935,.778) : vec3(.17,.146,.12);
    base=mix(base,grout,max(line.x,line.y));
 }
 if(kind==1){
    base*=.926+.135*rand_cell(floor(UV*vec2(123.,.53)));
 }
 if(kind==6)base*=.65+.6*rand_cell(floor(UV*vec2(127.,181.)));
 if(kind==7){
    float rim=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),3.);
    base+=vec3(.092,.079,.058)*rim;
    base+=vec3(.18,.16,.12)*pow(max(dot(NORMAL,normalize(vec3(-.43,.21,.88))),0.),36.);
 }
 if(kind==8)base*=1.11;
 vec3 lamps=vec3(0.);
 if(kind==5){
    float dz=abs(dot(pos.xz,vec2(.4192,.9079))-.4)-.71;
    float falloff=1./(1.+2.7*dot(vec2(dz,pos.y-2.06),vec2(dz,pos.y-2.06)));
    lamps=base*(pos.y>1.97 && dot(pos.xz,vec2(.9079,-.4192))>4.9 ? 1.22 : .24+.68*falloff);
 }
 {
    base*=vec3(1.,1.,1.04);
    vec3 local=vec3(dot(pos.xz,vec2(.9079,-.4192)),pos.y,dot(pos.xz,vec2(.4192,.9079)));
    if(kind==2 || kind==4){
       float sheltered=1.-smoothstep(1.69,1.8,abs(local.z-.4+(2.77-local.y)*.28));
       float eave=smoothstep(2.18,2.74,local.y);
       float canopy=smoothstep(.81,1.07,local.y)*sheltered*step(4.8,local.x);
       base*=mix(vec3(1.),vec3(.56,.56,.66),max(canopy,eave));
       base*=.71+.40*smoothstep(.34,1.5,pos.y);
    }
    if(kind==9){
       float course=pos.y+((local.x<4. && local.z>7.045)?.13:0.);
       float seam=abs(mod(course+.058,.282)-.141);
       base*=vec3(.93,.95,1.)*(.68+.32*smoothstep(-.1,.64,local.y));
       if(course<.806)base*=1.-.42*smoothstep(.109,.133,seam);
    }
    if(kind==6)base*=.84;
    if(kind==9 && local.x>5.6 && local.y<.78)base*=vec3(.85,.85,.92);
    if(kind==2 && abs(local.z)>4.1 && abs(local.x)>4.5)
       base*=.91+.09*smoothstep(.03,.18,min(abs(abs(local.x)-4.79),abs(abs(local.z)-4.24)));
    if(local.z<-.8 && local.z>-2.55 && local.x>5.12 && local.x<6.12 && local.y<.72){
       base*=.51+.56*smoothstep(.0,.48,local.y);
    }
    if(local.x>6.11 && local.x<7.86 && local.z>4.79 && local.z<7.16 && local.y<1.13){
       base*=vec3(.96,1.0,1.14)*(.64+.39*smoothstep(-.12,.5,local.y));
    }
    if(kind==1)base*=local.y>2.67 && abs(local.x)<5.14 && abs(local.x)>5.08 ? 1.17 : 1.02;
    if(kind==10)base*=vec3(1.03,1.02,1.);
    if(local.z>4.5 && local.y<2.74 && abs(local.x)<5.2){
       float fascia=smoothstep(1.86,2.19,local.y);
       base*=mix(vec3(.92,.91,.93),vec3(.44,.46,.62),fascia);
    }
    if(local.z>4.53 && local.y<=2.61 && kind==2)base*=vec3(.89,.88,.89);
    if(local.x>5.09 && local.x<5.17 && local.y>2.67){
       float end=min(7.01-.422*abs(local.z),10.378-1.616*abs(local.z));
       base*=mix(vec3(.36,.37,.50),vec3(1.),smoothstep(.12,.44,end-local.y));
    }
    if(local.x>5.17 && local.y<.17 && abs(local.z-.4)<1.05){
       base*=.9+.10*rand_cell(floor(local.xz*19.));
    }
    if(local.x>5.05 && local.x<6.6 && local.y<.1 && abs(local.z-.4)<1.)base*=.72;
 }
 // Material pigments are sRGB. Restore the working space once after
 // applying the local linear occlusion and mortar detail.
 vec3 pigment=clamp(base,vec3(0.),vec3(1.));
 vec3 indirect=mix(vec3(.69,.665,.75),vec3(.14,.19,.344),evening);
 EMISSION=out_lin(pigment*indirect*indirect+lamps*.89);
 ALBEDO=out_lin(pigment)*(OUTPUT_IS_SRGB?.31:.58);
 ROUGHNESS=.88;
}
void light(){
 float lit=two_tone(NORMAL,LIGHT)*ATTENUATION;
 if(LIGHT_IS_DIRECTIONAL){
    DIFFUSE_LIGHT+=min(LIGHT_COLOR/PI,vec3(1.)) * lit;
 }else{
    DIFFUSE_LIGHT+=LIGHT_COLOR*max(0.,dot(NORMAL,LIGHT))*ATTENUATION/PI;
 }
}
