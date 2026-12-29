shader_type spatial;
render_mode cull_disabled;
uniform int first_pane = -1;
uniform int second_pane = -1;
uniform float glow;
uniform bool whole_shop = false;
varying flat float lit;
varying float height;

void vertex(){
	// Six contiguous vertices per opening in the non-indexed Pane5 stream.
	int pane=VERTEX_ID/6;
	lit=(whole_shop || pane==first_pane || pane==second_pane)?1.:0.;
	height=VERTEX.y;
}

void fragment(){
	vec3 clear=vec3(.3931,.7484,.9331);
	float amount=lit*clamp(glow,0.,1.);
	float facing=abs(dot(NORMAL,VIEW));
	float edge=.69+.31*smoothstep(.0,.55,facing);
	vec3 light=vec3(1.,.563,.161)*edge*(.93+.07*sin(height*3.1));
	ROUGHNESS=.29;
	ALBEDO=mix(clear,light,amount);
	EMISSION=light*amount;
	ALPHA=mix(.32,.97,amount);
}
