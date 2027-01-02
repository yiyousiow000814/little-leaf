shader_type spatial;
render_mode cull_disabled, fog_disabled, ambient_light_disabled, specular_disabled;
#include "res://terrain/worldlight.gdshaderinc"
varying vec2 snow_xz;
varying vec3 slope;
void vertex(){
	snow_xz=VERTEX.xz-vec2(21900.,6315.);
	slope=NORMAL;
}
float hash(vec2 p){
	vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
	q+=dot(q,q.yzx+33.33);
	return fract((q.x+q.y)*q.z);
}
float noise2(vec2 p){
	vec2 i=floor(p),f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y)-.5;
}
void fragment(){
	float ao=.80+.20*max(0.,slope.y);
	float depth=length(VERTEX);
	float mode=UV2.x;
	float low=noise2(snow_xz*.55);
	float grain=noise2(snow_xz*9.)*(1.-smoothstep(9.,46.,depth));
	vec3 c=vec3(.772,.814,.855);
	if(mode<.5){
		float bend=.09*sin(.17*UV.y)+.055*sin(.46*UV.y);
		float groove=abs(abs(abs(UV.x-bend)-2.05)-.755);
		// A pair of broad bus turns continues into the terminal without right angles.
		vec2 p=snow_xz+vec2(120.,285.);
		vec2 local=vec2(dot(p,vec2(.97560,-.21954)),dot(p,vec2(.21954,.97560)));
		float bus=1.;
		if(local.x>.85 && local.x<16.0 && local.y>39. && local.y<104.){
			float s=local.y<70.?local.y-41.48:103.80-local.y;
			float bend_dist=local.x>8.05?abs(s-6.):abs(length(vec2(local.x-8.05,max(0.,s)))-6.);
			bus=abs(bend_dist-.864)+.27*smoothstep(10.,16.,local.x);
		}
		groove=min(groove,bus);
		float wet=(1.-smoothstep(.108,.235,groove+grain*.07+low*.06))*(1.-smoothstep(45.,115.,depth));
		c=mix(vec3(.711,.755,.82),vec3(.43,.504,.562),wet*(.68+low*.59+grain*.19));
	}else if(mode<2.5 && depth<38.){
		float step_id=floor(UV.y/.64);
		float leg=mod(step_id,2.)*2.-1.;
		vec2 shoe=vec2(UV.x-.22*sin(step_id*.14)-.105*leg,mod(UV.y,.64)-.32);
		shoe.x+=shoe.y*.155*leg;
		float tread=min(length((shoe-vec2(0.,.045))*vec2(17.,12.)),length((shoe+vec2(0.,.073))*vec2(20.,21.)));
		float weight=smoothstep(.26,.72,hash(vec2(floor(step_id/8.),8.))+grain*.32);
		c-=vec3(.14,.128,.108)*(1.-smoothstep(.73,1.1,tread))*weight*(1.-smoothstep(9.,27.,depth));
	}else if(mode>2.5 && mode<3.5){
		c=mix(vec3(.64,.69,.74),c,.57+low*.64);
	}else if(mode>3.5){
		c=mix(vec3(.68,.759,.857),vec3(.915,.941,.98),smoothstep(.12,.92,slope.y));
	}
	c=(c+low*.047+grain*.043)*ao;
	float f=smoothstep(.01,.91,UV2.y+low*.27);
	vec3 col=mix(COLOR.rgb,OUTPUT_IS_SRGB?c:pow(c,vec3(2.2)),f);
	col=world_air(col,depth);
	EMISSION=col*.57;
	ALBEDO=col*.43;
}
void light(){
	if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION);
}
