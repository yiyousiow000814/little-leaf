shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, world_vertex_coords;

uniform float daylight : hint_range(0.,1.) = 1.;
uniform float dusk : hint_range(0.,1.) = 0.;
uniform float rain : hint_range(0.,1.) = 0.;
uniform vec3 sun_dir = vec3(-.32,.43,-.84);
uniform sampler2D bed_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D bed_color : hint_screen_texture, repeat_disable, filter_linear;

varying vec3 sea_position;
varying vec2 swell_slope;
varying float surge;

float seed(vec2 cell) {
	vec3 q = fract(cell.xyx * vec3(.1031,.1030,.0973));
	q += dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}

float wash(vec2 p) {
	vec2 cell = floor(p);
	vec2 w = fract(p);
	w = w*w*(3.-2.*w);
	return mix(mix(seed(cell),seed(cell+vec2(1.,0.)),w.x),
			mix(seed(cell+vec2(0.,1.)),seed(cell+vec2(1.)),w.x),w.y);
}

void vertex() {
	// Small displacements on the close mesh. The slope travels out beyond
	// the displacement, where the sea grid can have much larger triangles.
	vec3 phase = vec3(dot(VERTEX.xz,vec2(.27,.94)),dot(VERTEX.xz,vec2(-.75,1.48)),
			dot(VERTEX.xz,vec2(1.21,.71))) - TIME*vec3(1.43,2.17,1.76);
	vec3 weights = vec3(.061,.023,.019)*(1.+rain*.61);
	vec3 gradient = weights*cos(phase);
	swell_slope = vec2(dot(gradient,vec3(.27,-.75,1.21)),dot(gradient,vec3(.94,1.48,.71)));
	float distance_xz = length(CAMERA_POSITION_WORLD.xz-VERTEX.xz);
	surge = dot(weights,sin(phase))*(1.-smoothstep(18.,62.,distance_xz));
	VERTEX.y += surge;
	sea_position = VERTEX;
}

// Signed displacement below the wave, in metres, independent of camera pitch.
float water_depth(vec2 uv, vec3 surface, mat4 inv_proj, mat4 inv_view) {
	float raw = textureLod(bed_depth,uv,0.).r;
	if (raw < .000001) { return 1000.; }
	#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
		raw = raw*2.-1.;
	#endif
	vec4 hit = inv_proj*vec4(uv*2.-1.,raw,1.);
	return surface.y-(inv_view*vec4(hit.xyz/hit.w,1.)).y;
}

// Optional world-space terrain elevations keep the same colour from every
// viewpoint. Outside the surveyed patch the opaque depth buffer is used.
uniform sampler2D bathymetry : filter_linear, repeat_disable;
uniform vec4 sea_rect=vec4(0.);

// Film between irregular pockets of air, torn by the undertow.
float bubbles(vec2 p, float aa) {
	vec2 id = floor(p);
	vec2 f = fract(p);
	vec2 best = vec2(4.);
	for (int i=-1;i<=1;i++) {
		for (int j=-1;j<=1;j++) {
			vec2 cell = vec2(float(i),float(j));
			float r = seed(id+cell);
			vec2 delta = cell+.13+.74*fract(vec2(12.31,29.73)*r)-f;
			float d = dot(delta,delta);
			best = vec2(min(best.x,d),min(best.y,max(best.x,d)));
		}
	}
	return 1.-smoothstep(.015,.105+aa,sqrt(best.y)-sqrt(best.x));
}

// Two spreading rings per drop. The radius is bounded inside its jittered cell.
float drops(vec2 p, float t, float px) {
	vec2 id = floor(p);
	float s = seed(id);
	vec2 center = .5+.29*(vec2(seed(id+2.7),seed(id-8.3))-.5);
	float age = fract(t*(1.4+s)+s*19.);
	float r = length(fract(p)-center)-.313*age;
	float width = .019+min(.041,px);
	float edge = 1.-smoothstep(.005,width,abs(r));
	float trail = 1.-smoothstep(.005,width,abs(r+.084));
	return (edge+.42*trail)*smoothstep(.01,.13,age)*(1.-smoothstep(.3,1.,age));
}

void fragment() {
	float t = TIME;
	vec2 q = sea_position.xz;
	vec3 ray = normalize(sea_position-CAMERA_POSITION_WORLD);
	float dist = length(sea_position-CAMERA_POSITION_WORLD);
	float px = length(fwidth(q));
	float bed = max(.0,water_depth(SCREEN_UV,sea_position,INV_PROJECTION_MATRIX,INV_VIEW_MATRIX));
	float near_weight = 1.-smoothstep(.06,.38,px);
	float far_weight = 1.-smoothstep(.34,2.9,px);
	vec2 wind = vec2(.138,-.43)*t;
	vec2 drift = vec2(wash(q*vec2(.51,1.67)+wind),wash(q*vec2(1.13,.73)-wind*.79))-.5;
	vec2 ripple = vec2(wash(q*vec2(1.42,5.26)+1.63*wind+drift),
			wash(q*vec2(2.46,4.38)-wind*1.39+drift.yx))-.5;
	vec2 slope = (swell_slope+.108*drift+.108*near_weight*ripple)*far_weight;
	float rings = 0.;
	if (rain>.001 && near_weight>.0) {
		rings = drops(q*2.06,t,px)+.61*drops(q.yx*3.47+1.2,t,px);
		rings *= near_weight*rain;
		slope += .06*rings*drift;
	}
	vec3 normal = normalize(vec3(-slope.x,1.,-slope.y));
	vec3 reflection = reflect(ray,normal);
	float fresnel = pow(1.-clamp(dot(normal,-ray),0.,1.),3.);
	float patch = .64*wash(q*.114+wind*.065)+.36*wash(q*.36+drift*.47);
	patch = mix(.5,patch,far_weight);
	float depth = bed;
	if (sea_rect.z>0. && sea_rect.w>0.) {
		vec2 uv=(q-sea_rect.xy)/sea_rect.zw;
		vec2 border=min(uv,1.-uv)*sea_rect.zw;
		float inner=smoothstep(.0,6.,min(border.x,border.y));
		float chart=max(0.,sea_position.y-textureLod(bathymetry,uv,0.).r);
		depth=mix(min(14.,bed),min(14.,chart),inner);
	}
	float shoal = smoothstep(.08,1.53,depth*(1.31-.67*patch));
	float offshore = smoothstep(.96,6.4,depth+1.57*(patch-.5));
	vec3 lagoon = mix(vec3(.36,.823,.726),vec3(.115,.619,.621),shoal);
	vec3 deep = mix(vec3(.133,.522,.622),vec3(.138,.433,.576),smoothstep(5.,14.,depth));
	vec3 water = mix(lagoon,deep,offshore)*(.87+.26*patch+.13*drift.y*far_weight);
	vec3 light = mix(vec3(.174,.29,.448),vec3(1.),daylight);
	water *= light;
	water = mix(water,vec3(.184,.312,.428),.39*dusk);
	water = mix(water,vec3(.067,.178,.249)*light,rain*.57);
	vec3 horizon = mix(vec3(.073,.137,.236),vec3(.716,.888,.981),daylight);
	horizon = mix(horizon,vec3(1.,.435,.231),dusk*.83);
	horizon = mix(horizon,vec3(.313,.412,.51)*light,.79*rain);
	vec3 sky = mix(horizon,vec3(.114,.442,.734)*light,smoothstep(.0,.56,reflection.y));

	if (bed<6.) {
		// Reject refraction that would sample above-water sand or a foreground object.
		vec2 offset = slope*.054*smoothstep(.0,.57,depth)*near_weight;
		vec2 uv = clamp(SCREEN_UV+offset,vec2(.001),vec2(.999));
		if (water_depth(uv,sea_position,INV_PROJECTION_MATRIX,INV_VIEW_MATRIX)<.01) {
			uv = SCREEN_UV;
		}
		vec3 sand = textureLod(bed_color,uv,0.).rgb;
		#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
			// The palette is in display space. Forward+ supplies a linear seabed.
			sand = pow(max(sand,vec3(0.)),vec3(1./2.2));
		#endif
		float prism = wash(q*1.34+drift*.87+ripple*.21+wind*.39);
		float net = 1.-smoothstep(.017,.095,abs(prism-.5));
		sand *= mix(vec3(1.),vec3(.48,1.04,.99),smoothstep(.0,1.26,depth));
		sand += vec3(.136,.203,.147)*net*near_weight*daylight*(1.-rain)*smoothstep(.036,.29,depth);
		water = mix(water,sand,exp(-1.6*bed)*(1.-smoothstep(2.,6.,bed)));
	}
	water = mix(water,sky,(.055+.43*fresnel)*smoothstep(.0,.44,depth));
	// Long broken light tracks follow the sky, including the moon opposite the sun.
	vec3 solar = normalize(sun_dir);
	vec3 source = solar.y<0. ? -solar : solar;
	vec3 tint = solar.y<0. ? vec3(.348,.506,.674) : mix(vec3(1.,.918,.702),vec3(1.,.499,.14),dusk);
	float facing = max(.0,dot(reflection,source));
	float path = exp(-23.*(1.-facing));
	float dash = smoothstep(.59,.87,wash(q*vec2(1.33,8.31)+drift*2.71+wind*2.04));
	float sparkle = pow(facing,327.)+.72*dash*path*far_weight;
	float line = wash(q*vec2(2.65,9.3)+drift*2.36+wind*1.57+1.91*ripple);
	float crest_glint = smoothstep(.66,.89,line)*smoothstep(.51,.71,drift.y+.47);
	water += vec3(.64,.85,.867)*crest_glint*far_weight*light*.25*(1.-rain);
	float visibility = smoothstep(-.02,.045,abs(solar.y))*(1.-rain*.98);
	water += tint*(.178*path+1.37*sparkle)*visibility*smoothstep(.0,.28,depth);
	water += vec3(.49,.75,.81)*light*rings*.41;

	if (depth<1.75) {
		// Retreating wash follows the depth contour around rocks as well as sand.
		vec2 flow = q+drift*.32+ripple*.092+vec2(.12,-.28)*sin(t*.76+4.*patch);
		float grain = wash(flow*11.6+wind*.68);
		float froth = wash(flow*3.6+wind*.71);
		float surge_noise = wash(flow*.925+wind*.31);
		float cell = bubbles(flow*8.42+wind*.64+.82*ripple,min(.19,px*2.));
		float lip = max(.0,depth+.127*(froth-.5)+.183*(surge_noise-.5));
		float flush = (1.-smoothstep(.016,.34+.19*patch,lip));
		float roll = sin(lip*5.41+t*1.71+3.81*patch+1.64*drift.y);
		float crest = smoothstep(.36,1.,roll)*(1.-smoothstep(.18,1.41,lip));
		float bubbles_mask = smoothstep(.21,.81,.58*froth+.47*grain+.41*(surge_noise-.5));
		float washout = flush*(.043+.96*bubbles_mask+.34*cell);
		float spray = crest*smoothstep(.23,.66,surge_noise)*(.063+.37*cell+.81*bubbles_mask);
		float lace = max(washout,spray)*mix(.44,1.19,grain);
		water *= 1.-.123*flush*(1.-bubbles_mask);
		vec3 foam = mix(vec3(.31,.399,.54),vec3(.834,.941,.889),daylight);
		foam = mix(foam,vec3(1.,.75,.54),.44*dusk);
		water = mix(water,foam,min(.95,lace*far_weight)*smoothstep(.0,.012,depth));
	}
	water = mix(water,horizon,.62*smoothstep(47.,590.,dist));
	ALBEDO = max(vec3(.0),water);
	#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
		ALBEDO = pow(ALBEDO,vec3(2.2));
	#endif
}
