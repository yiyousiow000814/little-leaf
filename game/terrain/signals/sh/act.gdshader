shader_type spatial;
// the parts that light up and move. on = how strongly it is lit, move = how far the change has come, t = seconds
render_mode cull_disabled;
uniform vec3 hue : source_color; uniform vec3 hot : source_color; uniform float on = 0.; uniform float move = 0.; uniform float t = 0.; uniform float day = 1.; uniform float power = 1.;
uniform int mode = 0; // 9 dew, 10 maple glass, 11 floating lantern, 12 its brass, 13 mark ring, 0 star, 1 floating cube, 2 ink on paper, 3 sand, 4 top of the sand, 5 eye, 6 eyelid, 7 lashes
uniform vec3 pivot = vec3(0.); uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
varying vec4 k; varying vec3 o;
const float R = .167;
void vertex(){
	k = COLOR; vec3 p = VERTEX; vec3 n = NORMAL;
	if(mode==9){ float s = mix(.46,1.,move); vec3 c0 = pivot; c0.y -= (1.-s)*.10; c0.z -= .05*(1.-s); vec3 q = (p-pivot)*s; q.y *= 1.-.10*(1.-move); q.xz *= 1.+.012*sin(t*1.4)*on; p = c0+q; }
	if(mode==11||mode==12){ p.y += move; float a = .05*sin(t*.9); p.x += a*(p.y-pivot.y-move)+.006*sin(t*.7); p.y += .008*sin(t*1.3); }
	if(mode==1){ float a = t*.35+pivot.y*2.; float c = cos(a), s = sin(a); vec3 q = p-pivot; q = vec3(q.x*c+q.z*s,q.y,-q.x*s+q.z*c); p = pivot+q+vec3(0.,.012*sin(t*1.1+pivot.y*3.),0.); n = vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c); }
	if(mode==4){ float h = R*(move*1.6-.92); float f = sqrt(max(R*R-h*h,0.))/R; p.x *= f; p.z *= f; p.y = pivot.y+h-.040*on*exp(-k.g*k.g*9.)+.010*(1.-on)*exp(-k.g*k.g*4.); n = vec3(0.,1.,0.); }
	if(mode==6||mode==7){ vec2 d = (k.gb-.5)*.4; p += vec3(0.,d.x,d.y)*move; }
	o = p; VERTEX = p; NORMAL = n;
}
void fragment(){
	vec3 n = normalize(NORMAL); if(dot(n,VIEW)<0.) n = -n; float nv = dot(n,VIEW); vec3 wn = (INV_VIEW_MATRIX*vec4(n,0.)).xyz; float up = wn.y*.5+.5;
	vec3 hd = hue.r>.5 && hue.g>.2 ? vec3(.85,.56,.03) : hue; vec3 lit = hue; vec3 off = vec3(0.); float w = on; vec3 sheen = vec3(0.);
	float dk = mix(.30,1.,day); vec3 rf = reflect(-VIEW,n); float ry = (INV_VIEW_MATRIX*vec4(rf,0.)).y; float fr = pow(1.-nv,3.);
	if(mode<=1){
		float r = length(k.gb*2.-1.); lit = mix(hue,hot,.48*pow(nv,3.)*(1.-.6*r))*(.78+.50*nv); off = (hd*(.10+.16*up)+vec3(.014))*dk;
		if(mode==0){ w = on*(1.-smoothstep(move*1.3-.25,move*1.3,r)); float a = atan(k.b-.5,k.g-.5); lit *= .93+.10*cos(5.*(a-1.5708)); }
		sheen = vec3(.62,.74,.92)*(fr*.4+smoothstep(.35,.6,ry)*.12)*mix(.15,1.,day)*(1.-w*.7);
	} else if(mode==2){
		vec2 q = k.gb*2.-1.; float g = texture(grain,k.gb*.55+pivot.y*.37).r-.5; float f = texture(grain,k.gb*vec2(2.6,.7)+.3).r-.5; float r = length(q)+g*.42+f*.10;
		float s = move; float ink = 1.-smoothstep(1.02*s-.40*s-.02,1.02*s,r); float edge = exp(-pow((r-.72*s)*9.,2.))*s;
		vec3 pap = vec3(.86,.83,.76)*(.92+.30*f)*mix(.30,.70,day); float ring = exp(-pow((length(q)+g*.25-.62)*13.,2.)); off = pap*mix(vec3(1.),hd+.25,ring*.62);
		lit = mix(mix(hue,vec3(1.,.93,.82),.50)*.95*(1.+.3*f),mix(hue,hot,.30*exp(-dot(q,q)*3.))*(1.05+.5*f),clamp(ink+edge*.25,0.,1.));
	} else if(mode==3||mode==4){
		float h = R*(move*1.6-.92); if(mode==3 && o.y>pivot.y+h) discard;
		float g = texture(grain,o.xy*5.+o.z*3.).r; float f = texture(grain,(o.xy+o.zz)*31.).r; lit = mix((hue.r>.5 && hue.g<.2 ? hue*vec3(1.,.55,.8) : hue),hot,.05*g+.05*f)*(.62+.62*f)*(mode==4?1.12:1.); off = mix(hd,vec3(.62,.45,.28),.35)*(.22+.28*up)*(.55+.9*f)*dk;
	} else if(mode==5){
		// a drawn eye: tinted white, deep rim of the iris, bright lower half, pupil, two highlights
		vec2 q = vec2((k.g-.5)*.196,(k.b-.5)*.2)-vec2(0.,.012); float r = length(q*vec2(1.,.86)); float a = atan(q.y,q.x);
		float iris = 1.-smoothstep(.0600,.0625,r); float pup = 1.-smoothstep(.0215,.0240,length(q*vec2(1.15,.80)));
		vec3 wh = mix(hue,vec3(1.,.95,.86),.34)*.98;
		float rays = .5+.5*sin(a*19.+3.*sin(a*7.)); vec3 ir = mix(hue*1.02,hot,smoothstep(.02,-.055,q.y)*.62+.10*rays*smoothstep(.02,.05,r)); ir = mix(ir,hue*.52,smoothstep(.049,.060,r)); ir *= 1.-.22*smoothstep(.0,.055,q.y);
		lit = mix(wh,ir,iris); lit = mix(lit,hue*.10+vec3(.03,.008,.016),pup*.94);
		float hi = 1.-smoothstep(.0118,.0135,length((q-vec2(-.024,.030))*vec2(1.,.85))); hi = max(hi,1.-smoothstep(.0058,.0070,length(q-vec2(.026,-.026)))); lit = mix(lit,vec3(1.25),hi);
		lit *= 1.-.38*smoothstep(.040,.075,(k.b-.5)*.2+.35*(k.g-.5)*(k.g-.5)); w = 1.; lit *= mix(.10,1.,on);
	} else if(mode==9){ // a drop: bright rim at the bottom, small window of sky at the top
		float r = 1.-nv; lit = mix(hue,hot,.55*pow(nv,2.5)*(1.-up*.6))*(.80+.42*nv); off = mix(vec3(.16,.26,.24),hd*.55,.50)*(.35+.9*pow(1.-up,2.)+.5*fr)*dk; sheen = vec3(.75,.88,1.)*(smoothstep(.62,.98,ry)*.42+fr*.35)*mix(.18,1.,day)*(1.-w*.45);
	} else if(mode==10){ // glass leaf: veins from the foot of the leaf, colour runs along them
		vec2 q = k.gb*2.-1.; vec2 b0 = vec2(0.,-.50); vec2 qq = vec2(abs(q.x),q.y); float d = 9.;
		vec2 tips[4] = vec2[](vec2(0.,.86),vec2(.92,.46),vec2(.60,-.33),vec2(.60,-.33));
		for(int i=0;i<4;i++){ vec2 e = tips[i]-b0; float h = clamp(dot(qq-b0,e)/dot(e,e),0.,1.); d = min(d,length(qq-b0-e*h)+.012*h); float s2 = abs(fract(h*6.+abs(length(qq-b0-e*h))*2.6)-.5); d = min(d,.012+s2*.16+length(qq-b0-e*h)*.22); }
		float vein = 1.-smoothstep(.016,.040,d); float dist = length(q-b0); float fr0 = move*1.75; w = on*(1.-smoothstep(fr0-.30,fr0,dist+.5*min(d,.2)));
		float g = texture(grain,q*.35+pivot.y).r; lit = mix(hue,hot,.34*exp(-dist*dist*1.2)+.22*g)*(.80+.40*g); lit = mix(lit,hue*.42,vein*.75); off = hd*(.13+.16*up)*(.7+.6*g)*dk; off = mix(off,off*.4,vein); sheen = vec3(.62,.74,.92)*fr*.3*mix(.15,1.,day);
	} else if(mode==11){ float r = length(o.xz-pivot.xz); lit = mix(hue,hot,.52*pow(nv,2.))*(.80+.42*nv); w = 1.;
	} else if(mode==12){ lit = vec3(.46,.30,.12)*(.4+.8*up)*mix(.5,1.,day)+hue*.10; w = 1.;
	} else if(mode==13){ lit = mix(hue,hot,.2)*.95; off = hd*.42*dk;
	} else if(mode==8){ // the inside of the ears: thin horn, lit from behind
		float f = texture(grain,o.xy*vec2(9.,2.)+pivot.y).r; off = vec3(.30,.10,.07)*(.7+.6*f)*(.55+.5*up)*mix(.40,1.,day); lit = mix(hue,hot,.30*f)*(.80+.35*f);
	} else if(mode==6){
		float f = texture(grain,o.xy*vec2(9.,1.2)+pivot.y).r; lit = vec3(.52,.29,.14)*(.70+.6*f)*(.55+.55*up)*mix(.42,.95,day)+hue*.10*on; w = 1.;
	} else { lit = mix(hd,vec3(.10,.04,.03),.55*on+.12)*mix(.40,.85,day); w = 1.; }
	ALBEDO = vec3(0.); SPECULAR = 0.; ROUGHNESS = 1.;
	EMISSION = mix(off,lit*(mode==6||mode==7||mode==12?1.:power*mix(.95,1.12,day)),w)+sheen;
}
