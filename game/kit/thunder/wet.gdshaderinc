// Disabled by default. Normals passed here are in world space.
uniform vec3 storm_one;
uniform vec3 storm_two;
uniform bool pair_only = false;
float room_power(vec3 local_p){
	if (!pair_only)return 1.;
	return step(min(distance(local_p,storm_one),distance(local_p,storm_two)),1.37);
}
// Road materials receive the active pool positions from the district.
// A vertical bloom in the reflected ray, broken up by the wet surface.
uniform int wet_light_count = 0;
uniform vec4 wet_lights[8];
uniform float storm_amount = 0.;
uniform float storm_wet = 0.;
uniform float storm_pool = 0.;
uniform float storm_time = 0.;
uniform vec2 storm_air;
uniform vec2 storm_origin;

void storm_finish(vec3 world_point, vec3 up, vec3 eye, bool soft, float grain_value,
                  inout vec3 albedo, inout float rough){
	float sweep=dot(world_point.xz-storm_origin,storm_air);
	float shadow=1.-smoothstep(-60.,60.,sweep-12.*(storm_time-90.));
	shadow*=smoothstep(60.,75.,storm_time)*(1.-smoothstep(106.,120.,storm_time));
	albedo*=mix(vec3(1.),vec3(.46,.54,.7),shadow);
	float top=smoothstep(.60,.96,up.y);
	albedo*=mix(1.,soft?.93:mix(.88,.66,top),storm_wet);
	if(!soft){
		float grazing=1.-abs(dot(eye,up));
		float pool=storm_pool*smoothstep(.49,.71,grain_value);
		float gloss=top*storm_wet*mix(.10,.72,pow(grazing,2.));
		rough=mix(rough,.19,gloss);
		albedo=mix(albedo,vec3(.34,.41,.52),gloss*(.19+.53*pool));
		if(wet_light_count>0 && eye.y>.01 && eye.y<.8 && top>.75){
			vec2 across=normalize(vec2(eye.z,-eye.x));
			float streak=0.;
			for(int i=0;i<wet_light_count;i++){
				vec3 to_lamp=wet_lights[i].xyz-world_point;
				float depth=-dot(to_lamp.xz,eye.xz);
				float width=abs(dot(to_lamp.xz,across)+.3*(grain_value-.5));
				float slope=abs(to_lamp.y*length(eye.xz)-eye.y*length(to_lamp.xz));
				float fade=smoothstep(0.,1.8,depth)*(1.-smoothstep(14.,31.,depth));
				float broad=1.-smoothstep(.02,.28+.02*depth,width);
				float centre=1.-smoothstep(.015,.078+.004*depth,width);
				streak+=fade*wet_lights[i].w*(1.-smoothstep(.0,5.,slope))*(.35*broad+centre);
			}
			albedo+=vec3(1.,.61,.23)*streak*gloss*(2.25+3.*pool);
		}
	}
}
