shader_type spatial;
// One shader, one surface per material: 0 clay, 1 cast iron, 2 brass, 3 wood, 4 roof tile, 5 stone, 6 brushed metal.
// COLOR.r = how strongly the lamp's own light washes that point.
render_mode cull_disabled;
#include "res://terrain/petals/dusk.gdshaderinc"
uniform int kind = 0;
uniform vec3 base : source_color = vec3(.5);
uniform vec3 dark : source_color = vec3(.1);
uniform vec3 wash : source_color = vec3(1.,.7,.4);
uniform vec3 sky : source_color = vec3(.45,.55,.85);
uniform float through = 0.; // kind 0 only: lamplight that comes through the thin clay wall, COLOR.b says where
varying vec3 o; varying vec3 on; varying vec2 sheet;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
     o = VERTEX; on = NORMAL; sheet = UV; }
float h31(vec3 p){ p = fract(p*.1031); p += dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){
	vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
	return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
		mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);
}
float fb(vec3 p){ return .55*n3(p)+.29*n3(p*2.1+7.)+.16*n3(p*4.3+3.); }
vec3 bump(vec3 n, vec3 p, float h){ // height in metres, seen in view space
	vec3 a = dFdx(p), b = dFdy(p); vec3 r1 = cross(b,n), r2 = cross(n,a); float d = dot(a,r1);
	vec3 g = sign(d)*(dFdx(h)*r1+dFdy(h)*r2); return normalize(abs(d)*n-g);
}
void fragment(){
	vec3 n = normalize(NORMAL); float up = clamp((INV_VIEW_MATRIX*vec4(n,0.)).y*.5+.55,0.,1.);
	float near = 1.-smoothstep(5.,14.,-VERTEX.z); // fine bumps fade out with distance, so nothing flickers
	float f = pow(1.-clamp(abs(dot(n,VIEW)),0.,1.),2.6);
	float g = COLOR.r*lit; float thin = 1.; vec3 c = mix(dark,base,.5+.5*up); float h = 0.; float rough = .9; float spec = .1; float rim = .1; float glowmap = 1.;
	if(kind==0){
		// Marks run along the rolled sheet, beside its rim, so they climb with the twist. sheet = (along the roll, height share)
		float len = sheet.x*2.4;
		float L = sheet.y+.075*(fb(vec3(len*1.7,sheet.y*2.2,1.))-.5)+.018*(n3(vec3(len*7.,sheet.y*6.,2.))-.5);
		float q = L*17.+3.2*n3(vec3(L*4.3,.5,3.)); float id = floor(q);
		float deep = h31(vec3(id,1.7,4.2)); deep *= deep;                          // few are deep, most hardly there
		float keep = smoothstep(.40,.66,n3(vec3(len*2.6+id*5.3,id*1.9,6.)));        // a mark starts, fades and breaks off
		float at = .3+.4*h31(vec3(id,8.1,2.)); float groove = (1.-smoothstep(.0,.20+.22*deep,abs(fract(q)-at)))*(.18+.82*deep)*keep;
		float ridge = 1.-groove; float ring = fb(vec3(len*3.,L*26.,9.));               // soft drag of a wet hand
		vec2 dv = vec2(len*3.1+sheet.y*1.6,sheet.y*6.5); vec2 dc = floor(dv); vec2 df = fract(dv)-.5-.5*(vec2(h31(vec3(dc,1.)),h31(vec3(dc,2.)))-.5);
		float dab = step(.80,h31(vec3(dc,5.)))*(1.-smoothstep(.06,.24,length(df*vec2(1.,1.5))));  // a finger mark here and there
		float drag = n3(vec3(len*9.,L*210.,3.)); float crumb = fb(o*62.); float pit = smoothstep(.80,.94,n3(o*vec3(60.,50.,60.)+3.))*smoothstep(.62,.74,n3(o*7.));
		float grit = n3(o*420.); float spot = smoothstep(.84,.95,n3(o*260.+5.));
		float fire = fb(o*vec3(2.2,1.5,2.2)+4.);                             // where the flame touched
		h = (ring*.0011+ridge*.0026-dab*.0050+drag*.0010+crumb*.0022+grit*.0005-pit*.0016)*near;
		c = mix(c*vec3(.66,.56,.56),c*vec3(1.22,1.16,1.06),smoothstep(.30,.68,fire));
		c = mix(c,c*vec3(.70,.66,.68),smoothstep(.60,.78,fb(o*3.1+9.))*.7);  // smoke
		c *= .62+.10*ridge+.08*ring-.08*dab+.16*drag+.40*crumb-.14*pit+.20*(grit-.5);
		c = mix(c,c*.6,spot*.45);                           // grains of sand
		c = mix(c,vec3(.62,.42,.30)*.62,(1.-smoothstep(.30,.75,o.y+.25*fb(o*7.)))*.75); // dust at the foot
		glowmap = (.46+.16*ridge+.14*ring-.12*dab+.20*drag+.50*crumb-.12*pit+.60*(fire-.5)+.08*(grit-.5))*(1.-.12*spot)*(1.-.30*dab);
		// Where the hand pressed, the wall is thinner: grooves, finger marks and long soft sweeps let more light through,
		// sand and the thick places between them less. So the glow follows the marks that are already there by day.
		if(through>0.){
			float sweep = fb(vec3(len*1.9+sheet.y*3.,L*11.-len*1.2,12.)); float broad = n3(o*vec3(3.4,2.2,3.4)+2.);
			thin = (.70+.22*smoothstep(.25,.78,sweep)+.16*broad)*(1.+.24*groove+.28*dab)*(.78+.16*drag+.26*crumb)*(1.-.26*spot*near)*(1.-.25*pit);
		}
		rough = 1.; spec = 0.; rim = .05;
	} else if(kind==1){
		float grain = fb(o*130.); h = grain*.0011*near; float wear = smoothstep(.60,.76,fb(o*vec3(9.,5.,9.)));
		c *= .82+.36*fb(o*7.); c = mix(c,c*.55+vec3(.055,.030,.018),wear*.45); c *= .9+.2*grain; rough = .62; spec = .45; rim = .34;
	} else if(kind==2){
		float p = smoothstep(.48,.70,fb(o*vec3(16.,11.,16.))); h = (fb(o*90.)*.0008+p*.0006)*near;
		c = mix(c*(.85+.3*fb(o*28.)),vec3(.10,.30,.26),p*.50*(1.-.5*COLOR.r)); rough = mix(.36,.8,p); spec = .55; rim = .25;
	} else if(kind==3){
		float a = atan(o.x,o.z)*3.; float gr = n3(vec3(a*22.+o.x*60.,o.y*2.2,o.z*60.)); float gr2 = n3(vec3(o.x*160.,o.y*5.,o.z*160.));
		h = (gr*.0014+gr2*.0007)*near; c *= .62+.52*gr+.22*gr2; rough = .85; spec = .15; rim = .12;
	} else if(kind==4){
		float a = atan(o.x,o.z); float r = length(o.xz); h = fb(o*60.)*.0010*near+.0035*abs(sin(a*30.))*smoothstep(.10,.2,r);
		c *= .70+.40*fb(o*13.)+.18*abs(sin(a*30.)); c = mix(c,vec3(.16,.20,.10),smoothstep(.62,.80,fb(o*9.+2.))*.35); rough = .75; spec = .3; rim = .30;
	} else if(kind==5){
		float s = fb(o*22.); h = (s*.0045+n3(o*170.)*.0012)*near; c *= .72+.42*fb(o*6.)+.22*(n3(o*140.)-.5);
		c = mix(c,c*vec3(.62,.66,.52),(1.-smoothstep(.02,.20,o.y+.1*s))*.7); rough = 1.; spec = 0.; rim = .06;
	} else if(kind==6){
		float br = n3(vec3(o.x*620.,o.y*3.,o.z*3.)); h = br*.00025*near; // fine lines along the blade
		vec3 w = normalize((INV_VIEW_MATRIX*vec4(reflect(-VIEW,n),0.)).xyz); // the evening sky and the street in the metal
		vec3 env = mix(vec3(.10,.10,.15),mix(vec3(.62,.38,.42),vec3(.16,.21,.50),smoothstep(.05,.75,w.y)),smoothstep(-.18,.06,w.y));
		c *= .80+.30*br; EMISSION = env*(.55+.35*br)*base; rough = .34; spec = .7; rim = .25;
	}
	if(kind==8){ // split pine: long pale fibres, honey where the light runs over them
		float gr = n3(vec3(sheet.x*17.+.8*n3(vec3(o.y*2.,sheet.x*3.,1.)),o.y*1.3,2.)); float gr2 = n3(vec3(sheet.x*48.,o.y*3.,6.)); h = (gr*.0022+gr2*.0006)*near; c *= .66+.42*gr+.20*gr2; rough = .9; spec = .1; rim = .05; glowmap = .55+.55*gr+.25*gr2;
	} else if(kind==9){ // pine bark: plates with deep cracks
		vec3 q = vec3(sheet.x*4.2+.5*n3(o*14.),o.y*2.4+.5*n3(o*11.),1.); float pl = n3(q*2.1); float cr = smoothstep(.0,.10,abs(pl-.5)); float fl = fb(o*vec3(38.,18.,38.));
		h = (cr*.0035+fl*.0016)*near; c *= (.42+.58*cr)*(.72+.5*fl); c = mix(c,vec3(.62,.36,.22),smoothstep(.55,.75,fl)*.35*cr); rough = 1.; spec = 0.; rim = .05;
	}
	if(kind==10){ // bamboo: smooth rind, fine length lines, dusty nodes
		float a = atan(o.x,o.z); float ln = n3(vec3(sin(a)*30.,o.y*2.,cos(a)*30.)); h = ln*.0003*near; c *= .80+.22*ln+.18*fb(o*vec3(6.,2.,6.)); c = mix(c,c*vec3(.70,.62,.50),smoothstep(.62,.78,fb(o*5.+3.))*.5); rough = .5; spec = .35; rim = .25;
	} else if(kind==11){ // straw and rope: strands
		vec2 st = sheet; if(sheet.x+sheet.y==0.) st = vec2(atan(o.x,o.z)*.5+o.y*9.,0.); // rope is laid round
		float s1 = n3(vec3(st.x*130.*(sheet.x+sheet.y==0.?.12:1.),o.y*6.+st.x*9.,1.)); float s2 = n3(vec3(st.x*320.*(sheet.x+sheet.y==0.?.12:1.),o.y*14.,4.)); h = (s1*.0070+s2*.0030)*near; c *= .48+.62*s1+.28*s2; rough = 1.; spec = 0.; rim = .08; glowmap = .5+.7*s1;
	} else if(kind==12){ // river stone: worn smooth, pale veins, darker and wet low down
		float s = fb(o*9.); h = (s*.0020+n3(o*90.)*.0004)*near; c *= .74+.42*s+.10*(n3(o*120.)-.5); float ve = smoothstep(.035,.0,abs(fb(o*vec3(5.,8.,5.)+11.)-.5)); c = mix(c,c*1.5+.05,ve*.45); c = mix(c,c*vec3(.50,.60,.42),smoothstep(.50,.72,fb(o*7.+2.))*smoothstep(.55,.0,o.y)*.8); rough = .55; spec = .4; rim = .20;
	}
	if(kind==13){ // rammed earth: pale and dry, layers hardly seen, the sweep of a hand, chopped straw, grit
		float sw = fb(o*vec3(13.,7.,13.)+2.*fb(o*3.)); float gr2 = n3(o*330.); float cr = fb(o*55.); vec3 q = o*vec3(95.,26.,95.); q.xz += .7*o.yy*40.; float st = smoothstep(.80,.88,n3(q))*smoothstep(.45,.6,n3(o*31.)); float ck = smoothstep(.022,.0,abs(fb(o*vec3(9.,7.,9.)+5.)-.5))*smoothstep(.55,.7,n3(o*6.+2.));
		h = (sw*.0042+cr*.0016+gr2*.0005+st*.0011-ck*.0003)*near; c *= .70+.34*sw+.20*cr+.14*(gr2-.5); c = mix(c,c*vec3(1.30,1.20,.92)+.02,st*.55); c *= 1.-.10*ck; rough = 1.; spec = 0.; rim = .03; glowmap = .75+.5*cr;
	} else if(kind==14){ // glazed tile: pools of glaze, one a little darker than the next
		float p = fb(o*40.); h = n3(o*30.)*.0006*near; c *= .78+.40*p; rough = .22; spec = .6; rim = .30;
	}
	if(kind==7){ // brushed paint on iron: almost smooth, a few chips low down
		float p = n3(vec3(o.x*90.,o.y*7.,o.z*90.)); h = p*.00025*near; c = mix(dark,base,.5+.5*up)*(.94+.10*p); float chip = smoothstep(.77,.80,fb(o*21.))*(1.-smoothstep(.5,1.5,o.y)); c = mix(c,vec3(.16,.09,.06),chip*.8); rough = .55; spec = .4; rim = .25;
	}
	NORMAL = bump(n,VERTEX,h);
	ALBEDO = c; ROUGHNESS = rough; SPECULAR = spec;
	vec3 e;
	if(kind==0){
		// light bounced from clay to clay: straw where it is strong, then ochre, then deep red
		g *= glowmap;
		vec3 a = mix(vec3(.10,.018,.014),vec3(.27,.070,.040),smoothstep(.02,.34,g));
		a = mix(a,vec3(.72,.165,.060),smoothstep(.22,.60,g)); a = mix(a,vec3(.98,.34,.115),smoothstep(.62,1.05,g));
		e = a*smoothstep(0.,.16,g)*(.18+.80*g);
		if(through>0. && COLOR.b>.004){
			// red earth lets only the red end of the light out: dark red where it is thick, orange where it is thin
			float x = COLOR.b*thin*through*mix(.55,1.,pow(clamp(dot(n,VIEW),0.,1.),.7));
			vec3 r = mix(vec3(.46,.080,.016),vec3(.84,.205,.042),smoothstep(.05,.50,x)); r = mix(r,vec3(1.,.37,.095),smoothstep(.45,1.05,x));
			e += r*pow(x,.82)*lit*smoothstep(.1,.9,lit);
		}
	} else e = wash*c*g*2.2+wash*g*g*.07;
	EMISSION += e+sky*f*rim*(.25+.75*up);
}
