shader_type spatial;
render_mode cull_disabled,depth_draw_never;
varying vec3 wp;
void vertex(){wp=VERTEX;}
void fragment(){
 float fres=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),2.5);
 float q=wp.x*.597+wp.z*.552-wp.y*.543+dot(VIEW,vec3(.7,.568,.21));
 float streak=smoothstep(.949,.991,cos(q*4.32))*.26+smoothstep(.56,.996,cos(q*4.32+.92))*.17;
 ALBEDO=mix(vec3(.057,.21,.227),vec3(.743,.962,1.),streak);
 SPECULAR=.75;
 ROUGHNESS=.194;
 ALPHA=.203+fres*.38+streak*.421;
 EMISSION=vec3(.081,.128,.157)+streak*.57;
}
