shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
varying vec3 site;

void vertex(){
	site = VERTEX;
}

void fragment(){
	// The wall curves through the cut, with double-sided returns and coping.
	if(dot(NORMAL,VIEW)<0.) NORMAL=-NORMAL;
	float deposits=sin(dot(site,vec3(1.4,10.7,.52))+sin(2.12*site.z+1.45*site.x));
	float grain=sin(dot(site,vec3(12.5,28.5,15.7))+2.*deposits);
	float fade=1.-smoothstep(.009,.07,length(fwidth(site)));
	vec3 pigment=pow(COLOR.rgb,vec3(2.2));
	ALBEDO=pigment*(1.+.043*deposits+.023*fade*grain);
	ROUGHNESS=.94;
}