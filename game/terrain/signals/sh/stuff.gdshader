shader_type spatial;
// One material for metal, wood, stone, lacquer. "kind": 0 painted cast iron, 1 brass and copper, 2 brushed metal, 3 wood, 4 stone, 5 lacquer / enamel
render_mode cull_back;
uniform vec3 base : source_color = vec3(.5);
uniform vec3 deep : source_color = vec3(.1);
uniform vec3 sky : source_color = vec3(.55,.68,.95);
uniform int kind = 0;
uniform float day = 1.;
uniform float gloss = .5;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 lamp = vec3(0.); // the light that is on now, in model space
uniform vec3 lampcol : source_color = vec3(0.);
varying vec3 o; varying vec3 on;
void vertex(){ o = VERTEX; on = NORMAL; }
float tri(vec3 p, vec3 n){ vec3 w = pow(abs(n),vec3(4.)); w /= w.x+w.y+w.z; return texture(grain,p.zy).r*w.x+texture(grain,p.xz).r*w.y+texture(grain,p.xy).r*w.z; }
float field(vec3 p, vec3 n){
	if(kind==0) return tri(p*5.,n)*.55+tri(p*17.,n)*.45;
	if(kind==1) return tri(p*vec3(9.),n)*.6+tri(p*31.,n)*.4;
	if(kind==2) return tri(p*vec3(60.,1.6,60.),n);
	if(kind==3){ float g = tri(p*vec3(16.,.9,16.)+.25*tri(p*vec3(2.,.5,2.),n),n); return g*.7+tri(p*vec3(70.,3.,70.),n)*.3; }
	if(kind==4) return tri(p*6.,n)*.5+tri(p*30.,n)*.5;
	if(kind==6) return .5+.35*(tri(p*4.,n)-.5)+.25*(tri(p*22.,n)-.5); // enamel fired on sheet metal: soft waves, fine orange peel
	return .5+.1*tri(p*8.,n);
}
void fragment(){
	vec3 n = normalize(on); float f0 = field(o,n);
	float amp = kind==0 ? .0016 : kind==1 ? .0009 : kind==2 ? .0004 : kind==3 ? .0022 : kind==4 ? .0040 : .0004;
	vec3 vp = VERTEX; vec3 dx = dFdx(vp), dy = dFdy(vp); float hx = dFdx(f0)*amp, hy = dFdy(f0)*amp;
	vec3 N = normalize(NORMAL); vec3 r1 = cross(dy,N), r2 = cross(N,dx); float det = dot(dx,r1);
	float near = 1.-smoothstep(5.,14.,-vp.z);
	vec3 nn = normalize(abs(det)*N-near*sign(det)*(hx*r1+hy*r2)+vec3(1e-9)); NORMAL = nn;
	float v = clamp((f0-.5)*1.9+.5,0.,1.);
	float up = n.y*.5+.5;
	vec3 c = mix(deep,base,.35+.65*smoothstep(.05,.95,up*.55+v*.45));
	float rough = 1.-gloss;
	if(kind==1){ c = mix(c,vec3(.20,.42,.37),smoothstep(.62,.85,v)*.22); rough += (v-.5)*.35; }
	if(kind==0){ rough += (v-.5)*.22; c = mix(c,mix(deep,base,.35+.65*smoothstep(.05,.95,up*.8+.1)),.62); }
	if(kind==3){ c = mix(c*.72,c*1.18,smoothstep(.25,.75,f0)); rough += .1; }
	if(kind==4) c *= .84+.32*v;
	ALBEDO = c; ROUGHNESS = clamp(rough,.06,1.); METALLIC = 0.; SPECULAR = kind==4||kind==3 ? .25 : .55;
	// soft painted reflection: sky above, ground below
	vec3 rf = reflect(-VIEW,nn); float ry = (INV_VIEW_MATRIX*vec4(rf,0.)).y;
	float fr = pow(1.-clamp(dot(nn,VIEW),0.,1.),3.5);
	float shine = kind==2 ? .75 : kind==1 ? .60 : kind==5 ? .30 : kind==0 ? .20 : .05;
	vec3 env = mix(vec3(.30,.26,.25),sky,smoothstep(-.12,.10,ry)); env = mix(env,vec3(1.)*(.4+.6*length(sky)),smoothstep(.45,.60,ry)*(1.-smoothstep(.66,.90,ry))*.55);
	vec3 tint = kind==1||kind==2 ? base*1.25 : vec3(1.);
	vec3 e = env*tint*(shine*.42+fr*.55*(kind==4||kind==3?.3:1.))*mix(.62,1.,day)*(kind==0 ? .9+.2*v : .75+.5*v);
	vec3 L = lamp-o; float d = length(L);
	e += lampcol*(c+.05)*clamp(dot(n,L/d)*.8+.2,0.,1.)*.050/(d*d+.018)*step(.001,length(lamp));
	if(kind==2) e *= mix(.35,1.15,smoothstep(-.15,.75,nn.x*.8+nn.y*.5))*(.7+.6*v); // light side and dark side, so it reads as metal
	EMISSION = (e*(kind==4 ? mix(.45,1.,day) : 1.)+c*mix(vec3(1.),sky,.35)*.30*(1.-day)*(kind==4 ? .25 : 1.))*.8;
}
