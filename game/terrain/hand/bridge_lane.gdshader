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

// Keep full beds along both sides. Five courses of unequal width span the
// two-metre walk between the front face and outer edge, clear of the coping.
float bed(float row){
	return .386*row+.022*sin(row*2.513274);
}
float size_stone(float id,float row){
	return .8*id+.095*sin(1.82*id+row*1.16)+.043*sin(id*2.93+row*.75);
}
float gully(float distance_m,float aa){
	return (1.-smoothstep(.002,.011+aa,distance_m))*(1.-smoothstep(.005,.043,aa));
}
void fragment(){
	float aa=max(fwidth(UV.x),fwidth(UV.y))*.48;
	float near=1.-smoothstep(.012,.087,aa);
	int kind=int(UV2.x+.5);
	float weight=UV2.y;
	vec4 hand=texture(aggregate,pos.xz/3.6);
	float grit=hand.r-.5;
	float vein=hand.b-.5;
	float air=detail>1?texture(aggregate,pos.zx/10.).b-.5:0.;
	float relief=0.;
	vec3 tint=vec3(1.);
	if(kind==0){
		// Same loose stone up to the mouth of lane 22. Suppress wheel
		// passes and drift there, as the two gravel lanes share the bend.
		float open=smoothstep(68.,72.,UV.x)*(1.-smoothstep(77.,81.,UV.x));
		float bend=smoothstep(64.,85.,UV.x)*(1.-smoothstep(101.,121.,UV.x));
		float y=abs(UV.y+.05*bend-.15*air);
		float drift=smoothstep(1.64,2.14,y+vein*.26);
		float wheels=(1.-smoothstep(.02,.36,abs(y-.79)))*(1.-open);
		float bank=drift*(1.-open*step(0.,UV.y));
		vec4 pebble=texture(chips,(pos.xz*mat2(vec2(.8,.6),vec2(-.6,.8)))/3.);
		float fines=(pebble.r-.424)*.59+(pebble.b-.5)*.25;
		float press=1.+fines*(.78-.46*wheels+.23*bank);
		press+=.19*grit+.11*vein+.15*air-.035*wheels-.155*bank;
		tint=vec3(.946,1.034,1.16)*press;
		relief=.00146*(pebble.g-.5)*(.88-.46*wheels)+.0004*grit;
	}else if(kind==1){
		float y=clamp(UV.y-.07+.006*vein,.001,1.923);
		float row=floor(y/.386+.5);
		float across=y-bed(row);
		float index=row+step(0.,across);
		float x=UV.x+.40*mod(index,2.)+.003*grit+.003*vein;
		float key=floor(x/.8+.5);
		float along=x-size_stone(key,index);
		float block=key+step(0.,along);
		// The two outer corners of each dressed stone are rubbed down
		// with a short radius. A line of mortar is left below the face.
		vec2 a=max(vec2(.020)-abs(vec2(along,across)),vec2(0.));
		float rim=.020-length(a);
		float dist=min(abs(UV.y-.07),rim);
		float joint=gully(dist,aa);
		float bevel=(1.-smoothstep(.004,.020,dist))*near;
		vec2 block_tone=detail>0?textureLod(aggregate,(vec2(block,index)+.5)/33.,2.).ba-.5:vec2(0.);
		float shade=.31*block_tone.y*near+.20*vein+.16*grit+.13*air;
		// Chisel touches go on the edges, not through the middle of a flag.
		float tool=hand.g*bevel;
		shade-=.29*joint+.072*bevel+.061*tool+.105*smoothstep(1.84,2.02,UV.y);
		tint=vec3(.896,.954,1.044)*(1.+shade);
		tint+=vec3(.075,.021,-.120)*block_tone.x*near;
		relief=.00083*vein-.0056*joint-.0035*bevel-.00056*tool;
	}else{
		float x=UV.x*.912;
		float key=floor(x+.5);
		float d=abs(x-key-.065*sin(1.25*key));
		if(kind==2)d=min(d,abs(UV.y-.070));
		float joint=gully(d,aa);
		float face=1.+.22*grit+.27*vein-.33*joint-.09*(1.-smoothstep(.003,.019,d))*near;
		tint=vec3(.791,.835,.937)*face;
		relief=.0009*vein-.006*joint;
	}
	if(detail>0){
		vec3 n=NORMAL;
		vec3 du=dFdx(VERTEX),dv=dFdy(VERTEX);
		vec3 r=cross(dv,n),t=cross(n,du);
		float det=dot(du,r);
		vec3 grad=sign(det)*(dFdx(relief)*r+dFdy(relief)*t);
		NORMAL=normalize(n-weight*near*grad/max(.0000001,abs(det)));
	}
	ALBEDO=paint*(OUTPUT_IS_SRGB?vec3(.565,.565,.575):vec3(.279,.279,.290))*mix(vec3(1.),tint,weight);
	ROUGHNESS=.87+weight*.062;
}
