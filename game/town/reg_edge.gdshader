shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
varying vec2 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
 vec3 c=COLOR.rgb;
 float detail=texture(grain,p/728.).r+.52*texture(grain,p/95.).r+.31*texture(grain,p/19.).r;
 c*=.983+.219*(detail-.915);
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.13));
 ROUGHNESS=.91;
}
