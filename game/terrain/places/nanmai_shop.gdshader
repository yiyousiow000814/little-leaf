shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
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
    base*=.897+.206*rand_cell(floor(q));
    vec3 grout=kind==2 ? vec3(1.,.935,.778) : vec3(.17,.146,.12);
    base=mix(base,grout,max(line.x,line.y));
 }
 if(kind==1){
    base*=.939+.084*rand_cell(floor(UV*vec2(134.,1.2)));
 }
 if(kind==3){
    float r=dot(NORMAL,VIEW);
    base=mix(vec3(.34,.32,.446),vec3(.091,.086,.141),r);
    base+=.087*smoothstep(.4,.49,fract(.71*UV.x-.344*UV.y));
 }
 if(kind==6)base*=.65+.6*rand_cell(floor(UV*vec2(127.,181.)));
 if(kind==5)EMISSION=min(base,vec3(1.))*.72;
 {
    base*=vec3(.84,.80,.8);
    vec3 local=vec3(dot(pos.xz,vec2(.9079,-.4192)),pos.y,dot(pos.xz,vec2(.4192,.9079)));
    if(kind==2 || kind==4){
       float sheltered=1.-smoothstep(1.69,1.82,abs(local.z-.4-(2.77-local.y)*.22));
       float eave=smoothstep(2.18,2.74,local.y);
       float canopy=smoothstep(.81,1.07,local.y)*sheltered*step(4.8,local.x);
       base*=mix(vec3(1.),vec3(.36,.38,.54),max(canopy,eave));
       base*=.7+.215*smoothstep(.34,1.5,pos.y);
    }
    if(kind==9){
       float seam=abs(mod(pos.y+.058,.282)-.141);
       base*=vec3(.866,.883,.937)*(.47+.47*smoothstep(-.1,.64,local.y));
       if(local.y<.806)base*=1.-.34*smoothstep(.109,.133,seam);
    }
    if(kind==6)base*=.91;
    if(local.x>6.11 && local.x<7.6 && local.z>4.9 && local.z<6.9 && local.y<1.13){
       base*=vec3(.85,.91,1.08)*(.45+.55*smoothstep(-.1,.5,local.y));
    }
    if(kind==1)base*=.84;
    if(kind==10)base*=vec3(1.85,1.82,1.39);
    if(local.z>4.5 && local.y<2.74 && abs(local.x)<5.2){
       float fascia=smoothstep(1.86,2.19,local.y);
       base*=mix(vec3(.92,.91,.93),vec3(.44,.46,.62),fascia);
    }
    if(local.x>5.09 && local.x<5.17 && local.y>2.67){
       float end=min(7.01-.422*abs(local.z),10.378-1.616*abs(local.z));
       base*=mix(vec3(.56,.56,.69),vec3(1.),smoothstep(.0,.47,end-local.y));
    }
    if(local.x>5.17 && local.y<.17 && abs(local.z-.4)<1.05){
       base*=.9+.10*rand_cell(floor(local.xz*19.));
    }
    if(local.x>5.05 && local.x<6.6 && local.y<.1 && abs(local.z-.4)<1.)base*=.72;
 }
 ALBEDO=clamp(base,vec3(0.),vec3(1.));
 ROUGHNESS=.88;
}
