shader_type spatial;
// Lit glass of the second group: 0 leaf, 1 lighthouse lens, 2 honeycomb, 3 milk-glass moon.
render_mode cull_disabled, unshaded, shadows_disabled;
#include "res://terrain/petals/dusk.gdshaderinc"
uniform int kind = 0;  uniform float power = 1.;
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
varying vec3 o;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
     o = VERTEX; }
float hex(vec2 p){ p.x *= 1.1547; p.y += .5*mod(floor(p.x),2.); p = abs(fract(p)-.5); return abs(max(p.x*1.5+p.y,p.y*2.)-1.); }
void fragment(){ float al = 1.;
	vec3 n = normalize(NORMAL); float f = 1.-clamp(abs(dot(n,VIEW)),0.,1.); vec3 c;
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
	} else if(kind==2){
		float a = atan(o.x,o.z)/TAU; float e = hex(vec2(a*18.,o.y*16.)); float cell = texture(fibre,vec2(floor(a*18.)*.137,floor(o.y*16.)*.211)).r;
		c = mix(vec3(.72,.19,.02),vec3(1.,.56,.11),smoothstep(.0,.55,(1.-f)*.8+cell*.35)); c = mix(c,vec3(1.3,.98,.48),smoothstep(.55,1.15,(1.-f)*.8+cell*.4));
		c = mix(vec3(.50,.13,.02),c,smoothstep(.03,.16,e)); c += vec3(1.,.8,.5)*smoothstep(.75,1.,e)*.18;
	} else if(kind==4){ // open gas chimney: clear glass, seen at its edges, warm low down
		float h = clamp(COLOR.r,0.,1.); float g = exp(-pow((h-.26)/.30,2.)); float str = texture(fibre,vec2(atan(o.x,o.z)*.9,h*.35)).r;
		c = mix(vec3(.42,.52,.66),vec3(1.05,.72,.34),clamp(g*1.2,0.,1.))*(.75+.5*str); c += vec3(.75,.85,1.)*pow(f,2.)*.35+vec3(1.,.8,.5)*smoothstep(.965,1.,h)*.6;
		al = clamp(.10+.62*pow(f,1.7)+.30*g+.45*smoothstep(.96,1.,h),0.,1.);
	} else if(kind==5){ // gas flame
		float h = clamp(COLOR.r,0.,1.); c = mix(vec3(.55,.70,1.1),vec3(1.7,1.45,.95),smoothstep(.02,.22,h)); c = mix(c,vec3(1.6,.92,.36),smoothstep(.55,1.,h)+.5*f*f);
	} else if(kind==6){ // milk-glass cloud: under side holds the light, the thin rim shines, the back stays cool
		float v = COLOR.b; float under = COLOR.r; float m = texture(fibre,vec2(o.x*1.3+.2,o.z*.9+o.y*2.)).r*.6+texture(fibre,o.xz*3.).r*.4;
		vec3 low = mix(vec3(1.28,1.08,.80),vec3(.98,.80,.66),smoothstep(.25,.95,v)); vec3 top = mix(vec3(.50,.54,.86),vec3(.86,.78,.88),smoothstep(.45,.98,v));
		c = mix(top,low,smoothstep(.2,.8,under))*(.80+.36*m); c += vec3(1.,.86,.66)*smoothstep(.90,1.,v)*.35; c += vec3(.5,.6,.95)*pow(f,3.)*.25;
	} else if(kind==7){ // embers in the split log
		float n1 = texture(fibre,vec2(atan(o.x,o.z)*.6,o.y*2.6)).r; c = mix(vec3(1.35,.46,.10),vec3(1.7,1.25,.62),smoothstep(.35,.7,n1));
	} else {
		vec2 p = COLOR.gb*2.-1.; float r = length(p); float m = texture(fibre,p*.22+.4).r*.65+texture(fibre,p*.6+.1).r*.35;
		c = mix(vec3(1.0,.90,.70),vec3(.86,.68,.47),smoothstep(.45,1.,r)); float side = dot(p,normalize(vec2(.55,-.83))); c *= mix(.80,1.02,smoothstep(.3,.65,m)); c = mix(vec3(.50,.52,.80),c,smoothstep(-1.15,.15,side+.12*(m-.5))); c = mix(c,vec3(.62,.60,.82),smoothstep(.86,1.,r)*.25);
	}
	ALPHA = al; ALBEDO = mix(c*.35+vec3(.35),c*power,lit);
}
