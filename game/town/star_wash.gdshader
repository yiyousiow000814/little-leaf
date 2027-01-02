shader_type spatial;
render_mode cull_disabled, specular_disabled;
// Each triangle carries its distance below the hanging rail in vertex alpha.
uniform float rain = 0.;
void vertex() {
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float gust=sin(TIME*2.08+p.x*.54+p.z*.41)+.42*sin(TIME*3.46+p.x*1.8-p.z*.8);
	VERTEX+=NORMAL*(.065*gust*COLOR.a);
}
void fragment(){
	if(rain>.1)discard;
	ALBEDO=pow(COLOR.rgb,vec3(2.2))*.73;
	ROUGHNESS=.92;
}
