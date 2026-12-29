shader_type sky;
uniform int cloud_detail=2;
uniform sampler2D cloud_tile : filter_linear_mipmap, repeat_enable;
uniform sampler2D cloud_cells : filter_linear_mipmap, repeat_enable;
uniform float daylight=1.;
uniform float dusk=0.;
uniform float rain=0.;
uniform vec3 sun_dir=vec3(0.,1.,0.);
float hash(vec2 p){
 vec3 q=fract(p.xyx*.1031);
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
 vec2 i=floor(p),a=fract(p);
 a=a*a*(3.-2.*a);
 return mix(mix(hash(i),hash(i+vec2(1,0)),a.x),mix(hash(i+vec2(0,1)),hash(i+1.),a.x),a.y);
}
float banks(vec2 p){
 if(cloud_detail==0)return .505+.8*(textureLod(cloud_tile,p*.125,0.).r-.5);
 float f=0.;
 mat2 rot=mat2(vec2(1.87,.98),vec2(-.98,1.87));
 float amp=.53;
 if(cloud_detail==1)return .53*noise(p)+.2597*noise(rot*p)+.12725*noise(rot*rot*p)+.0464;
 for(int k=0;k<5;k++){f+=amp*noise(p);p=rot*p; amp*=.49;}
 return f;
}
#include "res://kit/thunder/sky.gdshaderinc"
void sky(){
 vec3 v=EYEDIR;
 float h=clamp(v.y,0.,1.);
 float light=clamp(dot(v,sun_dir),-1.,1.);
 float west=pow(max(light,0.),4.);
 vec3 rim=mix(vec3(.044,.072,.155),vec3(.687,.865,1.),daylight);
 vec3 top=mix(vec3(.004,.009,.044),vec3(.053,.326,.761),daylight);
 rim=mix(rim,mix(vec3(.74,.323,.261),vec3(1.7,.67,.203),west),dusk);
 top=mix(top,vec3(.125,.109,.317),dusk*.8);
 vec3 col=mix(rim,top,pow(h,.55));
 float a=acos(light);
 float b=3.14159265-a;
 col+=vec3(1.,.66,.32)*(.41*exp(-a*4.)+.85*exp(-a*27.)+4.*(1.-smoothstep(.027,.031,a)));
 col+=vec3(.63,.79,1.)*(.097*exp(-b*8.)+1.27*(1.-smoothstep(.019,.021,b)));
 vec2 s=v.xz/(v.y+1.2)*152.;
 vec2 f=fract(s)-.5;
 float star=hash(floor(s));
 float shimmer=.83+.17*sin(TIME*1.24+star*382.);
 col+=vec3(.74,.84,1.05)*step(.98,star)*shimmer*(1.-smoothstep(.025,.097,length(f)))*(1.-daylight)*(1.-dusk)*smoothstep(.018,.237,h);
 col=mix(col,mix(vec3(.016,.031,.062),vec3(.28,.39,.52),daylight)*(1.-.52*h),rain*.922);
 vec2 p=v.xz/(h+.058)*1.26-vec2(TIME*.017,TIME*.008);
 float m=banks(p);
 float cap=smoothstep(.5-rain*.21,.609-rain*.21,m);
 float edge=smoothstep(.504-rain*.21,.672-rain*.21,banks(p+sun_dir.xz*.09-vec2(.027)));
 vec3 clouds=mix(vec3(.039,.061,.117),mix(vec3(1.19,1.16,1.08),vec3(.59,.742,.928),edge),daylight);
 clouds=mix(clouds,mix(vec3(1.21,.508,.237),vec3(.296,.202,.322),edge),dusk);
 clouds=mix(clouds,mix(vec3(.008,.02,.047),vec3(.206,.295,.402),daylight)*(.66+edge*.61),rain*.966);
 clouds+=vec3(.15,.083,.041)*smoothstep(.1,.51,h)*(1.-edge)*dusk*(1.-rain);
 vec3 sky_rgb=mix(col,clouds,cap*smoothstep(.015,.16,h)*(1.-.83*exp(-b*11.)*(1.-rain)));
 if(front>0.)sky_rgb=mix(sky_rgb,storm_clouds(v,h),front);
 #if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 COLOR=sky_rgb;
#else
 COLOR=pow(max(sky_rgb,vec3(0.)),vec3(1.56))*.74;
#endif
}
