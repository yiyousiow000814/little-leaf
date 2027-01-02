shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;

varying vec2 yard;

void vertex(){
	yard=VERTEX.xz;
}

float random_cell(vec2 p){
	vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
	q+=dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}

float gravel(vec2 p){
	vec2 q=floor(p);
	vec2 t=smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(random_cell(q),random_cell(q+vec2(1.,0.)),t.x),
		mix(random_cell(q+vec2(0.,1.)),random_cell(q+1.),t.x),t.y);
}

void fragment(){
	// A light sand aggregate, with quiet variation at street distance.
	float grain=gravel(yard*12.);
	float cloud=gravel(yard*.74);
	float fine=gravel(yard*48.);
	vec3 base=mix(vec3(.196,.166,.132),vec3(.278,.229,.173),cloud);
	base*=1.+.091*(grain-.5)+.131*(fine-.5);
	// Roll off the aggregate into the dirt beside the shoulder.
	float edge=smoothstep(.07,.98,UV.x+(.5-grain)*.21);
	base=mix(base,vec3(.178,.129,.079)*(.79+.34*grain),edge);
	vec3 paint=vec3(.543,.493,.372)*(.91+.12*fine);
	ALBEDO=mix(base,paint,UV.y*.92);
	ROUGHNESS=.97;
}
