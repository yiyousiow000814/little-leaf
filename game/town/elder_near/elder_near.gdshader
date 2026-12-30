shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform sampler2D spray_map:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D bark_map:filter_linear_mipmap_anisotropic,repeat_enable;
uniform int mode;
uniform vec3 visitor=vec3(0.,-500.,0.);
uniform float daylight;
uniform float rain;
uniform float dusk;
uniform vec3 sun_dir;
varying vec3 world;
varying vec3 norm;
varying vec2 card;
varying flat float pick;
void vertex(){
 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
 int q=VERTEX_ID%4;
 card=vec2((q==1||q==2)?1.:0.,(q>=2)?0.:1.);
 pick=float((VERTEX_ID/4*7+VERTEX_ID/4/5)%8);
}
void fragment(){
 vec2 plane=world.xz + vec2(.43,.32)*world.y;
 float patch=textureLod(grain,plane/1700.,4.5).r;
 float d=textureLod(grain,plane/400.,3.5).r;
 float scale=texture(grain,plane/22.).r;
 float light=smoothstep(.3,.75,patch*.8+.17*d+.03*scale);
 vec3 c=pow(max(COLOR.rgb,vec3(.01)),vec3(2.18));
 if(!FRONT_FACING) NORMAL=-NORMAL;
 if(mode==2){
   ALBEDO=c;
   EMISSION=c*mix(.95,.34,daylight);
 }else if(mode==5){
   // 树皮贴图:红=高低 绿=每片的深浅 蓝=受光的边。COLOR.a=青苔
   vec2 bu=UV*vec2(.85,.42)+.05*vec2(texture(grain,UV*vec2(.11,.05)).r,0.);vec3 b=texture(bark_map,bu).rgb;vec3 b2=texture(bark_map,UV*vec2(.23,.10)+vec2(.31,.17)).rgb;
   vec2 dx=dFdx(UV),dy=dFdy(UV);float eye=length(CAMERA_POSITION_WORLD-world);float close=1.-smoothstep(30.,130.,eye);
   float lum=texture(grain,world.xz/3.1+world.y/2.7).r,fine=texture(grain,world.xz/.62+world.y/.55).r,wide=texture(grain,world.xz/19.+world.y/23.).r;
   float mossy=COLOR.a*.85+2.6*(wide-.5)+.16*(lum-.5)+.10*(.5-b.r);float mk=smoothstep(.56,.64,mossy);
   float ht=mix(b.r*.8+b2.r*.35,.55+.5*fine+.25*lum,mk);
   vec3 px=dFdx(VERTEX),py=dFdy(VERTEX),nn=normalize(NORMAL);vec3 r1=cross(py,nn),r2=cross(nn,px);float dt=dot(px,r1);
   float size=length(px)/max(length(dx*vec2(1.,2.)),1e-6);
   vec3 gr=sign(dt)*(dFdx(ht)*r1+dFdy(ht)*r2);float big=smoothstep(.25,2.5,size);float hard=mix(.40,1.,big)*mix(.42,1.,1.-smoothstep(8.,55.,eye));NORMAL=normalize(max(abs(dt),1e-9)*nn-gr*clamp(size*.085,.002,.30)*mix(.35,1.,close));
   vec3 w=c*mix(vec3(1.),mix(vec3(.46,.38,.37),vec3(1.12,1.08,1.01),smoothstep(.08,.62,b.r))*(.66+.68*b.g),hard)*mix(vec3(.66,.62,.66),vec3(1.10,1.07,1.02),smoothstep(.12,.7,b2.r));
   w+=c*vec3(.55,.46,.32)*b.b*close*big;
   // 地衣:少,边清楚,贴在凸起的片上
   float li=smoothstep(.0,.05,wide*.55+lum*.5+.18*b.r-.80)*step(.42,b.r);w=mix(w,vec3(.34,.41,.29)*(.75+.5*fine),li*.75);
   vec3 mo=mix(vec3(.060,.135,.022),vec3(.235,.360,.060),smoothstep(.25,.75,.55*fine+.45*lum))*(.8+.4*smoothstep(.5,.9,mossy));
   w*=1.-.35*smoothstep(.40,.50,mossy)*(1.-mk);c=mix(w,mo,mk);
   ALBEDO=c;EMISSION=c*mix(vec3(.05,.08,.13),vec3(.34,.33,.30),daylight)*mix(1.,mix(.62,1.08,smoothstep(.1,.6,b.r)),hard);
   float under=smoothstep(-.95,.25,normalize(norm).y);ALBEDO*=mix(vec3(.50,.56,.66),vec3(1.),under);EMISSION*=mix(vec3(.62,.70,.80),vec3(1.),under);
 }else if(mode==6){
   // 近处的叶(二次元):不画侧脉。左右两半一深一浅,明暗整簇一起变,边界清楚
   float x=COLOR.r*2.-1.;float l=COLOR.g;float kind=step(.5,COLOR.a);
   vec3 n=normalize(norm)*(FRONT_FACING?1.:-1.);float v=texture(grain,world.xz/17.+world.y/19.).r;
   float lit=dot(normalize(norm),normalize(sun_dir))*.55+normalize(norm).y*.35+.7*(v-.5)+.14*(COLOR.b-.5)+(x>0.?.10:-.06)+.18*(l-.5);
   float s1=smoothstep(.06,.14,lit),s2=smoothstep(.50,.60,lit);
   vec3 dk=mix(vec3(.045,.170,.105),vec3(.150,.300,.090),kind),md=mix(vec3(.130,.335,.080),vec3(.300,.480,.110),kind),hi=mix(vec3(.330,.560,.110),vec3(.520,.680,.190),kind);
   vec3 leaf=mix(mix(dk,md,s1),hi,s2);float aa=max(fwidth(x),.012);
   leaf*=1.+.22*(1.-smoothstep(.045,.045+aa,abs(x)))*step(.001,l)*(1.-smoothstep(.10,.3,aa));
   // 从背面看,光透过来,黄绿、更亮
   float thru=clamp(-dot(n,normalize(sun_dir)),0.,1.);leaf=mix(leaf,leaf*vec3(1.55,1.35,.75),thru*.7*daylight);
   ALBEDO=leaf*.55;EMISSION=leaf*mix(vec3(.06,.12,.17),vec3(.86,.88,.74),daylight);
 }else if(mode==7){
   ALBEDO=c;EMISSION=c*mix(vec3(.05,.08,.10),vec3(.45,.45,.32),daylight);
 }else if(mode==8||mode==9){
   // 远一点的叶:一张片是一小枝叶,形状在图里
   vec2 uv=card;if(pick>3.5) uv.x=1.-uv.x;float pk=mod(pick,4.);vec2 at=(uv*.985+.0075+vec2(mod(pk,2.),floor(pk/2.)))*.5;
   if(mode==9){at=card;if(pick>3.5) at.x=1.-at.x;if(pk>1.5) at=1.-at;if(mod(pk,2.)>.5) at=vec2(at.y,1.-at.x);}
   vec4 sp=texture(spray_map,at);vec2 px=fwidth(at)*1024.;float lod=log2(max(max(px.x,px.y),1.));
   sp.g=mix(sp.g,max(sp.g,.40),smoothstep(1.5,3.5,lod));float aa=sp.a*(1.+.10*lod);vec3 fn=normalize(cross(dFdx(world),dFdy(world)));float graze=abs(dot(fn,normalize(CAMERA_POSITION_WORLD-world)));if(aa<.5||graze<.20+.22*texture(grain,world.xz/5.+world.y/4.).r) discard;
   // 明暗按一整团算(每个角的法线往外张),只有三种颜色,叶子的深浅只轻轻加一点
   vec3 n=normalize(norm);float spray=texture(grain,world.xz/190.+world.y*vec2(.0031,-.0023)).r;
   float open=.40+.34*dot(n,normalize(sun_dir))*daylight+.22*n.y+.32*(COLOR.a-.5)+.55*(spray-.5)+(sp.g-.49)*mix(1.5,.75,smoothstep(1.,4.,lod));
   c=mix(c*.8,vec3(dot(c,vec3(.3,.6,.1)))*vec3(1.16,1.,.8),.3*dusk);
   float w8=.02+.05*smoothstep(1.,4.,lod);
   vec3 tone=mix(c*vec3(.20,.50,.42),c*vec3(.62,.88,.42),smoothstep(.36-w8,.36+w8,open));tone=mix(tone,c*vec3(1.45,1.32,.52),smoothstep(.62-w8,.62+w8,open));
   float air=(1.-exp(-max(length(CAMERA_POSITION_WORLD-world)-35.,0.)/330.))*.50*daylight;
   ALBEDO=tone*(1.-air)*.8;EMISSION=tone*mix(vec3(.03,.1,.14),vec3(.22,.29,.22),daylight)*(1.-air)+vec3(.235,.420,.400)*air;
 }else if(mode==10){
   // 木板:顺着板长的木纹,走多了的中间浅,两头和缝边深,板头长一点青苔。COLOR.a=靠边
   float ln=UV.x,cr=fract(UV.y);float id=floor(UV.y);float g1=texture(grain,vec2(ln*.045+id*.37,UV.y*.21)).r,g2=texture(grain,vec2(ln*.10+id*.13,UV.y*.9)).r;
   float line=smoothstep(.055,.0,abs(g1-.5));float eye=length(CAMERA_POSITION_WORLD-world);float cl=1.-smoothstep(6.,26.,eye);
   vec3 w=c*(1.+.20*(1.-COLOR.a)-.10*COLOR.a);w*=1.-.30*line*mix(.35,1.,cl);w*=.93+.18*g2;w*=mix(.62,1.,smoothstep(.0,.09,cr)*smoothstep(1.,.91,cr));
   float mo=smoothstep(.0,.05,COLOR.a*.55+.8*texture(grain,world.xz/5.3).r+.35*texture(grain,world.xz/.8).r-1.02)*step(.3,norm.y);w=mix(w,vec3(.17,.30,.055)*(.8+.5*g2),mo);
   ALBEDO=w*.9;EMISSION=w*mix(vec3(.05,.08,.13),vec3(.30,.29,.26),daylight)*mix(.55,1.,smoothstep(-.2,.6,norm.y));
 }
 ROUGHNESS=.91;
}
