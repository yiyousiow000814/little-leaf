shader_type spatial;
render_mode cull_disabled, diffuse_burley;
instance uniform vec4 finish=vec4(0.);
varying float alt;
varying vec3 local;
uniform vec4 lights; // running, brake, reverse, signed indicator
uniform bool driven=false;
uniform vec3 pivots[4];
uniform vec4 wheel_pose[4]; // roll, steering, vertical travel
vec2 turn(vec2 p,float a){
 return p*cos(a)+vec2(-p.y,p.x)*sin(a);
}
void vertex(){
 if(driven && UV.x>.5){
  int i=clamp(int(UV.x+.5)-1,0,3);
  vec3 v=VERTEX-pivots[i];
  vec4 motion=wheel_pose[i];
  v.xy=turn(v.xy,motion.x);
  v.xz=turn(v.xz,motion.y);
  NORMAL.xy=turn(NORMAL.xy,motion.x);
  NORMAL.xz=turn(NORMAL.xz,motion.y);
  VERTEX=v+pivots[i]+vec3(0.,motion.z,0.);
 }
 alt=VERTEX.y;local=VERTEX;
}
void fragment(){
 vec3 normal=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
 bool glass=abs(COLOR.a-.333)<.04;
 vec3 paint=mix(pow(COLOR.rgb,vec3(2.2)),finish.rgb,step(.94,COLOR.a)*finish.a);
 float edge=pow(1.-max(dot(normalize(NORMAL),VIEW),0.),3.);
 if(glass) {
  vec3 sky=reflect(-(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz,normal);
  paint=vec3(.047,.101,.134)+vec3(.082,.139,.174)*(.6+.4*sky.y+.22*sin(12.*sky.y));
  float band=local.x+local.z*.83-alt*.52;
  float glint=1.-smoothstep(.04,.135,abs(band-.04));
  glint+=.7*(1.-smoothstep(.008,.026,abs(band-.216)));
  paint*=.67+.49*smoothstep(.78,1.47,alt);
  paint+=vec3(.048,.067,.072)*glint*smoothstep(.74,1.16,alt);
 }
 ALBEDO=paint*(.74+.26*smoothstep(.17,.84,alt));
 EMISSION=.067*paint+edge*(glass?.077:.019);
 if(driven && abs(local.x)>1.29 && abs(local.z)>.3 && alt>.28 && alt<1.03){
  vec3 rgb=COLOR.rgb*255.;
  bool front=local.x>0.;
  bool head=front && min(length(rgb-vec3(255,228,161)),length(rgb-vec3(255,241,211)))<6.;
  bool tail=!front && length(rgb-vec3(191,100,80))<6.;
  bool amber=min(length(rgb-vec3(219,171,97)),length(rgb-vec3(223,153,72)))<6.;
  if(head) EMISSION+=lights.x*vec3(4.8,3.65,1.96);
  if(tail) EMISSION+=vec3(1.,.038,.009)*(.71*lights.x+4.*lights.y);
  if(amber && !front) EMISSION+=lights.z*vec3(3.,2.77,2.21);
  if((amber || head) && lights.w*local.z>.15)EMISSION=vec3(5.,1.39,.012);
 }
 SPECULAR=glass?.47:.23;
 ROUGHNESS=glass?.24:(abs(COLOR.a-.667)<.04?.31:.49);
}
