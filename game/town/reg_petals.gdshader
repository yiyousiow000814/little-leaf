shader_type spatial;
render_mode cull_disabled, specular_disabled;
void vertex(){
 float seed=float(INSTANCE_ID)*52.39;
 float h=fract(TIME*(.086+.04*fract(seed*.31))+seed);
 float phase=TIME*1.74+seed;
 float t=sin(phase);
 VERTEX.x*=1.-.56*abs(VERTEX.y);
 VERTEX.z+=VERTEX.y*VERTEX.y*.15;
 VERTEX.xy=mat2(vec2(cos(phase),t),vec2(-t,cos(phase)))*VERTEX.xy;
 VERTEX*=smoothstep(0.,.08,h)*(1.-smoothstep(.81,1.,h));
 VERTEX.z+=.64*t*VERTEX.x;
 VERTEX+=vec3(24.*h+4.7*t,-h*71.,6.*cos(phase*.79));
}
void fragment(){
 ALBEDO=vec3(1.,.63,.71);
 EMISSION=vec3(.088,.045,.052);
 ROUGHNESS=1.;
}
