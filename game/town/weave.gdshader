shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform float opening;
uniform float glow;
varying float part;
varying vec3 pigment;
varying float surveyed;
void vertex(){
 // Fold out from the lintel. The brace joins the stile and the jamb.
 surveyed=INSTANCE_CUSTOM.g;
 float ang=opening*mix(.96+.27*COLOR.r,1.57079633*INSTANCE_CUSTOM.r,surveyed);
 part=COLOR.a;
 pigment=COLOR.rgb;
 vec3 v=VERTEX;
 if(INSTANCE_CUSTOM.b>.5){
   VERTEX.y*=1.-opening;
 }else
 if(part>.75 || UV.y>.5){
   VERTEX.yz=mat2(vec2(cos(ang),-sin(ang)),vec2(sin(ang),cos(ang)))*v.yz;
   NORMAL.yz=mat2(vec2(cos(ang),-sin(ang)),vec2(sin(ang),cos(ang)))*NORMAL.yz;
 }
}
void fragment(){
 vec3 straw=mix(vec3(.60,.535,.41),vec3(.859,.697,.423),pigment.r);
 straw=mix(straw,pigment,surveyed);
 if(part>.95){
  vec2 uv=UV*vec2(26.,42.);
  float parity=mod(floor(uv.x)+floor(uv.y),2.);
  float warp=mix(fract(uv.x),fract(uv.y),parity);
  float thread=smoothstep(.36,.49,abs(warp-.5));
  float local=1.-smoothstep(.22,.92,length(fwidth(uv)));
  straw*=mix(.97,1.05-.17*thread-.054*parity,local);
  float vent=mix(.039,smoothstep(.4,.495,abs(fract(uv.y)-.5)),local);
  EMISSION=vec3(1.,.46,.112)*glow*(vent+.053);
 }else{
  straw*=vec3(.66,.60,.48);
 }
 ALBEDO=pow(straw,vec3(2.15));
 ROUGHNESS=.91;
}
