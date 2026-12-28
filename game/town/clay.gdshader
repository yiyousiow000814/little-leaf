shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap;
uniform sampler2D grain : repeat_enable,filter_linear_mipmap;
varying vec3 place;
void vertex(){place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 q=vec2(dot(place.xz,vec2(.759,.652)),place.y);
 float t=texture(grain,q*vec2(.005,.034)).r-.5;
 float scratch=texture(grain,q*vec2(.031,.261)).r-.5;
 float fleck=texture(grain,q*.45).r-.5;
 float stain=texture(grain,place.xz*.003+place.y*.002).r-.5;
 vec3 mud=COLOR.rgb*(1.+.075*t+.049*scratch+.102*fleck+.115*stain);
 ALBEDO=pow(mud,vec3(2.13));
 ROUGHNESS=.982;
}
