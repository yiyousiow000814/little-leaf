// The existing clear sky stays in charge until a front is actually present.
uniform float front = 0.;
uniform float storm_time = 0.;
uniform vec2 air = vec2(0.,1.);
uniform vec3 palette[5];
uniform vec3 bank[4];
uniform vec2 strike;
uniform float flash;
uniform float bolt;
uniform float halo_angle;
uniform sampler2D discharge : filter_linear_mipmap, repeat_disable;

vec3 storm_clouds(vec3 v, float h){
	float t = storm_time;
	float lift = max(0., asin(clamp(h,0.,1.)));
	vec2 facing = v.xz/max(.001,length(v.xz));
	vec2 horizontal = vec2(air.y,-air.x);
	float along = dot(facing,air);
	float span = dot(facing,horizontal);
	vec3 clear = mix(palette[0],palette[1],smoothstep(0.,.12,h));
	clear = mix(clear,palette[2],smoothstep(.12,.36,h));
	clear = mix(clear,palette[3],smoothstep(.36,.72,h));
	clear = mix(clear,palette[4],smoothstep(.72,1.,h));
	float shift = t*12.;
	vec2 plane = v.xz/max(.047,h)*516. - air*shift;
	float n = banks(plane/610.);
	float relief = banks(plane/610.+vec2(.065,-.084));
	float cover = smoothstep(0.,120.,t)*(1.-smoothstep(340.,450.,t));
	float deck = smoothstep(-.15,.14,lift - mix(.86,.088,cover)+.24*(n-.5));
	deck *= smoothstep(0.,.23,cover)*(1.-smoothstep(340.,450.,t));
	deck *= smoothstep(.06,.17,lift);
	vec3 roll=mix(bank[2],bank[1],smoothstep(.27,.64,n));
	roll=mix(roll,bank[0],smoothstep(.59,.78,n)*.74);
	roll=mix(roll,bank[3],smoothstep(.04,.12,n-relief)*.45);
	float approaching=1.-smoothstep(0.,180.,t);
	float departing=smoothstep(390.,540.,t);
	float wall_km=6.*(approaching+departing);
	float face=along*(t<300.?-1.:1.);
	float side=smoothstep(.63,.71,face);
	float wall_shift=atan(.79,max(.06,wall_km))-.14;
	vec2 wp=vec2(span*6.,(lift-wall_shift)*5.);
	float body=banks(wp+vec2(.0009*shift,2.));
	// The overlapping lobes are crisp and their bases share the rain shelf.
	float scallops=0.;
	for(int i=-1;i<=1;i++){
		float id=floor(wp.x*1.8)+float(i);
		vec2 centre=vec2((id+.5)/1.8,.99+.31*hash(vec2(id,27.)));
		scallops=max(scallops,.53-length(wp-centre)+.34*(body-.5));
	}
	float top=smoothstep(-.03,.03,max(scallops,.89-wp.y+.28*(body-.5)));
	float base=smoothstep(.02,.065,wp.y+.13*(body-.5));
	float wall=side*top*base*smoothstep(.85,2.,wall_km);
	vec3 front_color=mix(bank[2],bank[0],smoothstep(.44,1.51,wp.y+.74*(body-.43)));
	front_color=mix(front_color,bank[3],.35*smoothstep(.36,.69,body));
	float sheets=0.;
	for(int i=0;i<3;i++){
		float c=float(i)*.43-.39;
		sheets=max(sheets,1.-smoothstep(.038,.144,abs(span+c+.2*lift+.04*body)));
	}
	clear=mix(clear,vec3(.333,.384,.494),.6*side*sheets*(1.-base)*smoothstep(.85,2.,wall_km));
	clear=mix(clear,front_color,wall);
	clear=mix(clear,roll,deck);
	float offset=acos(clamp(dot(facing,strike),-1.,1.));
	float halo=1.-smoothstep(0.,max(halo_angle,.01),offset);
	clear+=flash*halo*vec3(.63,.62,.92)*max(deck,wall);
	if(bolt>0. && offset<.34){
		vec2 uv=vec2(.5+dot(facing,vec2(strike.y,-strike.x))/.585,1.-lift/.57);
		if(uv.x>0. && uv.x<1. && uv.y>0. && uv.y<1.){
			float core=textureLod(discharge,uv,0.).r;
			float bloom=textureLod(discharge,uv,3.).r+textureLod(discharge,uv,5.).r;
			clear+=bolt*smoothstep(0.,.12,uv.y)*(vec3(.914,.902,1.)*core*2.+vec3(.651,.643,.941)*bloom);
		}
	}
	float radius=degrees(acos(clamp(dot(-sun_dir,v),-1.,1.)));
	if(daylight>.99 && sun_dir.y>0. && sun_dir.y<.642788 && radius>40. && radius<42.){
		vec3 prism=mix(vec3(.55,.32,1.),vec3(.1,.59,1.),smoothstep(40.,40.55,radius));
		prism=mix(prism,vec3(.22,.98,.58),smoothstep(40.55,41.,radius));
		prism=mix(prism,vec3(1.,.86,.25),smoothstep(41.,41.48,radius));
		prism=mix(prism,vec3(1.,.22,.26),smoothstep(41.48,42.,radius));
		float bow=.34*smoothstep(420.,450.,t)*(1.-smoothstep(485.,520.,t));
		clear=mix(clear,prism,bow*smoothstep(40.,40.28,radius)*(1.-smoothstep(41.7,42.,radius)));
	}
	return clear;
}
