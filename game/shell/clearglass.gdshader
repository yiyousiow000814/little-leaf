shader_type spatial;
render_mode cull_disabled,unshaded,depth_draw_never;
void fragment(){
 vec3 ray=normalize(-VIEW);
 vec3 r=reflect(ray,NORMAL);
 float fresnel=pow(1.-abs(dot(ray,NORMAL)),4.);
 float glint=pow(max(0.,dot(r,normalize(vec3(.34,.65,.37)))),36.);
 ALBEDO=mix(vec3(.67,.895,.847),vec3(1.,1.,.976),glint);
 ALPHA=.024+.073*fresnel+.18*glint;
}
