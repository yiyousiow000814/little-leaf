shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;

#include "res://look/palette.gdshaderinc"
// Baked vertices are in the survey frame. Use a continuous 3D plaster wash
// to avoid a seam at the back of the curved wall and stretching at the eaves.
varying vec3 surface;
float seed(vec3 p) {
	vec3 q=fract(p*vec3(.11369,.13787,.10997));
	q+=dot(q,q.zyx+19.19);
	return fract((q.x+q.z)*q.y);
}
float daub(vec3 p) {
	vec3 i=floor(p);
	vec3 f=smoothstep(vec3(0.),vec3(1.),fract(p));
	vec3 x=vec3(1.,0.,0.), y=x.zxy, z=x.yzx;
	return mix(
		mix(mix(seed(i),seed(i+x),f.x),mix(seed(i+y),seed(i+x+y),f.x),f.y),
		mix(mix(seed(i+z),seed(i+z+x),f.x),mix(seed(i+z+y),seed(i+1.),f.x),f.y),f.z)-.5;
}
void vertex() {
	surface=VERTEX;
}
void fragment() {
	vec3 c=COLOR.rgb;
	vec3 p=surface;
	float footprint=length(fwidth(p));
	float plaster=smoothstep(.78,.91,min(c.r,c.g))*smoothstep(.7,.84,c.b);
	vec3 grain=mix(vec3(1.8,5.3,1.8),vec3(1.2),plaster);
	float wash=daub(p*grain);
	float pigment=daub(p*grain*3.93)*(1.-smoothstep(.02,.105,footprint));
	float fleck=daub(p*24.)*(1.-smoothstep(.008,.033,footprint));
	vec3 paint=hex_lin(c);
	paint*=1.+.155*wash+.139*pigment+.09*fleck;
	paint*=mix(vec3(1.),vec3(1.02,.995,.948),plaster);
	paint=out_lin(paint);
	ALBEDO=paint;
	ROUGHNESS=.88;
}
void light(){
	float gain=LIGHT_IS_DIRECTIONAL ? two_tone(NORMAL,LIGHT) : max(0.,dot(NORMAL,LIGHT));
	DIFFUSE_LIGHT+=gain*ATTENUATION*LIGHT_COLOR/PI;
}
