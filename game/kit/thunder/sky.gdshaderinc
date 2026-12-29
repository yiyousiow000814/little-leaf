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
	// Use signed distances for the full wall. Clamping the empty side to
	// zero makes smoothstep leave a half-opaque rectangle above the clouds.
	float side = smoothstep(.64,.87,face);
	float wall_shift=atan(.41,max(.04,wall_km))-.070;
	vec2 wp=vec2(span*5.45,(lift-wall_shift)*5.5);
	float body=banks(wp*1.9+vec2(.0009*shift,2.));
	float detail=banks(wp*8.9+vec2(3.2,.0011*shift));
	vec2 drift=vec2(body-.5,detail-.5);
	vec2 q=wp+vec2(.19,.24)*drift+.13*vec2(drift.y,drift.x);
	q.y+=1.65*(1.-side);
	float scallops=-1.;
	float relief_sun=0.;
	float facing_sun=dot(horizontal,sun_dir.xz);
	// Lower shoulders overlap higher banks. Vary spacing and shear so the
	// different scales read as billowing cloud rather than a repeated row.
	for(int layer=0;layer<3;layer++){
		float tier=float(layer);
		float cells=1.16+tier*.77;
		float x=(q.x+3.1*tier)*cells;
		float ridge=-1.;
		float light=0.;
		for(int i=-1;i<=1;i++){
			float id=floor(x)+float(i);
			float rnd=hash(vec2(id,27.+tier));
			float radius=(.64+.33*rnd)/cells;
			vec2 center=vec2((id+.24+.53*hash(vec2(id,-9.+tier)))/cells-3.1*tier,
				.91-.28*tier+.39*rnd);
			vec2 local=(q-center)/radius;
			local.x+=.23*local.y;
			float ball=1.-length(local);
			if(ball>ridge){
				ridge=ball;
				light=.49+.39*local.y+.29*local.x*facing_sun+.46*drift.x+.56*drift.y;
			}
		}
		relief_sun=mix(relief_sun,light,smoothstep(-.13,.045,ridge));
		scallops=max(scallops,ridge);
	}
	float top=smoothstep(-.06,.03,max(scallops,.58-q.y+.21*drift.x));
	float base=smoothstep(.0,.09,wp.y+.23*drift.x+.14*drift.y);
	float wall=top*base*smoothstep(.65,2.1,wall_km)*smoothstep(.0,.43,side*(1.+drift.x));
	float sunlight=clamp(.63*relief_sun+.43*smoothstep(.12,1.31,wp.y),0.,1.);
	vec3 front_color=mix(bank[2],bank[1],smoothstep(.15,.44,sunlight));
	front_color=mix(front_color,bank[0],smoothstep(.39,.82,sunlight));
	front_color=mix(front_color,bank[3],.27*(1.-smoothstep(.03,.15,scallops)));
	front_color=mix(front_color,palette[0],daylight*.72*smoothstep(.43,.95,sunlight));
	float sheets=0.;
	for(int i=0;i<3;i++){
		float c=float(i)*.43-.39;
		float slope=span+c+.25*lift+.028*body;
		float shower=1.-smoothstep(.034,.156,abs(slope));
		sheets=max(sheets,shower*(.67+.33*banks(vec2(210.*slope,t*.24))));
	}
	clear=mix(clear,front_color,wall);
	clear=mix(clear,vec3(.333,.384,.494),.6*side*sheets*(1.-smoothstep(.0,.81,wp.y))*smoothstep(.85,2.,wall_km));
	// Leave scattered, wind-advected tufts overhead where the front has
	// passed. Their coverage drops with the palette as clear sky returns.
	float tufts=smoothstep(.42,.69,n+.081*drift.y);
	float break_up=smoothstep(360.,434.,t)*(1.-smoothstep(458.,537.,t));
	clear=mix(clear,mix(bank[1],bank[0],smoothstep(.0,.225,n-relief+.092)),tufts*break_up*smoothstep(.02,.27,lift)*.78);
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
