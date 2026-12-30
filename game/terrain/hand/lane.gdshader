shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://town/relative.gdshaderinc"
uniform int detail = 2;
uniform sampler2D aggregate : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 paint;
varying vec3 pos;

void vertex(){
	paint=COLOR.rgb;
	if(!OUTPUT_IS_SRGB) paint=mix(paint/12.92,pow((paint+.055)/1.055,vec3(2.4)),step(vec3(.04045),paint));
	pos=VERTEX;
	POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

float joint(float x, float span, float aa){
	float d=abs(fract(x/span+.5)-.5)*span;
	return (1.-smoothstep(.002,.009+aa,d))*(1.-smoothstep(.005,.048,aa));
}

void fragment(){
	vec2 uv=UV;
	float s=uv.x;
	float y=abs(uv.y);
	float amount=smoothstep(14.,21.,s)*(1.-smoothstep(118.,122.8,s));
	vec4 sand=texture(aggregate,pos.xz*.43);
	vec4 wash=detail>1?texture(aggregate,pos.zx*.091):vec4(.5);
	float grit=sand.r-.5;
	float chip=sand.g-.1;
	float brush=sand.b-.5;
	float blot=wash.a-.5;
	float l=1.+grit*.25+brush*.18+blot*.16;
	float groove=0.;
	float aa=max(fwidth(s),fwidth(uv.y))*.45;
	float edge=y-2.10;
	float side=smoothstep(-.25,.25,uv.y);
	// Slow polish along the inside of the bend and dark silt at the kerb.
	float haze=wash.b-.5;
	float worn=1.-smoothstep(.02,.33,abs(y-.76-.18*haze));
	int type=int(UV2.x+.5);
	if(type==0){
		float grit_edge=smoothstep(1.69,2.09,y+haze*.34);
		l+=chip*.23+grit*.21+brush*.23+blot*.21-.07;
		l-=worn*(.042+brush*.11);
		l-=grit_edge*(.18+.16*haze+.31*brush);
		l-=.18*smoothstep(1.95,2.13,y+.068*brush);
	}else if(type==1){
		// Running bond bent with the lane, including its low gate approaches.
		float across=clamp(edge-.07+grit*.002,.015,1.915);
		float order=floor(across/.386);
		float x=s+.343*mod(order,2.)+.77*side+brush*.004;
		vec2 course=vec2(floor(x/.686),order+side*7.);
		float quarry=detail>0?textureLod(aggregate,(course+.5)/67.,2.).a-.5:0.;
		float seam=max(joint(x,.686,aa),joint(across,.386,aa));
		seam=max(seam,(1.-smoothstep(.004,.014+aa,abs(edge-.07)))*(1.-smoothstep(.006,.06,aa)));
		l+=quarry*.41+chip*.09+brush*.06;
		l-=.36*seam;
		l-=.13*(1.-smoothstep(0.,.14,edge));
		l-=.14*smoothstep(3.83,4.12,y);
		groove=seam;
	}else{
		float jointline=joint(s+.32*side,.816,aa);
		if(type==2)jointline=max(jointline,(1.-smoothstep(.004,.014+aa,abs(edge-.07)))*(1.-smoothstep(.006,.06,aa)));
		l-=.34*jointline+.105;
		l+=.28*brush;
		groove=jointline;
	}
	if(detail>0){
		float fade=amount*(1.-smoothstep(.018,.095,aa));
		float relief=-.005*groove+.0015*brush+.00055*grit;
		vec3 n=NORMAL;
		vec3 du=dFdx(VERTEX),dv=dFdy(VERTEX);
		vec3 r=cross(dv,n),t=cross(n,du);
		float det=dot(du,r);
		vec3 grad=sign(det)*(dFdx(relief)*r+dFdy(relief)*t);
		NORMAL=normalize(n-fade*grad/max(.0000001,abs(det)));
	}
	ALBEDO=paint*(OUTPUT_IS_SRGB?vec3(.565,.565,.575):vec3(.279,.279,.290))*mix(1.,l,amount);
	ROUGHNESS=.87+amount*.055;
}
