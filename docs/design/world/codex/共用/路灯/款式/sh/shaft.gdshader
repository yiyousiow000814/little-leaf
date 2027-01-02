shader_type spatial;
// The warm shaft behind the slits: brightest in the middle, honey towards the ends.
render_mode unshaded; uniform float lit = 1.; uniform sampler2D fibre : repeat_enable, filter_linear_mipmap; varying vec3 o; varying float q;
void vertex(){ o = VERTEX; q = COLOR.r; }
void fragment(){ float m = exp(-pow((q-.45)*2.9,2.)); vec3 c = mix(vec3(.62,.20,.045),vec3(1.55,.92,.40),m)*(.9+.2*texture(fibre,o.xy*3.+o.z).r); ALBEDO = mix(vec3(.17,.11,.075)*(.6+.5*q),c,lit); }
