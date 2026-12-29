shader_type spatial;
render_mode cull_disabled;
uniform float hour=12.;
uniform float day=1.;
varying vec3 pane_pos;
void vertex(){
	pane_pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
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
	// Broad sky streaks, fixed to each facade, fade before they alias.
	float slope=pane_pos.y*.18+(pane_pos.x+pane_pos.z)*.11;
	float band=abs(fract(slope)-.5);
	float streak=(1.-smoothstep(.026,.05,band))+.55*(1.-smoothstep(.004,.016,abs(band-.072)));
	ALBEDO+=vec3(.095,.135,.158)*streak*day*(1.-smoothstep(16.,48.,length(VERTEX)));
	EMISSION=lit ? hue*.8 : ALBEDO*(.035+.12*day);
	ROUGHNESS=.38;
}
