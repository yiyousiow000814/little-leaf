shader_type spatial;
// #740 b081c648 / stuff with #740 f8a58fa9 quay brass.
// One shader, one surface per material: 0 clay, 1 cast iron, 2 brass, 3 wood, 4 roof tile, 5 stone, 6 brushed metal.
// COLOR.r = how strongly the lamp's own light washes that point.
render_mode cull_disabled;
#include "dusk.gdshaderinc"
uniform int kind = 0;
uniform vec3 base : source_color = vec3(.5);
uniform vec3 dark : source_color = vec3(.1);
uniform vec3 wash : source_color = vec3(1.,.7,.4);
uniform vec3 sky : source_color = vec3(.45,.55,.85);

varying vec3 o;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
    o = VERTEX;
}
float h31(vec3 p){ p = fract(p*.1031); p += dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){
	vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
	return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
		mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);
}
float fb(vec3 p){ return .55*n3(p)+.29*n3(p*2.1+7.)+.16*n3(p*4.3+3.); }
vec3 bump(vec3 n, vec3 p, float h){ // height in metres, seen in view space
	vec3 a = dFdx(p), b = dFdy(p); vec3 r1 = cross(b,n), r2 = cross(n,a); float d = dot(a,r1);
	vec3 g = sign(d)*(dFdx(h)*r1+dFdy(h)*r2); return abs(d)<1e-16 ? n : normalize(abs(d)*n-g);
}
void fragment(){
	vec3 n = normalize(NORMAL); float up = clamp((INV_VIEW_MATRIX*vec4(n,0.)).y*.5+.55,0.,1.);
	float near = 1.-smoothstep(5.,14.,-VERTEX.z); // fine bumps fade out with distance, so nothing flickers
	float f = pow(1.-clamp(abs(dot(n,VIEW)),0.,1.),2.6);
	float g = COLOR.r*lit; vec3 c = mix(dark,base,.5+.5*up); float h = 0.; float rough = .9; float spec = .1; float rim = .1;
	if(kind==1){
		float grain = fb(o*130.); h = grain*.0011*near; float wear = smoothstep(.60,.76,fb(o*vec3(9.,5.,9.)));
		c *= .82+.36*fb(o*7.); c = mix(c,c*.55+vec3(.055,.030,.018),wear*.45); c *= .9+.2*grain; rough = .62; spec = .45; rim = .34;
	} else if(kind==2){
		float p = smoothstep(.48,.70,fb(o*vec3(16.,11.,16.))); h = (fb(o*90.)*.0008+p*.0006)*near;
		c = mix(c*(.85+.3*fb(o*28.)),vec3(.10,.30,.26),p*.50*(1.-.5*COLOR.r)); rough = mix(.36,.8,p); spec = .55; rim = .25;
	} else if(kind==3){
		float fibre=fb(o*vec3(86.,3.,86.));
		h=fibre*.0013*near;
		c*=.82+.32*fibre;
		rough=.81;
	} else if(kind==5){
		float s = fb(o*22.); h = (s*.0045+n3(o*170.)*.0012)*near; c *= .72+.42*fb(o*6.)+.22*(n3(o*140.)-.5);
		c = mix(c,c*vec3(.62,.66,.52),(1.-smoothstep(.02,.20,o.y+.1*s))*.7); rough = 1.; spec = 0.; rim = .06;
	} else if(kind==6){
		float br = n3(vec3(o.x*620.,o.y*3.,o.z*3.)); h = br*.00025*near; // fine lines along the blade
		vec3 w = normalize((INV_VIEW_MATRIX*vec4(reflect(-VIEW,n),0.)).xyz); // the evening sky and the street in the metal
		vec3 env = mix(vec3(.10,.10,.15),mix(vec3(.62,.38,.42),vec3(.16,.21,.50),smoothstep(.05,.75,w.y)),smoothstep(-.18,.06,w.y));
		c *= .80+.30*br; EMISSION = env*(.55+.35*br)*base; rough = .34; spec = .7; rim = .25;
	}
	NORMAL = bump(n,VERTEX,h);
	ALBEDO = c; ROUGHNESS = rough; SPECULAR = spec;
	vec3 e = wash*c*g*2.2+wash*g*g*.07;
	EMISSION += e+sky*f*rim*(.25+.75*up);
}
