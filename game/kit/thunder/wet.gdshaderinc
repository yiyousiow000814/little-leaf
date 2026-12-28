// Disabled by default. Normals passed here are in world space.
uniform vec3 storm_one;
uniform vec3 storm_two;
uniform bool pair_only = false;
float room_power(vec3 local_p){
	if (!pair_only)return 1.;
	return step(min(distance(local_p,storm_one),distance(local_p,storm_two)),1.37);
}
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
	}
}
