shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
uniform sampler2D sun_map : filter_linear,repeat_disable;
uniform int reflection_steps=15;
uniform float reflection_stride=1.239;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D bathymetry : filter_linear, repeat_disable;
uniform sampler2D coast : filter_linear, repeat_disable;
uniform sampler2D scene : hint_screen_texture,filter_linear;
uniform sampler2D scene_depth : hint_depth_texture,filter_nearest;
uniform float seconds;
varying vec3 world;
varying vec2 slope;
varying float surge;
float n(vec2 p){return texture(grain,p/512.).r;}
void vertex(){
 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 vec2 q=world.xz-vec2(5810.,15900.);
 vec3 angle=vec3(dot(q,vec2(.51,.19)),dot(q,vec2(-.16,.72)),dot(q,vec2(.26,-.38)))+vec3(-1.51,-1.81,-1.34)*seconds;
 vec3 sw=sin(angle);
 float fade=1.-smoothstep(435.,602.,length(q));
 surge=dot(sw,vec3(.079,.044,.083))*fade;
 vec3 k=cos(angle)*fade;
 slope=vec2(dot(k,vec3(.040,-.007,.021)),dot(k,vec3(.015,.032,-.032)));
 VERTEX.y+=surge;
 world.y+=surge;
}
uniform float twilight;
void fragment(){
 vec2 q=world.xz;
 float t=seconds;
 vec3 ray=normalize(world-CAMERA_POSITION_WORLD);
 float dist=distance(world,CAMERA_POSITION_WORLD);
 float bed=texture(bathymetry,q/vec2(28008.,17604.)).r;
 vec2 drift=vec2(t*.49,-t*.22);
 vec2 wave=vec2(n(q*vec2(.53,2.1)+drift),n(q*vec2(1.6,.56)-drift))-.5;
 float nearby=1.-smoothstep(48.,215.,dist);
 vec2 creases=vec2(n(q*vec2(1.94,7.32)+drift*1.57+wave),n(q*vec2(5.4,2.07)-drift*1.17+wave))-.5;
 vec2 perturb=slope+wave*.118+creases*.125*nearby;
 perturb+=.014*vec2(sin(q.y*7.4+2.13*t+wave.x*8.),cos(q.x*6.-q.y*3.1+2.22*t))*nearby;
 vec3 normal=normalize(vec3(-perturb.x,1.,-perturb.y));
 float lens=clamp(dot(-ray,normal),.0,1.);
 vec3 view=reflect(ray,normal);
 float fresnel=mix(.048+.79*pow(1.-lens,4.),.48, smoothstep(320.,1150.,dist));
 float salt=n(q*.048+wave*.26)*.54+n(q*.107)*.32+n(q*.37+drift*.16)*.14;
 vec3 sky=mix(vec3(.83,.93,.96),vec3(.219,.612,.841),smoothstep(.01,.65,view.y));
 sky=mix(sky,vec3(1.,.979,.88),.29*smoothstep(.56,.75,n(view.xz*9./max(.1,view.y)))*smoothstep(.08,.62,view.y));
 float sun=pow(clamp(dot(view,normalize(vec3(-.72,.45,.32))),0.,1.),211.);
 vec4 below=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,texture(scene_depth,SCREEN_UV).r,1.);
 float gap=max(0.,-below.z/below.w+VERTEX.z);
 float depth=min(gap*max(.18,-ray.y),max(.0,-bed+surge+.32));
 vec2 st=clamp(SCREEN_UV+perturb*.037*smoothstep(.05,1.62,gap),vec2(.002),vec2(.998));
 vec3 bottom=pow(max(vec3(0.),texture(scene,st).rgb),vec3(.4545));
 vec3 blue=mix(vec3(.074,.449,.641),vec3(.035,.264,.494),smoothstep(9.,38.,depth));
 vec3 aqua=mix(vec3(.038,.586,.646),vec3(.292,.861,.778),salt);
 vec3 water=mix(aqua,blue,smoothstep(2.,15.,depth+3.*(salt-.5)));
 vec2 boundary=vec2(369.,306.)-abs(q-vec2(5826.,16017.));
 float clear_bottom=smoothstep(2.,23.,min(boundary.x,boundary.y))*(1.-smoothstep(6.,12.,depth));
 water=mix(water,bottom*vec3(.694,1.,.984),.78*exp(-.158*depth)*clear_bottom);
 // Trace the opaque quay, boats and plants along a rippled reflection ray.
 vec3 reflection=sky;
 float hit=0.;
 if(reflection_steps>0 && dist<128. && view.y>-.068 && gap>.092){
  vec3 bounce=reflect(ray,normalize(mix(vec3(0.,1.,0.),normal,.47)));
  vec3 direction=mat3(VIEW_MATRIX)*bounce;
  float step_len=.28+min(1.2,dist*.009);
  float run=step_len;
  for(int j=0;j<reflection_steps;j++){
   vec3 test=VERTEX+direction*run;
   vec4 proj=PROJECTION_MATRIX*vec4(test,1.);
   vec2 sample_uv=proj.xy/proj.w*.5+.5;
   if(proj.w<=.0 || any(greaterThan(abs(sample_uv-.5),vec2(.497))))break;
   float scene_z=textureLod(scene_depth,sample_uv,0.).x;
   vec4 eye=INV_PROJECTION_MATRIX*vec4(sample_uv*2.-1.,scene_z,1.);
   float dz=eye.z/eye.w-test.z;
   if(dz>.0 && dz<step_len*1.55+.23){
    vec3 sample_world=(INV_VIEW_MATRIX*vec4(eye.xyz/eye.w,1.)).xyz;
    if(sample_world.y>.0){
     float edge_fade=1.-smoothstep(.393,.499,max(abs(sample_uv.x-.5),abs(sample_uv.y-.5)));
     hit=edge_fade*(1.-smoothstep(60.,128.,dist))*(1.-smoothstep(19.,43.,run));
     reflection=mix(sky,pow(max(vec3(.0),textureLod(scene,sample_uv,0.).rgb),vec3(.4545)),hit);
     break;
    }
   }
   step_len*=reflection_stride;
   run+=step_len;
  }
 }
 water=mix(water,reflection,min(.77,fresnel+.27*hit));
 float caustic=n(q*vec2(2.64,2.03)+.64*wave+.34*creases+.16*drift);
 float net=1.-smoothstep(.008,.074,abs(caustic-.49));
 water+=vec3(.046,.083,.079)*(.38+.62*smoothstep(.26,.66,salt+wave.x))*net*nearby*smoothstep(.067,.49,depth)*(1.-smoothstep(.94,3.9,depth));
 vec2 map=(q-vec2(5457.,15711.))/vec2(738.,612.);
 if(all(lessThan(abs(map-.5),vec2(.5)))){
  float shadow=textureLod(sun_map,map+wave*.00037,0.).r;
  water*=mix(vec3(1.),vec3(.52,.72,.76),smoothstep(.006,.085,shadow));
 }
 // Broken crests travelling up the shelf, a translucent wash trails each crest.
 float lip=gap*max(.12,-ray.y);
 float film=n(q*8.6+drift*.65+wave*1.34);
 float spume=n(q*4.3+drift*.81+wave*.93);
 float ripple=n(q*vec2(3.2,6.4)+.8*wave-drift);
 float cut=smoothstep(.0,.035,lip);
 float foam_depth=max(.0,lip+.054*(spume-.5)+.03*(film-.5));
 vec3 shoals=mix(bottom*vec3(.92,.982,.924),water,smoothstep(.012,.34,lip));
 water=mix(water,shoals,clear_bottom*(1.-smoothstep(15.,54.,dist)));
 float fleck=n(q*1.39+drift*.36+wave*.7);
 float roll=lip*5.13+t*1.57+1.71*salt+fleck*.49;
 float lace=smoothstep(.56,.89,cos(roll))*(1.-smoothstep(.31,1.97,lip))*smoothstep(.28,.73,fleck+.22*wave.x);
 float edge=1.-smoothstep(.023,.054+.111*fleck,foam_depth);
 float froth=smoothstep(.51,.7,spume*.49+film*.29+.22*ripple);
 float rim=1.-smoothstep(.003,.023,abs(foam_depth-.043-.035*fleck));
 float white=max(max(edge*(.26+.45*froth+.23*spume)*cut,.81*rim),lace*(.31+.54*froth));
 white+=.21*froth*(1.-smoothstep(.1,.28,lip));
 float shine=smoothstep(.78,.979,wave.y+.39+.26*(fleck-.5))*(1.-smoothstep(72.,430.,dist));
 float flash=smoothstep(.48,.97,sun)*smoothstep(.322,.66,.41+creases.y+.13*wave.x);
 water+=vec3(1.,.965,.867)*(sun*.224+.744*flash+.21*shine);
 float foamwash=smoothstep(.43,.84,.42+film-spume*.84)*smoothstep(.43,.97,cos(roll+.81*film+spume*1.31));
 white+=.38*foamwash*(1.-smoothstep(.046,.617,lip))*nearby;
 water=mix(water,vec3(.947,1.,.992),min(.94,white)*(1.-smoothstep(220.,754.,dist)));
 water=mix(water,vec3(.586,.805,.884),1.-exp(-max(0.,dist-402.)*.000354));
 ALBEDO=mix(vec3(1.),vec3(.065,.13,.24),twilight)*pow(max(water,vec3(0.)),vec3(2.2));
}
