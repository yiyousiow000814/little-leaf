shader_type spatial;
render_mode cull_disabled, depth_draw_never;
uniform float seconds;
varying vec2 pos;
varying float ripple;
void vertex(){
 pos=VERTEX.xz;
 ripple=COLOR.r;
}
void fragment(){
 vec2 q=pos-floor(pos/16.)*16.;
 float t=seconds;
 float wave=sin(22.*q.x+13.*q.y+t+sin(7.*q.y-t))*.42+.31*sin(27.*q.y+2.*sin(9.*q.x+.4*t)-1.4*t)+.27*cos(q.x*11.-9.*q.y-t);
 float gleam=smoothstep(.69,.99,wave);
 float opacity=.26+.19*(1.-abs(dot(NORMAL,VIEW)))+.31*gleam;
 ALBEDO=mix(vec3(.089,.344,.325),vec3(.82,.965,.902),gleam);
 ROUGHNESS=.26;
 SPECULAR=.41;
 ALPHA=ripple>.6 ? .14+.11*sin(4.*t+q.x*21.) : opacity;
}
