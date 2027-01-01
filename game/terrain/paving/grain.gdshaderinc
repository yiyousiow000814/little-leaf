float speck(vec2 p) {
	vec3 a = fract(p.xyx * vec3(.1031,.11369,.13787));
	a += dot(a,a.yzx + 43.14);
	return fract((a.x+a.y)*a.z);
}

float wash(vec2 xy) {
	vec2 p=floor(xy);
	vec2 t=smoothstep(vec2(0.),vec2(1.),fract(xy));
	return mix(mix(speck(p),speck(p+vec2(1.,0.)),t.x),
		mix(speck(p+vec2(0.,1.)),speck(p+vec2(1.)),t.x),t.y);
}

float pavement_noise(vec2 pos,float proximity){
	float wear=wash(pos*.163)-.5;
	float grit=speck(floor(pos*17.))-.5;
	float grain=1.-smoothstep(.014,.052,max(fwidth(pos.x),fwidth(pos.y)));
	return .061*wear+.062*grit*proximity*grain;
}
