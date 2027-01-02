shader_type spatial;
// Coloured glass. COLOR.gb = place on the lens. pattern 0 diamond prisms, 1 fine dots behind smoked glass, 2 rings, 3 barrel with prism rings
render_mode cull_back;
uniform vec3 hue : source_color = vec3(1.,.1,.1);
uniform vec3 hot : source_color = vec3(1.,.6,.5);
uniform float lit = 0.; uniform float grow = 1.; // a lamp warming up: from the middle, in the harbour barrels from the bottom
uniform float day = 1.;
uniform int pattern = 0;
uniform bool man = false;
uniform sampler2D figure : filter_linear_mipmap;
varying vec4 k;
void vertex(){ k = COLOR; }
void fragment(){
	vec2 q = k.gb*2.-1.; float r = length(q); float fade = 1.-smoothstep(3.,11.,-VERTEX.z);
	float p = 0.; vec2 g = q;
	if(pattern==0){ g = mat2(vec2(.7071,.7071),vec2(-.7071,.7071))*q*6.5; vec2 c = abs(fract(g)-.5)*2.; p = 1.-max(c.x,c.y); }
	else if(pattern==1){ g = q*13.; g.x += step(.5,fract(floor(g.y)*.5))*.5; p = smoothstep(.62,.18,length(fract(g)-.5)*1.55); }
	else if(pattern==2){ p = .5+.5*cos(r*34.); }
	else { r = length(q*vec2(.92,.80)); p = pow(abs(sin(17.28*q.y)),.7); p *= mix(.7,1.,step(.03,abs(fract(q.x*3.)-.5))); }
	float core = pattern==3 ? exp(-r*r*1.9) : exp(-r*r*1.4);
	float fr = pow(1.-clamp(dot(normalize(NORMAL),VIEW),0.,1.),3.);
	float m = man ? texture(figure,vec2(k.g,1.-k.b)).r : 1.;
	float pp = mix(.5,p,fade);
	vec3 on = mix(hue,hot,core*.50*(.45+.7*pp))*(.62+.95*core)*(.72+.52*pp);
	vec3 hd = hue.r>.5 && hue.g>.2 ? vec3(.80,.56,.03) : hue; // dark amber must look yellow, not red
	vec3 off = pattern==1 ? mix(vec3(.012,.016,.022),hd*.10,pp*.55) : hd*(.10+.13*pp)+vec3(.012);
	if(man){ off = mix(vec3(.018,.020,.026),hue*.10,m); on = mix(vec3(.020,.022,.028)+hue*.035,mix(hue,hot,.30*core)*(.95+.28*pp),m); }
	float gk = pattern==3 ? k.b : r; float L = lit*(1.-smoothstep(grow*1.4-.38,grow*1.4,gk));
	ALBEDO = vec3(0.); ROUGHNESS = .3; SPECULAR = 0.; // other lights must not recolour a dark lens
	vec3 rf = reflect(-VIEW,normalize(NORMAL)); float ry = (INV_VIEW_MATRIX*vec4(rf,0.)).y;
	vec3 sheen = vec3(.62,.74,.92)*(fr*.45+smoothstep(.10,.50,ry)*.055)*mix(.15,1.,day)*(1.-L*.75);
	EMISSION = on*L*mix(.92,1.12,day)+off*mix(.16,.62,day)*(1.-L)+sheen;
}
