shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform vec3 base;
uniform float angle;
uniform sampler2D grain: filter_linear_mipmap, repeat_enable;
uniform int kind;
uniform int site_id = 0;
uniform float seconds;
uniform float dusk;
varying vec3 p;
varying vec3 face;
uniform float flag_offset=6.015;
void vertex(){
 vec3 t=VERTEX-base;
 mat2 m=mat2(vec2(cos(angle),-sin(angle)),vec2(sin(angle),cos(angle)));
 p=vec3(m*t.xz,t.y);
 face=vec3(m*NORMAL.xz,NORMAL.y);
 if(kind==3){
  float u=clamp((p.x+flag_offset)/1.05,0.,1.);
  float v=(p.z-5.60)/.70;
  float wave=u*6.2-seconds*3.3+.39*sin(1.66*seconds)+.57*v;
  float gust=.80+.18*sin(seconds*1.97);
  float flutter=gust*u*(.178*sin(wave)+.044*sin(wave*1.87+v*1.45));
  VERTEX.xz+=mat2(vec2(cos(angle),sin(angle)),vec2(-sin(angle),cos(angle)))*vec2(-.082*u*u,flutter);
  VERTEX.y+=u*(-.107+.054*cos(wave-.8)+.021*sin(wave*2.1-v));
 }
 if(kind==4)VERTEX.x+=.035*cos(1.6*seconds+3.*p.x)*max(0.,2.55-p.z);
 if(kind==16)VERTEX.y-=.049*(.5-.5*cos(seconds*4.71239));

}
float speck(vec2 st){return texture(grain,st/512.).r;}
float coral_blocks(vec2 st){
 vec2 uv=st*vec2(2.6,3.8);
 uv+=.043*vec2(speck(st*17.),speck(st*19.));
 vec2 cell=floor(uv);
 vec2 near=vec2(2.);
 float tone=0.;
 for(int i=-1;i<=1;i++){
  for(int j=-1;j<=1;j++){
   vec2 c=cell+vec2(float(i),float(j));
   vec2 q=c+.15+.69*vec2(speck(c*32.),speck(17.*c+8.))-uv;
   float r=length(q);
   if(r<near.x){near.y=near.x;near.x=r;tone=speck(c*15.);}
   else near.y=min(near.y,r);
  }
 }
 float edge=smoothstep(.017,.102,near.y-near.x);
 return mix(.831,.943+.117*tone,edge)+.069*sin(edge*3.14);
}
void fragment(){
 vec3 col=COLOR.rgb;
 vec3 a=abs(face);
 vec2 q=a.x>a.y?p.yz:p.xz;
 if(a.z>.81)q=p.xy;
 float noise=texture(grain,q*.008).r;
 float fibre=texture(grain,q*vec2(.004,.059)).r;
 float puddle=0.;
 float wear=.062*(noise-.5);
 if(kind==1){
  vec2 dir=normalize(face.xy+vec2(.0001));
  float u=dot(p.xy,vec2(dir.y,-dir.x));
  float v=p.z;
  if(site_id==2324)u=atan(p.y+5.,p.x)*4.;
  float w=texture(grain,vec2(u*.091,v*.0059)).r;
  float band=fract(3.45*v+.36*w+.39*noise+.061*sin(u*4.));
  wear=.51*(w-.5)+.195*(noise-.5)-.032*exp(-band*7.);
  NORMAL=normalize(NORMAL+vec3(dFdx(w),dFdy(w),0.)*.36);
 }
 if(kind==3){
  float u=(p.x+flag_offset)/1.05;
  float phase=u*6.2-seconds*3.3+.39*sin(seconds*1.66)+.57*(p.z-5.60)/.70;
  wear=.023*(noise-.5)+.095*u*cos(phase)+.026*u*sin(phase*1.87+1.45*(p.z-5.60)/.70);
 }
 if(site_id==12108 || (kind==1 && site_id==0)){
  if(!FRONT_FACING)NORMAL=-NORMAL;
  float pores=speck(q*56.);
  float relief=0.;
  if(kind==8){
   float limestone=coral_blocks(q);
   col*=limestone*(.78+.22*smoothstep(0.,.64,3.21-p.z));
   wear=.081*(noise-.5)+.104*(pores-.5)-.11*smoothstep(.7,.9,pores)-.21*exp(-p.z*5.);
   relief=limestone+.14*pores;
  }else if(kind==9 || kind==10){
   float woodgrain=speck(vec2(q.x*3.,q.y*82.+sin(q.x*3.+8.*q.y)*.51+noise*3.));
   wear=.221*(woodgrain-.5)+.14*(noise-.5)+.066*(pores-.5);
   relief=woodgrain*.45;
   if(kind==9 && a.z>.87){
    float x=abs(p.x);float y=-p.y;
    float bleached=min(length(p.xy*vec2(.61,1.)),length((p.xy+vec2(0.,2.81))*vec2(.82,1.35)));
    col*=1.+.043*(1.-smoothstep(.07,.8,bleached+.16*noise));
    float wall=min(4.35-x,min(8.05-y,y-.35+(1.-smoothstep(.8,1.3,x))));
    float run=clamp(y-3.04,0.,1.59);
    float keel=length(vec2(x-min(.70,run*.663),y-clamp(y,3.04,6.39)));
    float shelf=max(3.92-x,max(1.31-y,y-(p.x<0.?6.9:5.26)));
    float seat=length(p.xy-vec2(-2.92,-2.15))-.29;
    float counter=max(abs(p.x-2.6)-.16,abs(y-3.43)-.81);
    float edge=min(min(wall,keel),min(min(shelf,seat),counter));
    col*=.68+.32*smoothstep(-.18,.46,edge+.065*(noise-.5));

    col=mix(col,vec3(.89,.788,.644),step(.446,abs(fract((y-.35)/.22)-.5))*.37*smoothstep(.48,.79,pores));
    float ring=length(p.xy-vec2(-2.92,-2.15));
    col*=1.-.31*(1.-smoothstep(.012,.051,abs(ring-.697+.042*noise)))*smoothstep(.26,.69,woodgrain);
    vec2 box_d=abs(p.xy-vec2(1.15,-7.76))-vec2(.826,.266);
    col*=.53+.47*smoothstep(.0,.17,length(max(vec2(0.),box_d)));
    vec2 drop=p.xy-vec2(1.27,-7.293);
    float wet=min(length(drop*vec2(.68,1.39)),length((drop-vec2(.48,.092))*vec2(.94,1.41))+.12);
    wet+=.142*(noise-.5)+.056*(woodgrain-.5);
    puddle=1.-smoothstep(.11,.32,wet);
    col*=1.-.29*(1.-smoothstep(.2,.332,wet));
    col*=1.-.09*puddle;
   }
   if(kind==10)col=mix(col,vec3(.68,.50,.31),.74*smoothstep(.712,.9,woodgrain*.63+.37*noise));
  }else if(kind==26){
   float knots=speck(q*vec2(1.4,9.));
   float vein=speck(vec2(q.x*3.,q.y*62.+knots*3.+sin(q.x*5.)*.45));
   wear=.14*(noise-.5)+.16*(vein-.5)+.08*(pores-.5);
   relief=vein*.25;
  }else if(kind==1){
   float strand=a.x>a.y?p.y:p.x;
   float straw=speck(vec2(strand*158.,p.z*6.))+speck(q*7.)*.41;
   wear=.29*(straw-.709)+.131*(noise-.5);
   relief=straw*.25;
  }

  NORMAL=normalize(NORMAL+vec3(dFdx(relief),dFdy(relief),0.)*.47);
 }
 else{
  if(!FRONT_FACING)NORMAL=-NORMAL;
  float grit=speck(q*81.);
  float tooth=speck(q*23.);
  float relief=0.;
  if(kind==18){
   wear=.119*(noise-.5)+.072*(grit-.5)+.059*(tooth-.5);
   relief=.22*tooth+.17*grit;
  }else if(kind==19){
   float v=speck(q*vec2(3.,92.)+vec2(0.,2.*noise+sin(q.x*3.8)));
   wear=.177*(v-.5)+.1*(noise-.5)+.062*(grit-.5);
   relief=.32*v;
  }else if(kind==11){
   vec2 s=vec2(p.x,-p.y);
   float spill=min(length(s-vec2(-4.35,.89)),min(length(s-vec2(-2.75,.91)),length(s-vec2(4.2,.96))));
   float dust=1.-smoothstep(.23,.89,spill+.34*(tooth-.5)+.14*noise);
   col=mix(col,vec3(.991,.949,.88),dust*(.14+.49*grit));
   wear=.105*(noise-.51)+.09*(grit-.5);
   relief=grit*.2;
  }else if(kind==12){
   wear=.083*(noise-.5)+.13*(grit-.51)-.24*exp(-3.*p.z);
   relief=grit*.21;
  }else if(kind==13){
   float r=length(p.xy+vec2(0.,5.));
   col*=1.-.18*smoothstep(4.1,4.69,r);
   wear=.17*(grit-.5)+.14*(noise-.5)+.21*(tooth-.5)+.17*smoothstep(.75,.93,grit);
   relief=grit*.51+tooth*.32;
  }else if(kind==14){
   float faceval=coral_blocks(q*1.23);
   wear=.25*(noise-.5)+.26*(grit-.5)-.21*smoothstep(.7,.93,grit);
   relief=.45*faceval+.33*grit;
  }else if(kind==15){
   wear=.16*(noise-.5)+.19*(grit-.5);
   col*=1.-.35*smoothstep(2.4,3.1,p.z);
  }else if(kind==7 || kind==6){
   col*=.951+.081*tooth;
   wear=.034*sin(p.z*23.+noise*3.);
  }else if(kind==26 || kind<0){
   float vein=speck(q*vec2(3.,68.)+vec2(0.,2.*noise+sin(q.x*3.8)));
   wear=.18*(vein-.5)+.097*(noise-.5)+.074*(grit-.5);
   relief=.37*vein;
  }
  NORMAL=normalize(NORMAL+vec3(dFdx(relief),dFdy(relief),0.)*.39);
 }
 if(kind==20 || kind==27){
  float fold=sin(q.x*14.+1.6*sin(q.y*3.3)+noise*2.);
  wear=.042*fold+.069*(speck(q*110.)-.5);
  NORMAL=normalize(NORMAL+.16*vec3(dFdx(fold),dFdy(fold),0.));
 }else if(kind==21){
  wear=.037*(noise-.5)+.032*(fibre-.5);
 }else if(kind==22 || kind==23 || kind==25 || kind==28){
  wear=.014*(noise-.5);
 }else if(kind==24){
  float pores=speck(q*52.);
  wear=.162*(noise-.5)+.115*(pores-.5);
  if(site_id==2488 && p.x>5.75 && a.z>.85){
   float wet=min(length(p.xy-vec2(8.,-4.4)),length(p.xy-vec2(8.,-6.4)));
   puddle=.64*(1.-smoothstep(.55,1.5,wet+.46*(noise-.5)));
   col*=1.-.32*puddle;
  }
 }
 col=clamp(col*(1.+wear),vec3(.01),vec3(1.));
 ALBEDO=pow(col,vec3(2.2));
 ROUGHNESS=kind==6?.24:mix(.79,.355,puddle);
 SPECULAR=kind==6?.62:mix(.19,.78,puddle);
 if(kind==12)EMISSION=ALBEDO*vec3(.085,.06,.037);
 if(kind==22){METALLIC=.62;ROUGHNESS=.31;SPECULAR=.46;}
 if(kind==23){ROUGHNESS=.245;SPECULAR=.45;}
 if(kind==25){METALLIC=.84;ROUGHNESS=.09;SPECULAR=.74;}
 if(kind==27){EMISSION=ALBEDO*.34;}
 if(kind==17)EMISSION=ALBEDO*(2.13+.58*sin(seconds*3.64+p.x*9.)+.35*cos(seconds*5.14+p.y*13.));
 if(kind==2)EMISSION=ALBEDO*(1.63+.29*sin(seconds*6.+p.x*8.));
 if(kind==7 || kind==6)EMISSION=ALBEDO*(kind==7?.274+.52*dusk:.095);
 if(kind==15){
  METALLIC=.78;
  ROUGHNESS=.27;
  EMISSION=vec3(1.,.23,.044)*(.28+.055*sin(seconds*4.))*(1.-smoothstep(2.37,2.88,p.z));
 }
}
