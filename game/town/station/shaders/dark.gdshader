shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled,unshaded;
#include "res://town/station/shaders/light.gdshaderinc"
vec3 hs(vec3 a){return vec3(a.x,-a.z,a.y);} // 房子坐标：x 往右，y 往屋里，z 往上
varying vec3 lp;varying vec3 le;uniform float shop=0.;
void vertex(){lp=hs(VERTEX);le=hs((inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD,1.)).xyz);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){ // 从窗外看进去的那间卧室：暗，靠窗亮一点
 // The exterior-only room proxy must never occlude the real upstairs view.
 if(le.y>0.) discard;
 vec3 d=normalize(lp-le);vec3 lo=vec3(-4.5,.38,-.85),hi=vec3(1.6,4.88,1.92);if(shop>.5){lo=vec3(-3.05,.38,0.);hi=vec3(3.05,4.88,2.98);}
 vec3 t3=max((lo-lp)/d,(hi-lp)/d);float t=min(t3.x,min(t3.y,t3.z));vec3 p=lp+d*t;float deep=(p.y-.4)/4.5;
 vec3 c;
 if(t==t3.z){c=d.z>0.?vec3(.66,.60,.50):vec3(.52,.38,.25);}
 else{c=vec3(.80,.74,.62);if(t==t3.y){vec2 q=abs(vec2(p.x+2.6,p.z-.22))-vec2(.47,1.07);if(max(q.x,q.y)<0.)c=vec3(.36,.25,.17);
  vec2 k=abs(vec2(p.x-.15,p.z-.75))-vec2(.34,.24);float m=max(k.x,k.y);if(m<0.)c=m>-.045?vec3(.40,.27,.16):vec3(.42,.52,.50);}}
 if(shop>.5){
  if(t!=t3.z){c=p.z<.95?vec3(.40,.55,.50):vec3(.86,.80,.68);if(p.z>.93&&p.z<.98)c=vec3(.40,.28,.18);}
  if(t==t3.y){ // 靠里的墙：木架、一格一格的瓜果
   float x=p.x+3.05,cx=fract(x/.62),id=floor(x/.62),row=floor((p.z-.55)/.50),fz=fract((p.z-.55)/.50);
   if(p.z>.50&&p.z<2.05&&x<5.6){
    c=vec3(.50,.36,.24)*(.55+.45*smoothstep(1.,.35,fz));
    if(cx<.05||fz<.09)c=vec3(.62,.43,.26);
    else{vec2 g=vec2((cx-.05)*4.6,(fz-.09)*4.4);vec2 f=fract(g+vec2(mod(floor(g.y),2.)*.5,0.))-.5;float hgt=1.9+.5*sin(id*2.3+row);
     if(g.y<hgt&&length(f)<.49){float h=fract(sin(id*12.9+row*47.3)*437.5);vec3 k=h<.2?vec3(.86,.40,.16):h<.4?vec3(.80,.70,.22):h<.6?vec3(.42,.62,.26):h<.8?vec3(.74,.22,.18):vec3(.46,.28,.52);c=k*(.72+.5*smoothstep(-.4,.5,f.y-f.x*.5));}}}
  }
 }
 c*=mix(vec3(.36,.28,.22),vec3(.105,.075,.075),smoothstep(0.,1.,deep))*(shop>.5?vec3(1.9,1.8,1.6):vec3(1.));
 float lit=step(.45,fract(sin(dot(floor(MODEL_MATRIX[3].xz*3.),vec2(12.98,78.2)))*437.5))*(1.-shop);   // 天黑以后一半多的房间亮着灯
 ALBEDO=c*day_sky+c*vec3(6.2,3.6,1.7)*evening*lit;
}
