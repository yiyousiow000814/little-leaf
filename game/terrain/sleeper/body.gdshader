shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://town/relative.gdshaderinc"
// 火车外壳，一列一种材料。COLOR.rgb 颜色，COLOR.a 角落的暗；UV.x 材料(0漆 2木布 3橡胶铁 4金属 5灯 6深色亮板 7门厅里面)，UV.y 哪一组灯(1前 2尾 3门窗 4外门边)
uniform vec3 sky:source_color=vec3(.80,.86,.95);
uniform vec3 ground:source_color=vec3(.66,.62,.58);
uniform vec3 shade_tint=vec3(.90,.88,1.0);
global uniform float train_lamp;
uniform vec4 lamps=vec4(.35,.25,.1,0.);
varying vec3 wn;varying vec3 vd;varying vec3 cp;varying flat vec2 id;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
void vertex(){NORMAL=normalize(NORMAL+vec3(0.013,0.017,0.011)); // 同一个面上正反两个法线中间会变成零，那一点会发白
	wn=MODEL_NORMAL_MATRIX*NORMAL;cp=VERTEX;id=UV;vd=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-CAMERA_POSITION_WORLD;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 vec3 n=dot(wn,wn)>1e-6?normalize(wn):vec3(0.,1.,0.);if(!FRONT_FACING)n=-n;vec3 V=normalize(vd);int k=int(id.x+.5);vec3 a=COLOR.rgb;float ao=smoothstep(.05,.85,COLOR.a);
 float up=.5+.5*n.y;vec3 amb=mix(ground,sky,smoothstep(.0,.85,up))*mix(vec3(.52,.46,.62),vec3(1.),ao);
 float ndv=clamp(-dot(n,V),0.,1.);
 // 走远路的车：下边一点点灰，边是一块一块的
 if(k==0){float nn=n3(cp*vec3(2.2,5.,2.))*.6+n3(cp*9.)*.4;float d=smoothstep(0.,.05,-.52+(nn-.5)*.30-cp.y)*.28;a=mix(a,vec3(.42,.38,.33),d);}
 // 木头：平的地方是一条一条窄木板，竖的地方木纹往上长；颜色保持暖
 vec3 warm=vec3(1.);
 if(k==2){warm=vec3(1.10,1.0,.84);if(abs(n.y)>.5){float z=cp.z/.11;float b=floor(z);float w=fract(z);float px=max(fwidth(z),.0005);a*=mix(.94,1.05,h3(vec3(b,3.,7.)))*mix(.96,1.03,n3(vec3(cp.x*2.,cp.z*70.,b)));a*=mix(1.,.62,(1.-smoothstep(.03,.03+px,min(w,1.-w)))*clamp(1.-px*2.5,0.,1.));}
  else a*=mix(.95,1.04,n3(cp*vec3(60.,1.6,60.)));}
 vec3 e=a*shade_tint*warm*amb*(k==2?.72:.60);vec3 al=a*mix(.72,1.,ao);
 if(k==0)e+=smoothstep(.70,.84,1.-ndv)*smoothstep(-.2,.4,n.y)*sky*.07;
 vec3 r=reflect(V,n);
 if(k==4){vec3 m=mix(vec3(.24,.22,.28),vec3(.62,.58,.58),smoothstep(-.8,-.1,r.y));m=mix(m,vec3(1.05,1.,.94),smoothstep(-.02,.06,r.y));m=mix(m,vec3(.55,.68,.86),smoothstep(.2,.65,r.y));e=a*m*sky*mix(.5,1.,ao);al=a*.3;}
 if(k==6 && !FRONT_FACING) e+=train_lamp*vec3(.066,.086,.078);
 if(k==6){float f=pow(1.-ndv,3.);e+=sky*(.05+.35*f)*smoothstep(-.05,.15,r.y);}
 if(k==7){e=a*shade_tint*(sky*.40*mix(.6,1.,ao)+vec3(1.,.82,.60)*train_lamp*1.05*mix(.55,1.,ao)*(.72+.28*smoothstep(-.2,2.4,cp.y)));al=a*.5;}
 if(k==5){int g=int(id.y+.5);float on=g>0?lamps[g-1]:0.;e=a*(.55*sky+on*2.6);al=a*.4;}
 if(isnan(e.r+e.g+e.b)||isinf(e.r+e.g+e.b))e=a*.5;
 ALBEDO=al*.37;EMISSION=clamp(e,vec3(0.),vec3(4.));ROUGHNESS=1.;NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);
}
void light(){float l=dot(NORMAL,LIGHT);float t=smoothstep(.10,.17,l);DIFFUSE_LIGHT+=t*(.88+.12*smoothstep(.55,.62,l))*smoothstep(.12,.88,ATTENUATION)*LIGHT_COLOR/PI;}
