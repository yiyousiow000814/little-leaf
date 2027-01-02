shader_type spatial;
#include "res://terrain/petals/dusk.gdshaderinc"
// Lit glass of the second group: 0 leaf, 1 lighthouse lens, 2 honeycomb, 3 milk-glass moon.
// By day (lit 0) every kind has its own colour and takes the sun; by night it shines as before (2 Jan 2027).
render_mode cull_disabled, specular_disabled;
uniform int kind = 0;  uniform float power = 1.;
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
varying vec3 o; varying vec3 soak;
vec3 hx(float r, float g, float b){ return pow(vec3(r,g,b)/255.,vec3(2.2)); }
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
    o = VERTEX;
}
float hex(vec2 p){ p.x *= 1.1547; p.y += .5*mod(floor(p.x),2.); p = abs(fract(p)-.5); return abs(max(p.x*1.5+p.y,p.y*2.)-1.); }
void fragment(){
	vec3 n = normalize(NORMAL); float f = 1.-clamp(abs(dot(n,VIEW)),0.,1.); vec3 c; vec3 day = vec3(.85); soak = vec3(.5,.4,.25);
	if(kind==0){
		float x = abs(COLOR.g*2.-1.), v = COLOR.b; float g = exp(-pow(v/(.62*power*power),2.))*exp(-x*x*.8);
		float vein = abs(fract((v-x*.26)*8.)-.5)*2.; vein = smoothstep(.0,.16,1.-vein)*smoothstep(1.,.5,x); // side veins run forward
		c = mix(vec3(.045,.15,.085),vec3(.26,.42,.16),smoothstep(.05,.45,g)); c = mix(c,vec3(.92,.76,.38),smoothstep(.42,.85,g)); c = mix(c,vec3(1.12,.98,.68),smoothstep(.82,1.,g));
		c *= .78+.40*texture(fibre,vec2(COLOR.g*.6,v*.9)).r; c = mix(c,c*vec3(.42,.50,.36),vein*.75); c += vec3(.35,.55,.75)*pow(f,3.)*.5;
	} else if(kind==1){
		float h = COLOR.r; float up = n.y; vec3 w = normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
		float g = exp(-pow((h-.5)/.36,2.))*(1.-.62*f*f);
		float face = smoothstep(-.55,.75,w.y*sign(h-.5)*-1.+.35);   // every ring has a bright and a dim face
		c = mix(vec3(.10,.42,.50),vec3(1.,.74,.36),smoothstep(.15,.62,g)); c = mix(c,vec3(1.35,1.18,.84),smoothstep(.58,1.,g*(.55+.6*face)));
		c *= .48+.72*face; c *= .86+.24*texture(fibre,vec2(atan(o.x,o.z)*.7,h*2.)).r; c += vec3(.55,.80,.95)*pow(f,2.5)*.45;
		day = mix(hx(150.,200.,214.),hx(246.,242.,222.),face); day = mix(day,hx(224.,244.,250.),pow(f,2.)*.7); soak = vec3(.45,.55,.6);
	} else if(kind==2){
		float a = atan(o.x,o.z)/TAU; float e = hex(vec2(a*18.,o.y*16.)); float cell = texture(fibre,vec2(floor(a*18.)*.137,floor(o.y*16.)*.211)).r;
		c = mix(vec3(.72,.19,.02),vec3(1.,.56,.11),smoothstep(.0,.55,(1.-f)*.8+cell*.35)); c = mix(c,vec3(1.3,.98,.48),smoothstep(.55,1.15,(1.-f)*.8+cell*.4));
		c = mix(vec3(.50,.13,.02),c,smoothstep(.03,.16,e)); c += vec3(1.,.8,.5)*smoothstep(.75,1.,e)*.18;
		day = mix(hx(226.,162.,74.),hx(250.,212.,128.),cell); day = mix(hx(150.,84.,30.),day,smoothstep(.03,.18,e)); soak = vec3(.65,.45,.18);
	} else if(kind==4){ // open gas chimney: clear glass, seen at its edges, warm low down
		float h = clamp(COLOR.r,0.,1.); float g = exp(-pow((h-.26)/.30,2.)); float str = texture(fibre,vec2(atan(o.x,o.z)*.9,h*.35)).r;
		c = mix(vec3(.42,.52,.66),vec3(1.05,.72,.34),clamp(g*1.2,0.,1.))*(.75+.5*str); c += vec3(.75,.85,1.)*pow(f,2.)*.35+vec3(1.,.8,.5)*smoothstep(.965,1.,h)*.6;
	} else if(kind==5){ // gas flame
		float h = clamp(COLOR.r,0.,1.); c = mix(vec3(.55,.70,1.1),vec3(1.7,1.45,.95),smoothstep(.02,.22,h)); c = mix(c,vec3(1.6,.92,.36),smoothstep(.55,1.,h)+.5*f*f);
	} else if(kind==6){ // milk-glass cloud: under side holds the light, the thin rim shines, the back stays cool
		float v = COLOR.b; float under = COLOR.r; float m = texture(fibre,vec2(o.x*1.3+.2,o.z*.9+o.y*2.)).r*.6+texture(fibre,o.xz*3.).r*.4;
		vec3 low = mix(vec3(1.02,.84,.60),vec3(.80,.62,.60),smoothstep(.25,.95,v)); vec3 top = mix(vec3(.50,.54,.86),vec3(.86,.78,.88),smoothstep(.45,.98,v));
		c = mix(top,low,smoothstep(.2,.8,under))*(.66+.58*m); c += vec3(1.,.80,.56)*smoothstep(.92,1.,v)*.22; c += vec3(.5,.6,.95)*pow(f,3.)*.25;
		day = mix(hx(252.,250.,246.),hx(226.,226.,242.),under*.8)*(.93+.10*m); day = mix(day,hx(255.,236.,212.),smoothstep(.90,1.,v)*.5); soak = vec3(.5,.45,.42);
	} else if(kind==7){ // embers in the split log
		float n1 = texture(fibre,vec2(atan(o.x,o.z)*.6,o.y*2.6)).r; c = mix(vec3(1.35,.46,.10),vec3(1.7,1.25,.62),smoothstep(.35,.7,n1)); day = mix(hx(206.,146.,100.),hx(242.,204.,152.),smoothstep(.35,.7,n1));
	} else if(kind==8){ // woven leaf sail: strips over and under, bright where the lamp is near
		vec2 w = vec2(COLOR.g*26.*(.12+.88*COLOR.b),COLOR.b*46.); float t = mod(floor(w.x)+floor(w.y),2.); vec2 q = abs(fract(w)-.5); float strip = t>.5?smoothstep(.5,.36,q.x):smoothstep(.5,.36,q.y); float n1 = texture(fibre,w*vec2(.03,.05)).r;
		float g = exp(-pow(COLOR.b/.55,2.))*.95+.16; c = mix(vec3(.42,.15,.07),vec3(1.,.55,.20),smoothstep(.08,.55,g)); c = mix(c,vec3(1.18,.88,.46),smoothstep(.55,1.05,g));
		c *= (.72+.30*strip+.08*t)*(.72+.55*n1); c = mix(c,vec3(.55,.20,.12),smoothstep(.955,.97,COLOR.b)*.7);
		day = mix(hx(222.,182.,116.),hx(246.,220.,164.),.55*t+.45*n1)*(.78+.22*strip); day = mix(day,hx(170.,78.,46.),smoothstep(.935,.95,COLOR.b)*.8); soak = vec3(.60,.44,.22);
	} else if(kind==9){ // mother of pearl with light behind: colours slide with the angle, deep seams between the whorls
		float v = COLOR.r; float u = COLOR.g; float fl = texture(fibre,vec2(v*9.,u*.8)).r; float ph = f*1.15+v*1.6+fl*.55+.12*n.y;
		vec3 iri = .5+.5*cos(TAU*(ph+vec3(.02,.36,.68))); c = mix(vec3(1.02,.80,.62),vec3(.60,.46,.52)+iri*.52,.46); float seam = smoothstep(.02,.22,min(abs(u-.25),abs(u-.75))); float rib = .93+.10*sin(v*430.+3.*fl);
		c *= mix(.62,1.12,smoothstep(.1,.9,1.-f))*rib*(.82+.3*fl); c = mix(c*vec3(.62,.36,.40),c,seam); c += vec3(1.,.72,.46)*exp(-pow((v-.86)/.20,2.))*.28;
		day = mix(hx(252.,238.,224.),hx(244.,206.,200.)*.6+iri*.4,.30)*rib*(.92+.14*fl); day = mix(day*hx(226.,186.,184.),day,seam); soak = vec3(.5,.42,.40);
	} else if(kind==10){ // oiled paper between the ribs, a painted ring and a few petals
		float v = COLOR.b; float a = COLOR.g; float n1 = texture(fibre,vec2(a*7.,v*2.)).r; float n2 = texture(fibre,vec2(a*2.3,v*.7)).r; float g = exp(-pow((v-.30)/.42,2.));
		c = mix(vec3(.80,.30,.34),vec3(1.05,.70,.56),smoothstep(.05,.6,g)); c = mix(c,vec3(1.25,1.02,.78),smoothstep(.55,1.,g)); c *= .80+.30*n1;
		day = mix(hx(252.,238.,222.),hx(246.,186.,188.),smoothstep(.25,.62,v))*(.92+.14*n1); soak = vec3(.62,.46,.42);
		float band = smoothstep(.70,.715,v)*smoothstep(.90,.885,v); day = mix(day,hx(224.,128.,140.),band*.75); c = mix(c,c*vec3(1.05,.52,.56),band*.55);
		for(int i=0;i<9;i++){ float fi = float(i); vec2 pc = vec2(fract(fi*.618+.07),.42+.30*fract(fi*.381)); vec2 d = vec2((fract(a-pc.x+.5)-.5)*TAU*v,v-pc.y); float an = fi*2.1; d = mat2(vec2(cos(an),sin(an)),vec2(-sin(an),cos(an)))*d; d /= vec2(.030,.048); float pt = length(vec2(d.x*(1.+.45*d.y),d.y)); day = mix(day,hx(255.,244.,240.),smoothstep(1.,.85,pt)*.85); c = mix(c,vec3(1.1,.46,.52),smoothstep(1.,.85,pt)*.75); }
		c *= FRONT_FACING ? .82 : 1.12;
	} else if(kind==11){ // seed heads
		float v = COLOR.r; float rw = v*26./PI; float sd = step(0.,cos(2.*TAU*COLOR.g)); float q = fract(rw+.5*(1.-sd)); float gr = smoothstep(.0,.55,q)*smoothstep(1.,.75,q)*(1.-.75*pow(abs(cos(2.*TAU*COLOR.g))<.25?1.:0.,1.)); // two rows of husks, light between them
		c = mix(vec3(.62,.25,.05),vec3(1.22,.78,.28),gr)*mix(1.10,.72,smoothstep(.35,1.,v)); c = mix(c,vec3(.60,.26,.08),pow(f,2.5)*.6); day = mix(hx(200.,150.,78.),hx(248.,218.,138.),gr); soak = vec3(.55,.42,.20);
	} else if(kind==13){ // oiled paper drum on hoops
		float v = COLOR.r; float a = atan(o.x,o.z); float n1 = texture(fibre,vec2(a*.6,v*1.2)).r; float g = exp(-pow((v-.42)/.42,2.))*(1.-.45*f*f);
		c = mix(vec3(.85,.36,.10),vec3(1.08,.72,.32),smoothstep(.15,.6,g)); c = mix(c,vec3(1.10,.82,.42),smoothstep(.55,.98,g)); c *= .80+.28*n1; c *= 1.-.30*smoothstep(.40,.48,abs(fract(v*6.)-.5)); day = mix(hx(236.,214.,170.),hx(250.,238.,208.),n1)*(1.-.22*smoothstep(.40,.48,abs(fract(v*6.)-.5))); soak = vec3(.7,.48,.22);
	} else if(kind==12){ // warm ribbed glass under the arch, brightest at the crown
		float v = COLOR.r; float rb = .82+.24*abs(sin(v*95.)); c = mix(vec3(.95,.58,.26),vec3(1.5,1.22,.80),smoothstep(.0,.85,v))*rb; day = hx(246.,232.,200.)*rb;
	} else {
		vec2 p = COLOR.gb*2.-1.; float r = f; float bx = COLOR.r*2.-1.; float flank = 1.-smoothstep(.12,.55,abs(bx)); vec2 p2 = vec2(bx*.6+.35,p.y); float m = mix(texture(fibre,p*.22+.4).r*.65+texture(fibre,p*.6+.1).r*.35,texture(fibre,p2*.22+.4).r*.65+texture(fibre,p2*.6+.1).r*.35,flank);
float side = dot(p,normalize(vec2(.55,-.83))); // a moon a few days before full: soft shadow on its upper side, grey seas
		c = mix(vec3(.98,.84,.60),vec3(.80,.60,.42),smoothstep(.40,1.,r)); c = mix(c*vec3(.60,.60,.72),c,smoothstep(.36,.56,m));
		c = mix(vec3(.20,.22,.46),c,smoothstep(-.78,-.05,side+flank*.75+.10*(m-.5)-.30*(p.x*.83+p.y*.55)*(p.x*.83+p.y*.55)));
		day = mix(hx(216.,217.,224.),hx(250.,245.,232.),smoothstep(.36,.56,m)); soak = vec3(.35,.34,.32);
	}
	ALBEDO = day*(1.-lit); EMISSION = c*power*lit; ROUGHNESS = .7;
}
void light(){
	float k = dot(NORMAL,LIGHT); float a = smoothstep(-.12,.42,k);
	DIFFUSE_LIGHT += LIGHT_COLOR/PI*ATTENUATION*(vec3(a*.92)+soak*smoothstep(.0,.7,-k)*.5);
}
