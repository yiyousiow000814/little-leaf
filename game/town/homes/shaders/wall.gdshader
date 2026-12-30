shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
// Walls, stone and boards of the homes. UV in metres, UV2.x names the finish:
// 0 plaster, 1 rubble stone, 2 dressed stone, 3 painted iron, 4 brick, 5 boards. COLOR holds the square root of the pigment and the shade.
uniform sampler2D wood:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock:filter_linear_mipmap_anisotropic,repeat_enable;
varying flat int kind;
void vertex(){kind=int(UV2.x+.5);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.7);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void fragment(){
 vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);vec2 ux=dFdx(UV),uy=dFdy(UV);
 vec3 T=dx*uy.y-dy*ux.y,B=-dx*uy.x+dy*ux.x;float q=ux.x*uy.y-ux.y*uy.x<0.?-1.:1.;T=normalize(T*q+1e-9);B=normalize(B*q+1e-9);
 float px=max(length(ux),length(uy));
 vec3 b=texture(rock,UV*.9).rgb-.5;vec3 c=COLOR.rgb*COLOR.rgb;vec2 n2=vec2(0.);float lum=1.,ao=COLOR.a;
 if(kind==0){ // hand-floated plaster: broad, shallow passes of the float and a fine grain
  float e=.03;vec2 p=UV*vec2(1.5,2.1);float w=vn(p)*.65+vn(p*2.7+4.)*.35;
  n2=vec2(w-(vn(p+vec2(e*1.5,0.))*.65+vn((p+vec2(e*1.5,0.))*2.7+4.)*.35),w-(vn(p+vec2(0.,e*2.1))*.65+vn((p+vec2(0.,e*2.1))*2.7+4.)*.35))*.32;
  n2+=b.xy*.13;lum=1.+(w-.5)*.055+b.z*.10+(vn(UV*.35)-.5)*.045;
 }else if(kind==1||kind==4){ // stones or bricks laid in courses
  float ch=kind==1?.235:.075,cw=kind==1?.40:.25,row=floor(UV.y/ch);
  float sh=kind==1?h(vec2(row,3.))*.4:mod(row,2.)*.125;float x=(UV.x+sh)/cw,id=floor(x);
  float l=id+(kind==1?(h(vec2(id,row))-.5)*.44:0.),r=id+1.+(kind==1?(h(vec2(id+1.,row))-.5)*.44:0.);
  if(x<l){id-=1.;r=l;l=id+(h(vec2(id,row))-.5)*.44;}else if(x>r){id+=1.;l=r;r=id+1.+(h(vec2(id+1.,row))-.5)*.44;}
  vec2 lo=vec2((x-l)*cw,fract(UV.y/ch)*ch),hi=vec2((r-x)*cw,ch-lo.y);float wob=kind==1?(vn(UV*9.)-.5)*.014:0.;
  float ex=min(lo.x,hi.x)+wob,ey=min(lo.y,hi.y)+wob*.7,j=kind==1?.011:.005,s=kind==1?.030:.008;
  float d=min(ex,ey);if(kind==1)d=min(d,length(max(vec2(0.),vec2(.045)-vec2(ex,ey)))>.0?.045-length(max(vec2(0.),vec2(.045)-vec2(ex,ey))):d);
  float face=smoothstep(j-.003-px*.5,j+.005+px*.5,d);float fade=1.-smoothstep(.03,.09,px/ch*.5);
  float id2=h(vec2(id*1.7+3.,row*2.3));
  vec3 st=c*(1.+(id2-.5)*(kind==1?.20:.24))*mix(vec3(1.),vec3(1.05,1.,.92),h(vec2(id,row+9.))-.3);
  c=mix(c,mix(kind==1?vec3(.60,.53,.43)*.72:vec3(.70,.64,.55)*.8,st,face),fade);
  float round_=1.-smoothstep(j,j+s,ex),ry=1.-smoothstep(j,j+s,ey);
  n2=fade*face*vec2(round_*(lo.x<hi.x?-1.:1.),ry*(lo.y<hi.y?-1.:1.))*.55+b.xy*.45;lum=1.+b.z*.30;ao*=mix(1.,mix(.72,1.,face),fade);
 }else if(kind==2){n2=b.xy*.16;lum=1.+b.z*.16;}
 else if(kind==6){ // paving slabs, three widths in staggered courses
  float cw=.52,row=floor(UV.y/cw),x=UV.x/.78+h(vec2(row,5.))*.7,id=floor(x);vec2 e=vec2(min(fract(x),1.-fract(x))*.78,min(fract(UV.y/cw),1.-fract(UV.y/cw))*cw);
  float d=min(e.x,e.y),near=1.-smoothstep(.02,.09,px),j=1.-smoothstep(.004,.010+px*.7,d);float t=h(vec2(id,row));
  lum=1.+near*((t-.5)*.13-j*.42)+b.z*.16*near+(vn(UV*.45)-.5)*.09;c*=mix(vec3(1.),vec3(1.03,1.,.94),(h(vec2(row,id))-.3)*near);
  n2=near*(b.xy*.18+vec2((fract(x)<.5?-1.:1.)*(1.-smoothstep(.006,.022,e.x)),(fract(UV.y/cw)<.5?-1.:1.)*(1.-smoothstep(.006,.022,e.y)))*.22);
 }else if(kind==8){ // inside of a clipped hedge: small leaves over each other, the gaps dark
  float best=9.,tone=0.;vec2 dir=vec2(0.);
  for(int L=0;L<2;L++){vec2 p=UV*(L==0?21.:27.)+float(L)*7.3,g=floor(p);
   for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){vec2 o=g+vec2(float(i),float(j)),q=o+vec2(h(o),h(o+17.))-p;float a=h(o+31.)*6.28;q=vec2(q.x*cos(a)+q.y*sin(a),(q.y*cos(a)-q.x*sin(a))*1.9);float d=length(q)+float(1-L)*.10;if(d<best){best=d;tone=h(o+5.);dir=q;}}}
  float near=1.-smoothstep(.012,.05,px),in_=1.-smoothstep(.45,.80,best);float k=mix(.42,in_*(.35+.65*tone),near);
  c=mix(vec3(.022,.058,.038),mix(vec3(.070,.155,.060),vec3(.155,.270,.085),tone*.7),k);n2=dir*.35*near*in_;ao=mix(ao*.6,ao,k);
 }else if(kind==7){float x=UV.x/.95,e=min(fract(x),1.-fract(x))*.95,near=1.-smoothstep(.02,.09,px);lum=1.+near*((h(vec2(floor(x),2.))-.5)*.12-.40*(1.-smoothstep(.004,.010+px*.7,e)))+b.z*.18;n2=b.xy*.22*near;}
 else if(kind==5){vec3 a=texture(wood,UV*vec2(.5,2.)).rgb-.5;n2=a.xy*.5;lum=1.+a.z*.4;float s=.12,y=fract(UV.y/s)*s,e=min(y,s-y);float k=1.-smoothstep(.002,.006+px,e);k*=1.-smoothstep(.01,.03,px);lum*=1.-.55*k;lum*=1.+(h(vec2(floor(UV.y/s),1.))-.5)*.10;}
 vec3 n=normalize(NORMAL+T*n2.x+B*n2.y);vec3 wn=(INV_VIEW_MATRIX*vec4(n,0.)).xyz;
 c*=lum*(kind==0?.74:.84);ALBEDO=c*(kind==0?.295:.34);EMISSION=c*(kind==0?vec3(1.12,1.05,.96):vec3(1.))*mix(vec3(.80,.74,.74),vec3(1.),ao)*shade_light(wn)*mix(.42,1.,ao)*(kind==0?1.10:1.);
 NORMAL=n;ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);DIFFUSE_LIGHT+=smoothstep(.02,.45,n)*ATTENUATION*LIGHT_COLOR/PI;}
