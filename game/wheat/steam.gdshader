shader_type spatial;
render_mode unshaded,depth_draw_never,cull_back;
varying float veil;
void vertex(){
 float phase=TIME*1.75-VERTEX.y*2.25;
 veil=.5+.5*sin(phase);
 VERTEX.y+=.148*sin(phase-.97);
 VERTEX.x+=.18*sin(phase*.55);
}
void fragment(){
 ALBEDO=vec3(1.,.95,.85);
 ALPHA=.18*veil;
}
