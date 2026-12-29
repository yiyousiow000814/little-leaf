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
	vec3 husk=wheat*(p.x<0.?vec3(1.02,1.09,1.14):vec3(.87,.83,.79));
	ROUGHNESS=.75;
	if(UV.x>5.5){
		float run=UV.x>6.5?p.y:p.x*.89+p.z*.67;
		float t=UV.x>6.5?p.x+p.z*.37:p.y+.04*(p.z-.4*p.x);
		float knot=length(vec2((fract(run*.87+UV.y)-.5)*.53,mod(t+.03,.257)-.128));
		float bend=t+.007*sin(8.*run+12.*UV.y)+.0018*sin(31.*run)+.014*exp(-knot*42.);
		float annual=cos(bend*264.+1.8*sin(bend*67.)+UV.y*113.);
		float fiber=.079*sin(bend*940.+annual*2.7);
		float wear=(.10*annual+fiber)*(1.-smoothstep(.001,.016,footprint));
		float grain=.97+wear+.057*sin(39.*bend+17.*UV.y)-.27*exp(-knot*82.);
		ALBEDO=vec3(.43,.246,.123)*grain*UV.y*(.72+.28*smoothstep(.02,.44,p.y));
		EMISSION=ALBEDO*vec3(.125,.15,.19);
		ROUGHNESS=.77;
	} else if (UV.x>4.5) {
		ALBEDO=husk*UV.y*(.74+.26*smoothstep(.43,.86,p.y));
		ROUGHNESS=.92;
		EMISSION=ALBEDO*.16;
	} else if (UV.x>3.5) {
		ALBEDO=vec3(.52,.34,.155)*UV.y;
		EMISSION=ALBEDO*.12;
		METALLIC=.54;
		ROUGHNESS=.43;
	} else if (UV.x>2.5) {
		float along=(p.x+p.z)*.7071;
		float crosswise=(p.x-p.z)*.7071;
		float fibre=sin(crosswise*536.+3.*sin(9.*p.y+along*12.)+2.*sin(crosswise*138.));
		float wash=.82+.11*sin(crosswise*148.+fibre*.33+along*4.);
		ALBEDO=vec3(.57,.34,.14)*UV.y*(wash+.058*fibre);
		EMISSION=ALBEDO*.096;
		ROUGHNESS=.59;
	} else if (UV.x>1.5) {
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
				float glint=.27+.42*hash(id+2.8)+.55*k.y-.12*(1.-smoothstep(.0,.085,abs(k.y)));
				grain=max(grain,glint*(1.-smoothstep(.44,1.16,edge)));
			}
		}
		float chaff=sin(41.*p.x+sin(p.z*36.))*sin(p.z*53.+p.y*12.);
		float shade=.63+smoothstep(.39,.92,p.y)*.37;
		shade*=.76+.24*smoothstep(.02,.16,min(abs(p.x),1.22-length(p.xz)));
		vec3 c=husk*shade*(.98+fine*(grain-.218)+.048*chaff*(1.-smoothstep(.018,.065,footprint)));
		ALBEDO=c;
		EMISSION=c*.035;
		ROUGHNESS=.94;
	} else if (UV.x>.5) {
		ALBEDO=vec3(.115,.107,.10)*UV.y;
		EMISSION=ALBEDO*.108;
		ROUGHNESS=.53;
		METALLIC=.51;
	}
}
