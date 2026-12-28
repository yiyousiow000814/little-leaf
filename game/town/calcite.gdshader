shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
varying vec3 point;
void vertex(){point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 uv=point.xz;
 float frost=texture(grain,uv*.023).r;
 float seam=fract(point.y*2.7+frost*.27+sin(uv.x+uv.y)*.16);
 float layer=smoothstep(.12,.27,seam)*(1.-smoothstep(.3,.88,seam));
 float rim=smoothstep(.3,.8,abs((INV_VIEW_MATRIX*vec4(NORMAL,0.)).y));
 vec3 col=COLOR.rgb*mix(.935+.077*layer,.997,rim)+vec3(.05,.045,.04)*(frost-.5);
 ALBEDO=pow(col,vec3(2.04));
 ROUGHNESS=.54;
}