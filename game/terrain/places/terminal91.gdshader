shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
varying vec3 p;
varying vec3 normal;
varying flat int surface_id;

void vertex(){
	vec3 v=VERTEX-vec3(9881.99,88.3,9859.27);
	p=vec3(dot(v.xz,vec2(.9394,-.3429)),dot(v.xz,vec2(-.3429,-.9394)),v.y);
	normal=NORMAL;
	surface_id=int(round(COLOR.a*255.));
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float seed(vec2 cell){
	vec3 d=fract(cell.xyx*vec3(.1031,.103,.0973));
	d+=dot(d,d.yzx+31.32);
	return fract((d.x+d.y)*d.z);
}
void fragment(){
	int finish=surface_id;
	vec3 eye=mat3(INV_VIEW_MATRIX)*VIEW;
	vec3 n=normalize(normal);
	if(dot(eye,n)<0.)n=-n;
	NORMAL=mat3(VIEW_MATRIX)*n;
	vec3 c=pow(COLOR.rgb,vec3(2.2));
	float gain=.69;
	if(finish==0 && c.r>.58 && c.g>.39 && c.b<.60)c*=vec3(.85,1.,1.);
	if(finish==1)c*=vec3(.68,.81,.88);
	if(finish==4)c=mix(c,vec3(.425,.21,.137),.84);
	if(finish==8)c=mix(c,vec3(.395,.225,.125),.49)*vec3(.92,1.,.96);
	if(finish==5)c*=vec3(.895,.94,.86);
	bool forecourt=finish==9;
	if(forecourt){
		c=vec3(.555,.515,.436);
		// Keep the tactile route on the paving itself, even on triangles
		// whose crossfall differs from the old guidance mesh.
		bool guide=(abs(p.y+8.)<.28 && p.x>-.24 && p.x<41.12)
			|| (abs(p.x-40.84)<.28 && p.y>=-14.89 && p.y< -8.)
			|| (abs(p.x-.04)<.28 && p.y>=-8. && p.y< -4.22)
			|| (abs(p.x-2.05)<.28 && p.y<=-8. && (p.y> -12.39 || p.y< -15.42));
		if(guide){finish=7;c=vec3(.64,.378,.098);}
	}
	if(finish==7)gain=.76;
	vec2 uv=abs(dot(n.xz,vec2(.9394,-.3429)))>.68?p.yz:p.xz;
	if(finish==3){
		// Sky and glazing bar reflections run across the entire fanlight,
		// including its curved head. Fade narrow highlights with distance.
		vec3 ray=reflect(-eye,n);
		float angle=dot(ray.xz,vec2(.9394,-.3429));
		float u=uv.y+uv.x*.68+angle*1.8;
		float aa=max(.008,fwidth(u)*.6);
		float s=fract(u*.415);
		float band=smoothstep(.225-aa,.225+aa,s)*(1.-smoothstep(.325-aa,.325+aa,s));
		float thin=smoothstep(.34-aa,.34+aa,s)*(1.-smoothstep(.363-aa,.363+aa,s));
		float sky=smoothstep(-.2,.51,ray.y);
		float glint=1.-smoothstep(.02,.68,abs(p.z-6.73+.52*angle));
		c=mix(vec3(.132,.21,.26),vec3(.495,.68,.805),sky);
		c+=vec3(.31,.32,.32)*(band+.45*thin)*(1.-smoothstep(.06,.46,aa))+.23*glint;
		EMISSION=c*vec3(.18,.21,.24);
	} else if(finish==11){
		EMISSION=vec3(1.,.76,.41)*1.24;
	} else if(finish==13){
		gain=.697;
		EMISSION=c*.035;
	} else if(finish==12){
		EMISSION=c*vec3(.22,.20,.15);
		gain=.84;
	} else if(finish==8){
		float board=abs(n.y)>.5?p.y:p.z;
		float growth=sin(board*174.+sin(p.x*3.2)*1.8+cos(board*74.+p.x));
		c*=1.+.108*growth*(1.-smoothstep(.003,.023,fwidth(board)));
	} else if(finish==7){
		// Long ribs follow the route. Dot fields mark turns, steps and exits.
		bool turn=abs(p.y+8.)<.28 && (p.x<.32 || abs(p.x-2.05)<.28 || p.x>40.56);
		bool warning=turn || (p.x>40.56 && p.y< -14.33)
			|| (p.y> -4.78 && p.x<.32)
			|| (abs(p.x-2.05)<.28 && ((p.y< -11.83 && p.y> -15.98) || p.y< -19.3));
		vec2 q=fract(p.xy/.066)-.5;
		float relief=1.-smoothstep(.17,.25,length(q));
		if(forecourt && !warning){
			float across=abs(p.y+8.)<.28?p.y+8.:p.x-(p.x>40.56?40.84:p.x<.32?.04:2.05);
			float u=abs(fract(across/.09333)-.5);
			relief=1.-smoothstep(.13,.24,u);
		}
		c*=1.+.25*relief*(1.-smoothstep(.008,.045,length(fwidth(p.xy))));
		gain=.73;
	} else if(finish==14){
		// One line per shared boundary, on the very same stone surface.
		vec2 pitch=vec2(.39,.215);
		vec2 q=p.xy/pitch;
		vec2 px=max(fwidth(q)*.5,vec2(.001));
		q.x+=.5*mod(floor(q.y),2.);
		vec2 joint=min(fract(q),1.-fract(q));
		vec2 seams=(1.-smoothstep(.006/pitch-px,.006/pitch+px,joint))*(1.-smoothstep(.24,.63,px));
		c=mix(vec3(.37,.326,.269),vec3(.47,.427,.359),seed(floor(q)));
		c*=1.-.30*max(seams.x,seams.y);
		float dx=abs(mod(p.x+37.27+2.25,4.5)-2.25);
		float edge=max(abs(p.x+23.77)-13.51,abs(p.y+12.48)-3.13);
		float stripe=min(dx,abs(p.y+9.4));
		float aa=max(.002,max(fwidth(p.x),fwidth(p.y))*.57);
		float paint=1.-smoothstep(.043-aa,.043+aa,stripe);
		c=mix(c,vec3(.91,.87,.75),paint*(1.-smoothstep(-aa,aa,edge))*.93);
		gain=.73;
	} else if(finish==10){
		float t=seed(floor(p.xy*27.));
		float m=sin(p.x*3.+sin(p.y*2.))*cos(p.y*3.2+p.x*1.7);
		float width=min(-16.50-p.y,p.y-(-19.46+.077*p.x+.0009*pow(max(0.,p.x-4.),2.)));
		width=min(width,max(.42-p.x,p.x-3.72));
		c=mix(vec3(.134,.207,.044),vec3(.279,.363,.107),.5+.28*m+.4*(t-.5));
		if(width<.12)c=vec3(.43,.388,.30)*(.9+.10*step(.017,fract(p.x)));
	} else if(finish==6){
		vec2 d=(p.xy-vec2(.1,4.))/vec2(6.5,7.5);
		float t=atan(d.y,d.x);
		float lane=t*2.546479;
		float rise=asin(clamp((p.z-12.66)*.2,0.,.99999))*5.;
		float joint=abs(fract(rise/.72+.5*mod(floor(lane),2.))-.5);
		float px=clamp(fwidth(rise)*.65,.004,.2);
		float lines=(1.-smoothstep(.006,.018+px,joint))*(1.-smoothstep(.03,.14,px));
		float wash=sin(t*21.+p.z*1.48)*.4+cos(t*38.-rise)*.32+sin(t*3.+p.z*2.4)*.28;
		c=mix(vec3(.148,.245,.221),vec3(.28,.432,.358),.46+.28*wash+.2*n.y);
		c*=1.-lines*.16;
	} else if(finish==15){
		float profile=abs(fract(p.y/.268)-.5);
		float width=clamp(fwidth(p.y)*2.,.003,.25);
		c*=1.-.24*(1.-smoothstep(.015,.039+width,profile))*(1.-smoothstep(.09,.25,width));
	} else if(finish>0){
		vec2 pitch=vec2(.78,.37);
		float seam=.013;
		if(finish==9){uv=p.xy;pitch=vec2(.89,.58);gain=.519;seam=.011;}
		if(finish==5){pitch=vec2(.87,.53);uv=p.xy;seam=.014;gain=.588;}
		if(finish==4){gain=.648;pitch=vec2(.264,.092);seam=.008;}
		if(finish==2){
			pitch=vec2(.295,.208);
			uv=abs(dot(n.xz,vec2(.9394,-.3429)))>.38?p.yx:p.xy;
			seam=.009;
			gain=.98;
		}
		vec2 q=uv/pitch;
		vec2 px=max(vec2(.001),fwidth(q)*.5);
		q.x+=.5*mod(floor(q.y),2.);
		vec2 f=fract(q);
		vec2 fade=1.-smoothstep(vec2(.18),vec2(.62),px);
		vec2 line=(1.-smoothstep(seam/pitch-px,seam/pitch+px,min(f,1.-f)))*fade;
		c*=1.+(seed(floor(q))-.5)*(finish==2?.31:.115)*min(fade.x,fade.y);
		if(finish==2)c*=vec3(1.08,1.10,1.09)*(1.-.145*f.y*fade.y);
		if(finish==4)c*=vec3(.95,1.05,1.06);
		float joint=max(line.x,line.y);
		c=mix(c,finish==4?vec3(.64,.495,.36):c*.52,joint*(finish==4?.36:.82));
	}
	ALBEDO=c*gain;
	if(finish==5 || finish==7 || finish==9)EMISSION=c*vec3(.02,.042,.107);
	if(finish==8)EMISSION=c*vec3(.015,.05,.09);
	ROUGHNESS=.8;
}
