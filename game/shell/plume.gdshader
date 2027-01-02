shader_type spatial;
render_mode unshaded, depth_draw_never;
uniform float seconds;
varying float phase;
uniform float outlet=17.24;
void vertex(){
 float id=round((VERTEX.y-outlet)/.55);
 phase=fract(id/7.+seconds*.18);
 float dy=VERTEX.y-(outlet+.55*id);
 VERTEX.y=outlet-.16+phase*3.32+dy*(.98+phase);
 VERTEX.x+=phase*(.8+.18*sin(seconds+phase*4.));
 VERTEX.z+=phase*.21*sin(seconds*.73+phase*5.);
}
void fragment(){
 ALBEDO=vec3(.92,.88,.82);
 ALPHA=.25*(1.-phase)*smoothstep(.0,.14,phase)*pow(max(.0,dot(NORMAL,VIEW)),1.6);
}
