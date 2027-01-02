// Surveyed source identity and original four-face slit panorama.
// Origin.w is zero when unused, otherwise the physical range in metres.
// The light shader uses actual Godot ATTENUATION (including its shadow map).
uniform vec4 b20_origin0;
uniform vec4 b20_origin1;
uniform vec2 b20_axis0;
uniform vec2 b20_axis1;
uniform vec2 b20_chroma0;
uniform vec2 b20_chroma1;
#ifndef B20_NATIVE
uniform sampler2D b20_mask : repeat_enable, filter_linear_mipmap;
#endif
varying vec4 b20_view0;
varying vec4 b20_view1;
vec4 b20_sample(vec3 b20_local_receiver_position, vec4 b20_local_source, vec2 b20_local_axis, mat3 b20_local_world_to_view) {
	vec3 b20_local_v = b20_local_source.xyz - b20_local_receiver_position;
	float b20_local_d2 = dot(b20_local_v,b20_local_v);
	if (b20_local_source.w <= 0.0 || b20_local_d2 >= b20_local_source.w*b20_local_source.w || b20_local_d2 < .00001)
		return vec4(0.);
	vec3 b20_local_n = b20_local_v*inversesqrt(b20_local_d2);
#ifdef B20_NATIVE
	// Godot's native Omni projector already multiplied LIGHT_COLOR.
	return vec4(b20_local_world_to_view*b20_local_n,0.);
#else
	vec2 b20_local_local = vec2(dot(b20_local_n.xz,b20_local_axis),dot(b20_local_n.xz,vec2(-b20_local_axis.y,b20_local_axis.x)));
	vec2 b20_local_uv = vec2(fract(atan(b20_local_local.x,b20_local_local.y)/TAU),acos(clamp(b20_local_n.y,-1.,1.))/PI);
	float b20_local_raw = texture(b20_mask,b20_local_uv).r;
	float b20_local_linear_mask=b20_local_raw<=.04045 ? b20_local_raw/12.92 : pow((b20_local_raw+.055)/1.055,2.4);
	return vec4(b20_local_world_to_view*b20_local_n,b20_local_linear_mask/.184475-1.);
#endif
}
int b20_light_slot(vec3 b20_local_direction,vec3 b20_local_color,bool b20_local_directional) {
	if(b20_local_directional || b20_local_color.r<=.0000001)return -1;
	// Native light color is linear. An achromatic projector preserves these
	// ratios. The extra key prevents a different-colored station lamp or
	// other co-linear light from ever picking up wind-tower stripes.
	vec2 b20_local_chroma=b20_local_color.gb/b20_local_color.r;
	if(dot(b20_view0.xyz,b20_local_direction)>.999999 && all(lessThan(abs(b20_local_chroma-b20_chroma0),vec2(.012))))return 0;
	if(dot(b20_view1.xyz,b20_local_direction)>.999999 && all(lessThan(abs(b20_local_chroma-b20_chroma1),vec2(.012))))return 1;
	return -1;
}
float b20_light_gain(int b20_local_slot) {
	return b20_local_slot==0 ? 1.+b20_view0.w : (b20_local_slot==1 ? 1.+b20_view1.w : 1.);
}
vec3 b20_linear(vec3 b20_local_c) {
	return mix(b20_local_c/12.92,pow((max(b20_local_c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),b20_local_c));
}
#ifdef B20_RECEIVER
float b20_schlick(float c) {float f=1.-c; float f2=f*f;return f*f2*f2;}
void light() {
	// Godot GLES3 diffuse Burley for the specular-disabled opaque shell.
	float nl=max(dot(NORMAL,LIGHT),0.), nv=max(dot(NORMAL,VIEW),.0001);
	vec3 h=normalize(VIEW+LIGHT);
	float lh=clamp(dot(LIGHT,h),0.,1.);
	float fd=2.*lh*lh*ROUGHNESS-.5;
	float brdf=nl/PI*(1.+fd*b20_schlick(nv))*(1.+fd*b20_schlick(nl));
	float mask=b20_light_gain(b20_light_slot(LIGHT,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL));
	DIFFUSE_LIGHT+=LIGHT_COLOR*ATTENUATION*(brdf*mask);
}
#endif
