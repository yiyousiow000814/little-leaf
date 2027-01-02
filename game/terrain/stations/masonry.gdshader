shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"

uniform float grain = 0.05;
uniform float surface_roughness = 0.92;
uniform float daylight = 1.0;
varying vec3 local;
varying vec3 normal_local;

float hash_plane(vec2 p) {
	vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));
	q+=dot(q,q.yzx+19.19);
	return fract((q.x+q.y)*q.z);
}
float fleck(vec2 p) {
	vec2 a=floor(p);
	vec2 b=fract(p);
	b=b*b*(3.-2.*b);
	return mix(mix(hash_plane(a),hash_plane(a+vec2(1,0)),b.x),
		mix(hash_plane(a+vec2(0,1)),hash_plane(a+vec2(1)),b.x),b.y)-.5;
}
void vertex() {
	local=VERTEX;
	normal_local=NORMAL;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	vec3 f=abs(normal_local);
	vec2 p=f.y>max(f.x,f.z)?local.xz:(f.x>f.z?local.zy:local.xy);
	float width=max(length(dFdx(p)),length(dFdy(p)));
	float dust=fleck(p*.68)+.68*fleck(p*3.1)*(1.-smoothstep(.08,.24,width));
	float grain_detail=fleck(p*43.)*(1.-smoothstep(.006,.026,width));
	float aggregate=fleck(p*10.5)*(1.-smoothstep(.025,.085,width));
	vec3 base=COLOR.rgb;
	float luma=dot(base,vec3(.26,.61,.13));
	// Diffuse overcast fill on painted iron and pale limestone reveals.
	float paint=1.-step(.75,surface_roughness);
	base=mix(base,vec3(luma),.09+.20*paint);
	vec3 tint=base*vec3(.397,.407,.409)*(1.+grain*(dust+.63*aggregate+.76*grain_detail));
	tint+=vec3(.014,.014,.016)*paint;
	// The thinnest mortar reveals should read as grout, not deep black slots.
	tint+=vec3(.019,.020,.023)*(1.-smoothstep(.0,.13,luma))*(1.-paint);
	if(UV2.y>.99 && surface_roughness>.91 && surface_roughness<.93){
		vec3 edges=vec3(UV,UV2.x);
		vec3 fw=max(fwidth(edges)*.58,vec3(.0005));
		vec3 atten=min(vec3(1.),.019/fw);
		vec3 groove=(1.-smoothstep(.008-fw,.008+fw,edges))*atten;
		vec3 lip=(1.-smoothstep(.009-fw,.009+fw,abs(edges-.021)))*atten;
		tint*=1.-.54*max(groove.x,max(groove.y,groove.z))+.12*max(lip.x,max(lip.y,lip.z));
	}
	ALBEDO=tint;
	ROUGHNESS=surface_roughness;
	// Cool skylight in the open arches, fading to zero after dusk.
	EMISSION=daylight*tint*vec3(.196,.201,.235);
}
