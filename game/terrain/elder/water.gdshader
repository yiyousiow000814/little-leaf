shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never;
uniform float daylight=1.;
void fragment(){
 float k=COLOR.r*77.;
 float flow=UV.y*43.-TIME*(5.6+.65*sin(k))+k;
 float spray=smoothstep(.46,.97,UV.y);
 float drift=.28*sin(flow*.71+sin(k+UV.x*13.))+.26*cos(flow*1.21+UV.x*17.+sin(flow*.27));
 float vein=.5+.5*sin(flow+2.*sin(flow*.51+UV.x*7.)+.65*sin(10.*UV.x+k));
 float lane=sin(UV.x*36.+k+.48*sin(flow*.24));
 float edge=smoothstep(0.,.11+.045*lane,min(UV.x,1.-UV.x));
 float rim=smoothstep(.67,.92,vein*.68+lane*.17+.16);
 vec3 base=mix(vec3(.044,.32,.43),vec3(.28,.77,.79),.43+.22*lane+.15*vein);
 float streak=.5+.5*sin(9.*UV.x+.48*sin(flow*.41)+.41*sin(flow*.24+UV.x*19.));
 float opacity=edge*(.51+.25*streak-.13*spray+drift*(.14+.61*spray));
 base=mix(base,vec3(.065,.35,.39),.26+.15*lane);
 rim=max(rim,smoothstep(.43,.61,drift+.35*streak));
 if(COLOR.g>.5){
   float mist=COLOR.b;
   vec2 p=UV-vec2(.5,mix(.5,.04,mist));
   float w=sin(k+TIME*1.9+p.x*13.+3.*p.y);
   float r=length(p)*2.+.10*w;
   opacity=(1.-smoothstep(.12,1.,r))*(.64-.31*mist);
   rim=.63+.26*sin(r*17.-TIME*3.+k);
 }else{
   rim=max(rim,(.62+.38*drift)*smoothstep(.84,1.,UV.y));
 }
 ALBEDO=mix(base,vec3(.87,1.,.97),rim)*mix(vec3(.23,.54,.76),vec3(1.),daylight);
 float well=smoothstep(-.25,.045,UV.y);
 if(COLOR.g<.5) ALBEDO*=.22+.78*well;
 ALPHA=clamp(opacity,0.,1.);
}
