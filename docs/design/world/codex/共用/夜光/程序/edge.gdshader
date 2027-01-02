shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled;
// Second pass on ground materials: light that leaks from under a kerb or a
// coping. The source is never seen, only what falls on one side of the line.
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
uniform vec4 lines[60];
uniform float side[60];
uniform int count=0;
uniform vec3 tint:source_color=vec3(1.,.72,.40);
uniform float power=1.;
varying vec3 w;
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 float d=99.;float s=1.;float run=0.;
 for(int i=0;i<count;i++){vec2 a=lines[i].xy,b=lines[i].zw-a;vec2 q=w.xz-a;float t=clamp(dot(q,b)/dot(b,b),0.,1.);
  float e=length(q-b*t);if(e<d){d=e;s=sign(b.x*q.y-b.y*q.x)*side[i];run=dot(w.xz,normalize(b));}}
 if(d>6.||s<0.)discard;
 // lengths of light with short pauses, not one ruler-straight tube
 float piece=smoothstep(0.,.10,abs(fract(run/4.6)-.5)-.035+.02);
 float ease=mix(piece,1.,smoothstep(.15,1.6,d));
 float uneven=.72+.55*texture(grain,vec2(run,3.)/57.).r;
 float fall=.80*exp(-d/.34)+.30*exp(-d/1.15)+.055*exp(-d/2.8);
 ALBEDO=tint*fall*ease*uneven*power;
}
