// UV2: negative rigid IDs slide left, UV2.y is signed door travel (metres).
uniform float gate_open = 0.;
vec3 shuttle_slide(vec2 joint){
	if (joint.x>=-.5 || gate_open<=0.) return vec3(0.);
	return vec3((-.162+.135*(joint.x+1.))*smoothstep(0.,.27,gate_open),
		0.,joint.y*smoothstep(.27,1.,gate_open));
}
