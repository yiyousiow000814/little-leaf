shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://town/relative.gdshaderinc"
uniform int detail = 2;
uniform sampler2D aggregate : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D chips : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 paint;
varying vec3 pos;

void vertex(){
	paint=COLOR.rgb;
	if(!OUTPUT_IS_SRGB) paint=mix(paint/12.92,pow((paint+.055)/1.055,vec3(2.4)),step(vec3(.04045),paint));
	pos=VERTEX;
	POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

// Course lengths differ by about a hand width. Neighbouring blocks agree
// on the position of each joint, including where a gate slopes down.
float cut(float row,float boundary){
	return .8*boundary+.075*sin(boundary*2.73+row*4.5)+.038*sin(boundary*.96-row*2.1);
}
float mortar(float distance_m,float aa){
	return (1.-smoothstep(.002,.011+aa,distance_m))*(1.-smoothstep(.006,.048,aa));
}
void fragment(){
	vec4 fine=texture(aggregate,pos.xz/3.6);
	vec4 pebble=texture(chips,pos.zx/3.);
	float aa=max(fwidth(UV.x),fwidth(UV.y))*.45;
	float grain=fine.r-.5;
	float brush=fine.b-.5;
	float haze=detail>1?texture(aggregate,pos.zx/12.).a-.5:0.;
	float near=1.-smoothstep(.014,.092,aa);
	float weight=UV2.y;
	float relief=0.;
	vec3 dye=vec3(1.);
	int kind=int(UV2.x+.5);
	if(kind==4){
		// Only the shared strip of the junction. The south branch is untouched.
		weight*=1.-smoothstep(1.3,2.1,abs(UV.y));
		dye=vec3(1.+.22*grain+.15*brush+.085*haze+.13*(pebble.b-.5));
		relief=.0015*grain+.0005*brush;
	}else if(kind==0){
		float y=abs(UV.y);
		float wear=1.-smoothstep(.055,.40,abs(y-.785-.21*haze));
		float drift=smoothstep(1.61,2.15,y+.28*brush);
		float chips_mix=.73+.20*drift-.33*wear+.33*haze;
		float crushed=(pebble.r-.435)*.46+(pebble.b-.5)*.21;
		float light=1.+crushed*chips_mix+grain*.19+brush*.20+haze*.21;
		light-=.051*wear+.115*drift;
		// Pale local gravel, a little cooler and coarser than ochre farm tracks.
		dye=vec3(1.026,1.125,1.284)*light;
		relief=.0015*(pebble.g-.5)*chips_mix+.0004*grain;
		// The two stone thresholds lie along each existing seam,
		// flush to the road surface on the alley side of the junction.
		float t=UV.x-1.;
		float strip=1.-smoothstep(.394-aa,.406+aa,t);
		float ends=abs(fract((UV.y+.01)/.70+.5)-.5)*.70;
		float seam=mortar(min(min(t,abs(t-.4)),ends),aa);
		dye=mix(dye,vec3(1.15,1.26,1.43)*(1.+.18*grain+.19*brush-.27*seam),strip);
		relief=mix(relief,.001*brush-.007*seam,strip);
	}else if(kind==1){
		float across=clamp(UV.y-.07+brush*.003,.015,1.966);
		float row=floor(across/.396);
		float x=UV.x+.40*mod(row,2.)+.005*grain;
		float key=floor(x/.8+.5);
		float d=x-cut(row,key);
		float dist=min(abs(d),.396*abs(fract(across/.396+.5)-.5));
		dist=min(dist,abs(UV.y-.07));
		float seam=mortar(dist,aa);
		float roundover=1.-smoothstep(.005,.025,dist);
		float block=key+step(0.,d);
		float shade=detail>0?textureLod(aggregate,(vec2(block,row)+.5)/47.,2.).a-.5:0.;
		float luster=1.+.34*shade*near+.21*brush+.16*grain+.16*haze;
		luster-=.30*seam+.055*roundover*near+.095*smoothstep(1.84,2.05,UV.y);
		dye=vec3(.982,1.032,1.149)*luster;
		relief=.0012*brush-.004*roundover-.005*seam;
	}else{
		float d=abs(fract(UV.x/.95+.5)-.5)*.95;
		if(kind==2)d=min(d,abs(UV.y-.07));
		float seam=mortar(d,aa);
		dye=vec3(.872,.914,1.035)*(1.+.22*grain+.30*brush-.33*seam);
		relief=.0012*brush-.006*seam;
	}
	if(detail>0){
		vec3 n=NORMAL;
		vec3 du=dFdx(VERTEX),dv=dFdy(VERTEX);
		vec3 r=cross(dv,n),t=cross(n,du);
		float det=dot(du,r);
		vec3 grad=sign(det)*(dFdx(relief)*r+dFdy(relief)*t);
		NORMAL=normalize(n-weight*near*grad/max(.0000001,abs(det)));
	}
	ALBEDO=paint*(OUTPUT_IS_SRGB?vec3(.565,.565,.575):vec3(.279,.279,.290))*mix(vec3(1.),dye,weight);
	ROUGHNESS=.87+weight*.062;
}
