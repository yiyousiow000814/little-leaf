shader_type spatial;
render_mode unshaded,blend_mix,cull_disabled,depth_draw_never,shadows_disabled;
// Behind the shop glass: warm air of a full room, or a paper lattice.
uniform vec3 tint:source_color;
uniform float power=1.;
uniform bool paper=false;
varying vec3 w;
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 float up=1.-UV.y;
 float pool=.5+.5*cos((w.x)*6.2832/2.3);
 float l=mix(.42,1.,smoothstep(0.,.85,up))*(.78+.30*pool*smoothstep(.2,1.,up));
 if(paper){
  vec2 g=abs(fract(vec2(w.x/.42,UV.y*6.2))-.5);
  float bar=max(smoothstep(.455,.475,g.x),smoothstep(.46,.485,g.y));
  ALBEDO=tint*l*power*mix(1.,.20,bar);ALPHA=mix(.93,.97,bar)*step(.12,UV.y);
  if(UV.y>.80)ALBEDO=tint*.10;
 }else{ALBEDO=tint*l*power;ALPHA=.30+.34*up;}
}
