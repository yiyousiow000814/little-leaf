shader_type spatial;
uniform bool graded=false;
render_mode cull_disabled,diffuse_lambert_wrap;
varying vec3 wp;
void vertex(){
 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 float t=TIME*.83+wp.z*.64+wp.x*.37;
 VERTEX.x+=.018*(sin(t)+.45*sin(t*2.43))*smoothstep(.15,.74,COLOR.g);
}
void fragment(){
 vec3 c=COLOR.rgb*(.98+.052*sin(wp.x+wp.y*3.+wp.z*.7));
 if(graded)c*=vec3(1.02,1.0,.72);
 ALBEDO=pow(c,vec3(2.13));
 BACKLIGHT=.153*ALBEDO;
 ROUGHNESS=.84;
}
