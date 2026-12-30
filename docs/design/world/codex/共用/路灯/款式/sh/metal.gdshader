shader_type spatial;
// Painted metal, clay, stone: soft light, a cool edge from the evening sky, warm wash from the lamp's own light (COLOR.r).
render_mode cull_disabled;
uniform vec3 base : source_color = vec3(.5);
uniform vec3 dark : source_color = vec3(.1);
uniform vec3 wash : source_color = vec3(1.,.7,.4);
uniform vec3 sky : source_color = vec3(.45,.55,.85);
uniform float lit = 1.;
uniform float rim = .35;
uniform float gloss = .5;
uniform float strata = 0.;
varying vec3 o;
void vertex(){ o = VERTEX; }
void fragment(){
	vec3 n = normalize(NORMAL);
	float f = pow(1.-clamp(abs(dot(n,VIEW)),0.,1.),2.6);
	vec3 c = mix(dark,base,.55+.45*clamp((INV_VIEW_MATRIX*vec4(n,0.)).y*.5+.55,0.,1.));
	if(strata>0.){
		float b = sin(o.y*21.+1.7*sin(o.x*4.+o.y*3.)+.8*sin(o.z*7.));
		c = mix(c,c*vec3(1.18,1.05,.92),smoothstep(.2,.8,b)*strata);
		c = mix(c,c*vec3(.74,.62,.62),smoothstep(.55,.95,-b)*strata);
	}
	ALBEDO = c; ROUGHNESS = 1.-gloss; SPECULAR = .4*gloss; METALLIC = 0.;
	float g = COLOR.r*lit;
	vec3 e;
	if(strata>0.){
		// light bounced from clay to clay: gold where it is strong, then orange, then deep red-violet
		vec3 a = mix(vec3(.10,.012,.03),vec3(.55,.05,.06),smoothstep(.02,.34,g));
		a = mix(a,vec3(1.,.36,.07),smoothstep(.25,.62,g));
		a = mix(a,vec3(1.,.74,.36),smoothstep(.6,1.,g));
		e = a*smoothstep(0.,.16,g)*(.22+.95*g);
		e *= 1.+.05*sin(o.y*21.+1.7*sin(o.x*4.+o.y*3.)+.8*sin(o.z*7.));
	} else e = wash*c*g*2.2+wash*g*g*.12;
	EMISSION = e+sky*f*rim*(.25+.75*clamp((INV_VIEW_MATRIX*vec4(n,0.)).y*.5+.6,0.,1.));
}
