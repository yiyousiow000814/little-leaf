shader_type spatial;
render_mode cull_disabled;
uniform float hour=12.;
uniform float day=1.;
void fragment(){
	vec3 plan=floor(COLOR.rgb*255.+.5);
	float a=plan.r*.5;
	float b=plan.g*.5;
	bool lit=plan.b>0. && (b<a ? hour>=a||hour<b : hour>=a&&hour<b);
	vec3 hue=plan.b<1.5 ? vec3(1.,.584,.254) :
			plan.b<2.5 ? vec3(1.,.673,.352) :
			plan.b<3.5 ? vec3(1.,.791,.527) : vec3(.896,.823,.631);
	float reflection=smoothstep(.05,.9,1.-abs(dot(VIEW,NORMAL)));
	ALBEDO=mix(vec3(.062,.135,.195),vec3(.3,.51,.65),reflection);
	EMISSION=lit ? hue*.8 : ALBEDO*(.035+.12*day);
	ROUGHNESS=.38;
}
