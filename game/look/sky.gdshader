shader_type sky;
uniform int cloud_detail=2;
uniform sampler2D cloud_tile : filter_linear_mipmap, repeat_enable;
uniform sampler2D cloud_cells : filter_linear_mipmap, repeat_enable;
// Painted sky: clean gradient, banks of round cumulus with flat bases, thin high strokes.
uniform vec3 top_col:source_color; uniform vec3 mid_col:source_color; uniform vec3 rim_col:source_color;
uniform vec3 lit_col:source_color; uniform vec3 shade_col:source_color; uniform vec3 glow_col:source_color;
uniform vec3 sun_dir=vec3(0.,1.,0.);
uniform float daylight=1.; uniform float dusk=0.; uniform float rain=0.;
uniform float stars=0.; uniform float amount=1.; uniform float gain=1.;
float h1(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h2(vec2 p){return vec2(h1(p),h1(p+37.7));}
float ns(vec2 p){vec2 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);
 return mix(mix(h1(i),h1(i+vec2(1,0)),a.x),mix(h1(i+vec2(0,1)),h1(i+1.),a.x),a.y);}
float fb(vec2 p){
 if(cloud_detail==0)return .47+.74*(textureLod(cloud_tile,p*.125,0.).r-.5);
 if(cloud_detail==1)return .5*ns(p)+.25*ns(p*2.03+7.1)+.09375;
 float f=0.,a=.5;for(int i=0;i<4;i++){f+=a*ns(p);p=p*2.03+7.1;a*=.5;}return f;}
float f1(vec2 p){vec2 i=floor(p);float m=1.;
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 c=i+vec2(float(x),float(y));vec2 d=c+h2(c)-p;m=min(m,dot(d,d));}
 return m;}
// Round lobes with sharp creases, from large to small.
float billow(vec2 p){
 if(cloud_detail==0)return 1.-.56*textureLod(cloud_cells,p*.125,0.).r;
 if(cloud_detail==1)return .56*(1.-f1(p))+.27*(1.-f1(p*2.17+3.7))+.145;
 return .56*(1.-f1(p))+.27*(1.-f1(p*2.17+3.7))+.12*(1.-f1(p*4.6+8.1))+.05*(1.-f1(p*9.3));}
float body(vec2 p,float base,float tall,float cell,float seed){
 float x=p.x;
 float env=smoothstep(.40,.80,ns(vec2(x*1.9+seed,seed)))*(.55+.6*ns(vec2(x*6.3+seed,4.)))+.16*smoothstep(.3,.7,ns(vec2(x*4.1,seed)));
 float up=(p.y-base)/tall;
 float w=mix(1.25,.8,clamp(up,0.,1.));
 return env*w-up+(billow(p/cell+seed)-.62)*.74;
}
void cloud_bank(vec2 p,float base,float tall,float cell,float seed,vec2 sl,float haze,inout vec3 col){
 if(p.y<base-.02||p.y>base+tall*1.7)return;
 vec2 w=p+cell*.09*(vec2(fb(p/cell*3.),fb(p/cell*3.+9.))-.47);
 float d=body(w,base,tall,cell,seed);
 float cov=smoothstep(.0,.045,d);
 if(cov<=0.)return;
 float far=body(w+sl*cell*.55,base,tall,cell,seed);
 float near=body(w+sl*cell*.17,base,tall,cell,seed);
 float l=.50+(d-far)*.62+(d-near)*.85+.12*(p.y-base)/tall;
 float t=.6*smoothstep(.40,.56,l)+.4*smoothstep(.60,.78,l);
 vec3 c=mix(shade_col,lit_col,t);
 c=mix(c,lit_col*1.08,(1.-smoothstep(.0,.13,d))*.45*step(0.,sl.y));
 c=mix(c,rim_col,haze+(1.-haze)*.55*(1.-smoothstep(0.,.34,(p.y-base)/tall)));
 float foot=smoothstep(base-.01,base+tall*.16,p.y+.02*(fb(p*vec2(9.,40.))-.5));
 col=mix(col,c,cov*foot*amount);
}
float hash(vec2 p){return h1(p);}
float banks(vec2 p){return fb(p);}
#include "res://kit/thunder/sky.gdshaderinc"
void sky(){
 vec3 v=EYEDIR;float e=asin(clamp(v.y,-1.,1.));float az=atan(v.x,v.z);
 float h=clamp(e/1.5708,0.,1.);
 vec3 col=mix(rim_col,mid_col,smoothstep(0.,.20,h));
 col=mix(col,top_col,smoothstep(.10,.62,h));
 float a=acos(clamp(dot(v,sun_dir),-1.,1.));
 col+=glow_col*(.55*exp(-a*2.6)+.9*exp(-a*11.));
 if(stars>0.){vec2 s=v.xz/(v.y+1.2)*150.;vec2 f=fract(s)-.5;float k=h1(floor(s));
  col+=vec3(.8,.88,1.)*step(.982,k)*(1.-smoothstep(.03,.11,length(f)))*stars*smoothstep(.06,.3,h);}
 float moon=3.14159265-a;
 col+=vec3(.71,.84,1.)*(.13*exp(-moon*9.)+1.56*(1.-smoothstep(.020,.023,moon)))*smoothstep(.0,.04,h);
 float drift=TIME*.0011;
 // high brush strokes
 vec2 q=v.xz/(max(v.y,.02)+.16);q=mat2(vec2(.82,.57),vec2(-.57,.82))*q;
 float cir=smoothstep(.50,.80,fb(q*vec2(1.1,2.9)+vec2(drift*9.,2.))*1.12)*smoothstep(.35,.62,fb(q*1.1+4.));
 col=mix(col,mix(lit_col,mid_col,.25),cir*.42*smoothstep(.10,.32,h)*amount);
 float saz=atan(sun_dir.x,sun_dir.z);
 float dz=atan(sin(saz-az),cos(saz-az));
 vec2 sl=normalize(vec2(sin(dz),max(.35,sun_dir.y*1.4)));
 vec3 backdrop=col;
 vec2 p=vec2(az+drift,e);
 cloud_bank(p,.02,.11,.050,3.1,sl,.38,col);
 cloud_bank(p+vec2(1.7,0.),.045,.40,.115,8.4,sl,.04,col);
 // Blend into the wrapped azimuth before the horizon seam due north.
 if(az>2.52){
  p.x-=6.28318531;
  cloud_bank(p,.02,.11,.050,3.1,sl,.38,backdrop);
  cloud_bank(p+vec2(1.7,0.),.045,.40,.115,8.4,sl,.04,backdrop);
  col=mix(col,backdrop,smoothstep(2.52,3.14,az));
 }
 col+=vec3(1.,.93,.78)*glow_col.r*3.2*(1.-smoothstep(.024,.029,a))*step(0.,v.y);
 col=mix(col,rim_col,(1.-smoothstep(.0,.05,e))*.75);
 if(rain>0.){
  float cloud=fb(v.xz/(h+.08)*1.35-vec2(TIME*.014,TIME*.006));
  vec3 overcast=mix(vec3(.019,.026,.068),vec3(.25,.34,.47),daylight);
  col=mix(col,overcast*(.48+cloud*.94),rain*.95);
 }
 if(front>0.)col=mix(col,pow(max(storm_clouds(v,h),vec3(0.)),vec3(1.56))*.74,front);
 COLOR=col*gain;
}
