shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 wheat;
varying vec3 p;
float hash(vec2 xy) {
	vec3 v=fract(xy.xyx*vec3(.1031,.103,.0973));
	v+=dot(v,v.yzx+33.33);
	return fract((v.x+v.y)*v.z);
}
void vertex() {
	p=VERTEX;
}
void fragment() {
	float footprint=max(length(dFdx(p)),length(dFdy(p)));
	float arc=atan(p.x,p.z)/6.2831853+.5;
	ROUGHNESS=.75;
	if (UV.x>1.5) {
		// Scatter overlapping husks across cell boundaries; a second bed
		// underneath keeps shadows from forming regular rows of dots.
		vec2 xy=mat2(vec2(.86,.51),vec2(-.51,.86))*p.xz*74.+UV.y;
		xy+=sin(p.zx*24.+p.y*14.)*.83;
		float fine=1.-smoothstep(.002,.011,footprint);
		float grain=0.;
		if (fine>0.) {
			for(int a=-1;a<=1;a++) for(int b=-1;b<=1;b++) {
				vec2 id=floor(xy)+vec2(float(a),float(b));
				float seed=hash(id);
				vec2 point=xy-id-.5-.91*(vec2(hash(id+.73),hash(id-.39))-.5);
				float angle=seed*3.142;
				vec2 axis=vec2(cos(angle),sin(angle));
				vec2 k=vec2(dot(point,axis),dot(point,vec2(axis.y,-axis.x)));
				float edge=length(k*vec2(1.74,3.21));
				float glint=.29+.31*hash(id+2.8)+.26*k.y;
				grain=max(grain,glint*(1.-smoothstep(.44,1.16,edge)));
			}
		}
		float chaff=sin(41.*p.x+sin(p.z*36.))*sin(p.z*53.+p.y*12.);
		float shade=.72+smoothstep(.4,.78,p.y)*.25;
		vec3 c=wheat*shade*(.98+fine*(grain-.218)+.048*chaff*(1.-smoothstep(.018,.065,footprint)));
		ALBEDO=c;
		EMISSION=c*.035;
		ROUGHNESS=.94;
	} else if (UV.x>.5) {
		float stud=length(vec2((fract(arc*24.)-.5)*.34,mod(p.y-.1+.114,.228)-.114));
		ALBEDO=mix(vec3(.082,.058,.047),vec3(.42,.29,.13),1.-smoothstep(.007,.013,stud));
		ROUGHNESS=.48;
		METALLIC=.47;
	} else {
		float u=arc*40.;
		float joint=smoothstep(.002,.016+footprint,abs(fract(u+.5)-.5));
		float growth=cos(51.*u+1.7*sin(11.*p.y+u));
		ALBEDO=vec3(.32,.137,.049)*(.6+.42*joint)*(.85+.23*hash(vec2(floor(u+.5),.2))+.061*growth*(1.-smoothstep(.005,.025,footprint)));
	}
}
