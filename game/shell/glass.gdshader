shader_type spatial;
render_mode cull_disabled, unshaded, depth_draw_never;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
varying vec3 p;
void vertex() {
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
 vec3 ray=normalize(p-CAMERA_POSITION_WORLD);
 vec3 n=normalize(mat3(INV_VIEW_MATRIX)*NORMAL);
 vec3 r=reflect(ray,n);
 float sky=smoothstep(-.19,.36,r.y);
 float fresnel=pow(1.-abs(dot(ray,n)),3.);
 vec2 uv=r.xz/(.84+abs(r.y));
 float cloud=smoothstep(.29,.89,texture(grain,uv*.045).r);
 vec3 reflection=mix(vec3(.026,.091,.085),mix(vec3(.156,.418,.583),vec3(.472,.641,.724),cloud),sky);
 float glint=pow(max(0.,dot(r,normalize(vec3(-.658,1.,.613)))),64.);
 ALBEDO=reflection+vec3(1.,.89,.68)*glint*.63;
 ALPHA=.23+.105*sky+.32*fresnel+.14*glint;
}
