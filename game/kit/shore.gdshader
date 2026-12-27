shader_type spatial;
render_mode cull_disabled;
varying vec3 p;
uniform float rain=0.;
uniform float daylight=1.;
uniform float dusk=0.;
uniform vec3 sun_dir;
float hash(vec2 q){
 vec3 a=fract(q.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);
}
float n(vec2 q){
 vec2 i=floor(q);vec2 w=smoothstep(vec2(0.),vec2(1.),fract(q));
 return mix(mix(hash(i),hash(i+vec2(1,0)),w.x),mix(hash(i+vec2(0,1)),hash(i+1.),w.x),w.y);
}
void vertex(){ p=VERTEX; }
void fragment(){
 float grass=n(p.xz*.39)*.42+.34*n(p.xz*1.45)+.14*n(p.xz*7.)+.1*n(p.xz*29.);
 vec3 field=mix(vec3(.078,.152,.035),vec3(.39,.49,.126),smoothstep(.19,.89,grass));
 float texture_grit=n(p.xz*120.);
 vec3 beach=mix(vec3(.575,.333,.155),vec3(1.,.78,.51),grass);
 float rim=smoothstep(-10.,-6.,p.z+grass*3.);
 vec3 soil=mix(beach,field,rim);
 float earth=smoothstep(10.1,10.45,abs(p.x))*(1.-smoothstep(22.,22.45,abs(p.x)))*(1.-smoothstep(5.13,5.56,abs(p.z+.89)));
 soil=mix(soil,vec3(.24,.111,.042)*(.74+.4*grass),earth);
 float track=abs(abs(p.x)-4.5+sin(p.z*1.3)*.14);
 float wear=max(1.-smoothstep(.41,1.41,track),1.-smoothstep(.31,1.27,abs(p.z-6.+sin(p.x*.7)*.42)));
 wear*=smoothstep(1.98,2.55,p.z)*(1.-smoothstep(6.,8.,p.z));
 soil=mix(soil,beach*.79,smoothstep(.14,.77,wear+(.42-grass)*.97));
 float puddle=smoothstep(.59,.68,n(p.xz*1.635)*.39+n(p.xz*.813)*.61)*rain*wear;
 ALBEDO=soil*(.72+.165*texture_grit)*(1.-.34*rain)*(1.-.21*puddle);
 ROUGHNESS=.91-.23*rain-.619*puddle;
 SPECULAR=.24+.42*puddle;
}
