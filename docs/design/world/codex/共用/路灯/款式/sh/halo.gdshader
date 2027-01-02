shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform vec3 hue : source_color = vec3(1.,.7,.4); uniform float power = .3;
uniform vec2 size = vec2(1.);
void vertex(){
	vec3 c = MODEL_MATRIX[3].xyz; vec3 r = INV_VIEW_MATRIX[0].xyz; vec3 u = vec3(0.,1.,0.);
	VERTEX = (inverse(MODEL_MATRIX)*vec4(c+r*VERTEX.x*size.x+u*VERTEX.y*size.y,1.)).xyz;
}
void fragment(){ float d = length(UV-.5)*2.; ALBEDO = hue*power*pow(clamp(1.-d,0.,1.),2.2); }
