shader_type spatial;
render_mode blend_mix, depth_draw_never, diffuse_lambert, specular_disabled;
global uniform vec4 leaf_breeze;
varying float density;

void vertex(){
	vec3 origin = MODEL_MATRIX[3].xyz;
	float t = leaf_breeze.z < 0. ? TIME : leaf_breeze.z;
	float seed = dot(origin.xz,vec2(.17,.29));
	float i = float(INSTANCE_ID);
	float a = fract(t/5.8 + i/26. + fract(seed));
	float born = t - 5.8*a;
	float pulse = sin(born*1.91 + seed);
	float h = -.055+a*(4.65 + .44*pulse);
	vec2 air = leaf_breeze.xy;
	float speed = length(air);
	vec2 heading = air/max(.001,speed);
	float gust = .85+.15*sin(.89*born + seed);
	vec2 drift = heading * min(speed,2.) * (2.4*gust*a*a);
	drift += vec2(sin(seed+born*1.53+a*3.),cos(2.*born+seed))*(.035+.35*a);
	float radius = (.127 + a*.86)* (1.+.16*sin(i*3.71+seed));
	vec3 delta = vec3(drift.x,h,drift.y);
	VERTEX = VERTEX*radius*vec3(1.,1.32,1.) + transpose(mat3(MODEL_MATRIX))*delta;
	density = (.32+.12*pulse)*smoothstep(0.,.029,a)*(1.-smoothstep(.14,1.,a));
	density *= 1.-smoothstep(74.,110.,distance(origin,CAMERA_POSITION_WORLD));
}
void fragment(){
	// Falloff across the actual sphere, including edge-on views of the plume.
	float chord = max(0.,dot(normalize(NORMAL),VIEW));
	ALPHA = density*chord*chord*chord*chord;
	ALBEDO = vec3(.426,.438,.463);
	NORMAL = (VIEW_MATRIX * vec4(0.,1.,0.,0.)).xyz;
}
