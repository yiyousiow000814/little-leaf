shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled, shadows_disabled;
// The shaded stern board receives diffuse sky light. Resolve small relief
// details in board space, independently of the street shadow cascades.
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform vec3 base;
uniform float angle;
varying vec3 local;
void vertex(){
 vec3 p=VERTEX-base;
 local=vec3(mat2(vec2(cos(angle),-sin(angle)),vec2(sin(angle),cos(angle)))*p.xz,p.y);
}
void fragment(){
 vec3 c=COLOR.rgb;
 if(!FRONT_FACING)NORMAL=-NORMAL;
 float n=texture(grain,local.xz*vec2(.004,.122)).r;
 float plank=texture(grain,local.xz*vec2(.021,.034)).r;
 float fleck=texture(grain,local.xz*.265).r;
 if(c.b>c.r+.08){
  float grainline=texture(grain,vec2(local.x*.008,local.z*.178+.002*plank)).r;
  float gap=abs(fract((local.z-3.)/.318+.5)-.5);
  float bevel=1.-smoothstep(.001,.019,gap);
  c=mix(c,vec3(.649,.491,.331),smoothstep(.751,.93,.65*grainline+.35*fleck)*.72);
  c=mix(c,vec3(.52,.674,.615),.125+.118*(plank-.5));
  c*=1.+.121*(grainline-.5)+.084*(n-.5)-.19*bevel;
 }else{
  c*=1.+.043*(n-.5)+.061*(fleck-.5);
 }
 ALBEDO=pow(c,vec3(2.2));
 ROUGHNESS=.91;
}
