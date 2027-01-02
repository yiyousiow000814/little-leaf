// 空地的地面：不是一种颜色，是画出来的草、踩秃的土和石子。
// cover.png：R 种类，G 草高（厘米），B 踩出来的土，A 255-野花。每格 0.5 米。
uniform bool cover_on=false;
uniform bool cape_yards=false;
uniform bool seaside_green=false;
uniform bool cover_snow=false;                             // 这一页有雪地
uniform sampler2D cape_grass : filter_linear,repeat_disable,hint_default_black;
uniform int cover_detail=2;                                // 画质 scenery/ground：0 大笔触和土，1 加近处的细草，2 加凹凸和石子
uniform vec4 cover_rect;                                   // 起点 x z，宽 长（米）
uniform sampler2D cover_kind : filter_nearest,repeat_disable,hint_default_black;
uniform sampler2D cover_soft : filter_linear,repeat_disable,hint_default_black;
uniform sampler2D paint_map : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D cv_region : filter_linear,repeat_disable;    // 空地底色.png
uniform sampler2D cv_nature : filter_linear,repeat_disable;    // 空地性质.png
uniform vec3 cv_straw=vec3(.80,.76,.47);                      // 干掉的草
uniform vec3 cv_earth_top=vec3(.68,.56,.42);
uniform vec3 cv_earth_low=vec3(.53,.43,.33);
uniform vec3 cv_stone_c=vec3(.80,.77,.70);
vec2 cv_turn(vec2 q,float a){return vec2(q.x*cos(a)-q.y*sin(a),q.x*sin(a)+q.y*cos(a));}
// Filter coverage rather than interpolating labels (7 is meadow, 6 is sand).
vec2 verge_type(vec2 pos){
 float k=floor(texture(cover_kind,pos).r*255.+.5);
 return vec2(step(.5,k),float(k==6.));
}
// 陡的地方从侧面贴笔触，不把一格拉长
vec4 cv_brush(vec2 flat_uv,vec3 pos,vec3 side,float scale){
 vec4 c=texture(paint_map,flat_uv);
 if(side.x+side.z<.001)return c;
 return c*side.y+texture(paint_map,pos.zy/scale+.21)*side.x+texture(paint_map,pos.xy/scale+.63)*side.z;
}
// 房边路边没有登记的窄条：雪地里跟着旁边的雪走
float cv_reach_snow(vec2 at,float shift){
 for(int ring=1;ring<4;ring++)for(int i=0;i<8;i++){
  float turn=(float(i)+.5*float(ring))*.7854;
  vec2 to=at+vec2(cos(turn),sin(turn))*float(ring)*(.8+.12*shift)/cover_rect.zw;
  if(floor(texture(cover_kind,to).r*255.+.5)==8.)return 8.;
 }
 return 0.;
}
float cv_drift(vec2 st){return textureLod(paint_map,st/61.,3.5).r+.35*textureLod(paint_map,cv_turn(st,.7)/23.,3.).r;}
vec3 ground_paint(vec3 base_in,vec3 pos,vec3 facing,float dist,float broad,float mid,float small){
 vec2 st=pos.xz;
 vec3 base=base_in;
 vec2 at=(st-cover_rect.xy)/cover_rect.zw;
 if(any(lessThan(at,vec2(0.)))||any(greaterThan(at,vec2(1.))))return base;
 float kind=floor(texture(cover_kind,at).r*255.+.5);
 if(kind<.5 && cover_snow && dist<170.)kind=cv_reach_snow(at,small-.5);
 float tilt=length(facing.xz)/max(facing.y,.05);
 // Filter actual grass coverage on both sides of a yard boundary.
 float edge=1.;
 float yard=0.;
 float local_sand=-1.;
 // The two cut-and-fill parking aprons use metre cells. Continue the grass
 // or sand up to the paving with a filtered edge on both sides of a cut.
 vec2 verge=abs(st-vec2(3462.,11031.));
 vec2 verge_b=abs(st-vec2(14224.,5518.));
 float reach=min(max(verge.x,verge.y),max(verge_b.x,verge_b.y));
 // First Wheat Hill block only. Ease the half-metre mask at the nine
 // doorsteps. Reuse the same antialiasing kernel as the parking aprons.
 if(abs(st.x-7520.)<53. && abs(st.y-8441.)<33.){
  float front=min(min(length(st-vec2(7489.34,8466.17)),length(st-vec2(7503.15,8452.75))),min(length(st-vec2(7519.89,8437.99)),length(st-vec2(7543.,8435.19))));
  front=min(front,min(length(st-vec2(7564.9,8432.13)),length(st-vec2(7474.28,8453.27))));
  front=min(front,min(length(st-vec2(7496.09,8432.98)),min(length(st-vec2(7515.43,8421.74)),length(st-vec2(7541.31,8415.32)))));
  front=min(front,length(st-vec2(7560.5,8435.9))); // 11095 right return under the side awning
  reach=min(reach,18.+4.*front);
 }
 // Luoyu, the first eight doorways on road 20.
 if(abs(st.x-6526.)<54. && abs(st.y-7097.)<37.){
  float front=min(min(length(st-vec2(6480.89,7069.00)),length(st-vec2(6492.14,7094.17))),min(length(st-vec2(6520.60,7110.38)),length(st-vec2(6557.61,7125.78))));
  front=min(front,min(length(st-vec2(6502.54,7072.28)),length(st-vec2(6516.02,7090.46))));
  front=min(front,min(length(st-vec2(6540.90,7100.70)),length(st-vec2(6572.31,7108.97))));
  reach=min(reach,18.+4.*front);
 }
 // Bridgehead, road 21. Ease the mask only at these ten doorways.
 if(abs(st.x-7668.)<38. && abs(st.y-4903.)<55.){
  float front=min(min(length(st-vec2(7695.47,4949.20)),length(st-vec2(7697.53,4923.11))),min(length(st-vec2(7682.30,4896.60)),length(st-vec2(7667.41,4872.09))));
  front=min(front,min(length(st-vec2(7649.69,4855.81)),length(st-vec2(7679.53,4947.69))));
  front=min(front,min(length(st-vec2(7677.81,4925.42)),length(st-vec2(7671.29,4907.01))));
  front=min(front,min(length(st-vec2(7655.79,4888.34)),length(st-vec2(7639.79,4873.62))));
  reach=min(reach,18.+4.*front);
 }
 // East Slope, plot 10761. The mask cuts the lawn into metre steps
 // beside the foundation. Continue low grass through unpaved gaps only.
 float port_lawn=1.-smoothstep(5.,10.,length(st-vec2(24090.,13211.)));
 // 11084, grass inside the two street walls. Do not extend beyond
 // the masonry into the footway or the paved turn to the side yard.
 vec2 plot=st-vec2(7302.87,8640.87);
 if(max(abs(plot.x),abs(plot.y))<8.){
  vec2 local=vec2(dot(plot,vec2(-.903208,-.429204)),dot(plot,vec2(.429204,-.903208)));
  float margin=min(6.21-abs(local.x),min(local.y+.18,2.28-local.y));
  port_lawn=max(port_lawn,smoothstep(-.15,.15,margin));
 }
 // 11082. Keep lawn coverage within the rear stone enclosure.
 vec2 garden=st-vec2(7287.26,8528.13);
 if(abs(garden.x-8.)<10. && abs(garden.y-5.)<9.){
  float u=dot(garden,vec2(-.624732,.78084));
  float depth=dot(garden,vec2(.78084,.624732));
  float margin=min(min(7.8+u,6.1-u),min(depth-7.8,min(15.4-depth,8537.66-st.y)));
  port_lawn=max(port_lawn,smoothstep(-.22,.22,margin));
 }
 reach=min(reach,mix(47.,24.,port_lawn));
 if(reach<46. && (kind==0.||kind==1.||kind==7.||kind==6.)){
  vec2 sz=vec2(textureSize(cover_kind,0));
  vec2 q=at*sz-.5+vec2(broad-.5,small-.5)*.35;
  vec2 cell=(floor(q)+.5)/sz;
  vec2 d=1./sz;
  vec2 sub=fract(q);
  vec2 w=mix(mix(verge_type(cell),verge_type(cell+vec2(d.x,0.)),sub.x),
             mix(verge_type(cell+vec2(0.,d.y)),verge_type(cell+d),sub.x),sub.y);
  // Widen the single-texel antialiasing kernel at oblique banks.
  vec2 axial=verge_type(at+vec2(d.x,0.))+verge_type(at-vec2(d.x,0.))
            +verge_type(at+vec2(0.,d.y))+verge_type(at-vec2(0.,d.y));
  w=mix(w,axial*.25,.22);
  yard=1.-smoothstep(34.,46.,reach);
  local_sand=mix(float(kind==6.),w.y/max(.001,w.x),yard);
  edge=mix(step(.5,kind),w.x,yard);
  if(port_lawn>0. && (kind==0.||kind==1.||kind==7.)){
   edge=mix(edge,1.,port_lawn);
  }
  if(edge<.001)return base;
  if(kind==0.)kind=1.;
 }else if(cape_yards && (kind==0.||kind==1.||kind==2.||kind==7.)){
  vec2 margin=vec2(192.)-abs(st-vec2(4240.,11664.));
  float zone=smoothstep(0.,20.,min(margin.x,margin.y));
  float mask=texture(cape_grass,at).r;
  edge=mix(step(.5,kind),mask,zone);
  yard=zone;
  if(edge<.001)return base;
 }else if(kind<.5)return base;
 vec4 s=texture(cover_soft,at);
 vec3 side=vec3(0.,1.,0.);
 if(tilt>.35 && dist<220.){
  vec3 lean=abs(facing);lean*=lean;lean.xz*=smoothstep(.35,.8,tilt);
  side=lean/(lean.x+lean.y+lean.z);
 }
 vec4 a=cv_brush(st/4.,pos,side,4.),b=cv_brush(cv_turn(st,.93)/9.7+.37,pos,side,9.7);
 float near=1.-smoothstep(22.,95.,dist);
 float fine=cover_detail>0?near:0.;
 float stroke=mix(mix(.43+.35*(small-.5),b.r,1.-smoothstep(60.,220.,dist)),mix(b.r,a.r,.62),fine);
 a=mix(vec4(b.r,0.,b.b,0.),a,fine);
 float tall=clamp(s.g*255./34.,0.,1.);
 vec3 tone=texture(cv_region,st/vec2(28032.,17616.)).rgb;     // 图是 584×367 格，每格 48 米
 float cv_dry=texture(cv_nature,st/vec2(28032.,17616.)).b;
 vec3 cv_grass_low=tone*vec3(.60,.79,.70),cv_grass_mid=tone*vec3(.84,.99,.84),cv_grass_top=tone*vec3(1.,1.07,.88);
 // 草：大片的深浅跟着低处和高处走，干草只在高而薄的地方成片出现
 vec3 g=mix(cv_grass_low,cv_grass_mid,smoothstep(.22,.56,stroke+.42*(mid-.5)));
 g=mix(g,cv_grass_top,smoothstep(.54,.86,stroke+.2*(small-.5))*.42+a.g*.34*near);
 g=mix(g,g*vec3(.80,.90,.84),smoothstep(.45,.62,broad+.35*(mid-.5))*.75);
 g=mix(g,cv_straw*mix(.86,1.07,stroke),smoothstep(.74-cv_dry*.5,.92-cv_dry*.5,mid+.28*(small-.5)-.12*tall)*.55);
 g=mix(g,base*(.62+.74*stroke),.18);                         // 留住每个地方自己的底色
 // 土：踩过的地方露出来，边上是草一簇一簇伸进去，不是渐变
 vec3 e=mix(cv_earth_low,cv_earth_top,smoothstep(.36,.60,a.b*.6+b.b*.4+.25*(small-.5)));
 e=mix(e,cv_stone_c*mix(.72,1.08,a.a),smoothstep(.16,.3,a.a)*step(.52,b.b+.25*(mid-.5))*near);
 float bare=smoothstep(-.13,.13,s.b-.47+(stroke-.45)*-.75+.35*(small-.5));
 if(kind==4.)bare=max(bare,1.-smoothstep(.10,.32,s.g*255./30.+(stroke-.45)*.6));   // 田和工地
 if(kind==5.){e=mix(base*(.86+.26*b.b),cv_stone_c*mix(.74,1.06,a.a),smoothstep(.16,.3,a.a)*.75*near); bare=1.-smoothstep(.05,.13,s.g+(stroke-.5)*.10);
  // 院子边上的坡不铺石子，长草
  if(tone.r<tone.g+.04)bare*=1.-smoothstep(.24,.42,tilt+.22*(stroke-.5)+.10*(small-.5));
 }
 if(kind==6.||local_sand>0.){
  vec3 grass_color=mix(g*.84,e,bare);                                              // 沙和干土：风吹出来的浅纹、几颗石子
  float ripple=(st.x*.83+st.y*.55)*7.5+9.*mid+4.*small+2.*b.b;
  float rip=sin(ripple)*.5+.5;
  rip*=smoothstep(.50,.66,.52*broad+.31*small+.17*b.r)*(1.-smoothstep(.7,2.5,fwidth(ripple)));
  base=mix(base,tone,.75);
  e=base*(.84+.26*b.b+.075*rip*near*smoothstep(.40,.60,broad+.3*(mid-.5)));
  e=mix(e,cv_stone_c*mix(.72,1.02,a.a),smoothstep(.16,.3,a.a)*step(.50,b.b)*.7*near);
  e=mix(e,cv_earth_low*.4+base*.6,s.b*.35);bare=1.-smoothstep(.05,.13,s.g+(stroke-.5)*.10);
  if(local_sand>=0.){
   e=mix(grass_color,mix(g*.84,e,bare),smoothstep(.02,.98,local_sand));
   bare=1.;
  }
 }
 if(kind==8.){                                              // 雪：背风处发蓝，踩过的地方压实、露一点土
  float drift=smoothstep(.36,.64,mid+.4*(small-.5));
  e=mix(vec3(.85,.90,.965),vec3(.975,.98,.99),drift*.75+.25*b.b);
  if(cover_detail>0 && dist<140.){                           // 风堆出来的起伏：朝太阳亮，背面发蓝
   vec2 sunny=lightdir.xz/max(.001,length(lightdir.xz));
   float rise=cv_drift(st)-cv_drift(st+sunny*1.1);
   e*=mix(vec3(1.),rise>0.?vec3(1.02):vec3(.89,.935,.985),clamp(abs(rise)*5.,0.,.75)*(1.-smoothstep(70.,140.,dist)));
   // 草根周围的雪化开一小圈，露出湿土和枯草
   float thawed=smoothstep(.0,.10,s.g-.03+.10*(small-.5)+.16*(stroke-.55));
   thawed*=smoothstep(.01,.05,s.g);
   vec3 litter=mix(cv_earth_low*vec3(.86,.84,.84),cv_straw*.86,smoothstep(.38,.66,a.r));
   e=mix(e,mix(vec3(.74,.80,.88),litter,smoothstep(.35,.75,thawed)),smoothstep(.10,.55,thawed)*.85*(1.-smoothstep(60.,140.,dist)));
  }
  e=mix(e,mix(vec3(.80,.81,.84),cv_earth_top,.35+.3*a.b),smoothstep(.35,.75,s.b+.3*(b.b-.5)));bare=1.;
 }
 vec3 o=mix(g*.84,e,bare);
 if(cover_detail>1&&fine>0.){                               // 凹凸：朝太阳的一边亮，背着的一边暗
  float t=texture(paint_map,(st+lightdir.xz/max(.001,length(lightdir.xz))*.035)/4.).r;
  o*=1.+(a.r-t)*.55*fine*(1.-bare);
 }
 if(yard>0.){
  // Preserve both endpoints and avoid a second line at the edge of the filter.
  edge=smoothstep(.0,1.,edge+edge*(1.-edge)*(1.9*(stroke-.5)+.74*(small-.5)));
  o=mix(o,o*vec3(.94,.932,.96),yard*(1.-bare));
 }
 if(seaside_green && (kind==1.||kind==7.)){
  // Short turf follows the two sides of the arrival court. Keep paths and tree pits.
  vec2 q=st-vec2(6098.,10854.);
  float lawn=(1.-smoothstep(12.,24.,abs(q.x-.12*q.y)))*(1.-smoothstep(32.,52.,abs(q.y)));
  vec3 cut=mix(vec3(.545,.659,.29),vec3(.66,.755,.362),clamp(.64*broad+.36*small,0.,1.));
  o=mix(o,cut*(.93+.14*stroke),lawn*.83);
 }
 return mix(base_in,o,edge*(1.-smoothstep(185.,300.,dist)));
}
