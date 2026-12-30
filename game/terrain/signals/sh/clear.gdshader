shader_type spatial;
render_mode cull_disabled, depth_draw_never, blend_mix, unshaded, shadows_disabled;
uniform float day = 1.; uniform vec3 glowcol : source_color; uniform vec3 lamp; uniform float tint = 0.; uniform float body = .05; uniform float veil = 1.;
varying vec3 o; void vertex(){ o = VERTEX; }
void fragment(){
	vec3 n = normalize(NORMAL); if(dot(n,VIEW)<0.) n = -n; float fr = pow(1.-dot(n,VIEW),2.6); vec3 rf = reflect(-VIEW,n); float ry = (INV_VIEW_MATRIX*vec4(rf,0.)).y;
	float s = o.y*2.1+o.x*2.6; float band = smoothstep(.30,.33,fract(s))*smoothstep(.52,.49,fract(s))+.6*smoothstep(.58,.60,fract(s))*smoothstep(.65,.63,fract(s));
	float near = 1.-smoothstep(.12,.34,distance(o,lamp));
	vec3 c = mix(vec3(.34,.36,.60),vec3(.80,.90,1.),day); ALBEDO = mix(c*(.8+.3*smoothstep(-.2,.7,ry)),glowcol*(veil<.9?.8:1.),near*(veil<.9?1.:.75));
	ALPHA = clamp(body+.55*fr+band*.10*veil+near*(tint-.03),0.,.8);
}
