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
uniform vec4 wet_area;
uniform sampler2D basin:filter_linear, repeat_disable;
vec4 sample_soil(vec2 point){
 vec2 uv=(point-wet_area.xy)/wet_area.zw;
 if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.))))return vec4(0.);
 return textureLod(basin,uv,0.);
}
void vertex(){
 vec4 water=sample_soil(VERTEX.xz);
 VERTEX.y+=water.r+water.g;
 p=VERTEX;
}
void fragment(){
 float grass=n(p.xz*.39)*.42+.34*n(p.xz*1.45)+.14*n(p.xz*7.)+.1*n(p.xz*29.);
 vec3 field=mix(vec3(.078,.152,.035),vec3(.39,.49,.126),smoothstep(.19,.89,grass));
 float texture_grit=n(p.xz*120.);
 vec3 beach=mix(vec3(.575,.333,.155),vec3(1.,.78,.51),grass);
 float rim=smoothstep(-9.7,-6.67,p.z+grass*2.42+sin(p.x*.92)*.29);
 float strand=1.-smoothstep(-.73,-.44,p.y+.044*(texture_grit-.5)+.041*sin(1.2*p.x-1.39*TIME));
 beach*=1.-.22*strand;
 vec3 soil=mix(beach,field,rim);
 float earth=smoothstep(10.1,10.45,abs(p.x))*(1.-smoothstep(22.,22.45,abs(p.x)))*(1.-smoothstep(5.13,5.56,abs(p.z+.89)));
 soil=mix(soil,vec3(.24,.111,.042)*(.74+.4*grass),earth);
 float track=abs(abs(p.x)-4.5+sin(p.z*1.3)*.14);
 float wear=max(1.-smoothstep(.41,1.41,track),1.-smoothstep(.31,1.27,abs(p.z-6.+sin(p.x*.7)*.42)));
 wear*=smoothstep(1.98,2.55,p.z)*(1.-smoothstep(6.,8.,p.z));
 soil=mix(soil,beach*.79,smoothstep(.14,.77,wear+(.42-grass)*.97));
 // A narrow transition stays damp after the moving water has gone.
 vec4 flow=sample_soil(p.xz);
 float bw=smoothstep(.00008,.0028,flow.g);
 float grit=n(p.xz*49.);
 float puddle=smoothstep(.0012,.0043,flow.g+.001*(grit-.5));
 float slick=length(flow.ba)*1300.;
 vec2 motion=flow.ba/(.00002+length(flow.ba));
 vec2 across=vec2(motion.y,-motion.x);
 vec2 trace=vec2(dot(p.xz,across),dot(p.xz,motion));
 float run=n(trace*vec2(19.,4.)-vec2(0.,TIME*1.88));
 float trail=smoothstep(.52,.87,run)*min(1.,slick);
 vec2 ripples=vec2(n(p.xz*14.+TIME*vec2(.83,.43)),n(p.xz*21.-TIME*vec2(.52,.99)))-.5;
 vec3 normal=normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));
 if(dot(normal,VIEW)<0.)normal=-normal;
 vec3 surface_normal=mat3(VIEW_MATRIX)*normalize(vec3(ripples.x*.06*rain,1.,ripples.y*.071*rain));
 NORMAL=normalize(mix(normal,surface_normal,puddle*.87));
 vec3 albedo=soil*(.64+.15*texture_grit+.08*grit);
 float wet=clamp(max(.83*rain,max(.73*strand,bw)),0.,1.);
 albedo*=1.-.45*wet;
 float facing=pow(1.-max(dot(VIEW,NORMAL),0.),3.);
 vec3 glint=mix(vec3(.048,.072,.122),vec3(.42,.534,.638),daylight);
 vec3 sky=mix(glint,vec3(.67,.322,.149),dusk*.67);
 ALBEDO=mix(albedo,albedo*.53+sky*.088,puddle);
 EMISSION=sky*((.024+facing*.456)*puddle+.072*trail*bw);
 ROUGHNESS=mix(.94-.21*wet-.23*strand,.14+.052*rain,puddle);
 SPECULAR=.2+.33*puddle;
}
