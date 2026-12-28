shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
uniform sampler2D grain : repeat_enable,filter_linear_mipmap;
uniform sampler2D elevation : repeat_disable,filter_linear;
uniform vec4 extent;
varying vec3 place;
void vertex(){
 place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
 vec2 p=place.xz;
 vec2 scroll=TIME*vec2(.29,.083);
 vec2 uv=(p-extent.xy+.5)/(extent.zw+1.);
 float bed=texture(elevation,uv).r;
 float a=texture(grain,(p*vec2(1.,3.2)+scroll)/52.).r-.5;
 float b=texture(grain,(p*vec2(1.5,6.)-scroll.yx)/74.).r-.5;
 float glint=smoothstep(.257,.394,a+b)*.34;
 float depth=smoothstep(.07,.83,place.y-bed);
 vec3 shallow=vec3(.31,.63,.64);
 vec3 deep=vec3(.135,.497,.535);
 vec3 tint=mix(shallow,deep,depth);
 tint=mix(tint,COLOR.rgb,.36);
 tint+=glint*vec3(.58,.65,.59)+.04*(b-a);
 NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4(.15*a,0.,.14*b,0.)).xyz);
 ALBEDO=pow(tint,vec3(2.13));
 ROUGHNESS=.25-.06*a;
 SPECULAR=.37;
}
