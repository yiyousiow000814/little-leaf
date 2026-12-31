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
		float angle=dot(eye.xz,vec2(.9394,-.3429));
		float a=fract((uv.x*.76+uv.y+angle*1.35)*.47);
		float band=smoothstep(.24,.27,a)*(1.-smoothstep(.36,.39,a));
		float sky=smoothstep(-.12,.45,-eye.y);
		float reflected=1.-smoothstep(.04,.22,abs(p.z-6.78+.36*angle));
		c=mix(vec3(.18,.28,.31),vec3(.52,.72,.82),sky);
		c+=.25*band+.46*reflected;
		EMISSION=c*vec3(.19,.21,.25);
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
		c*=.93+.10*sin(p.z*.92);
	} else if(finish>0){
		vec2 pitch=vec2(.78,.37);
		float seam=.013;
		if(finish==9){uv=p.xy;pitch=vec2(.89,.58);gain=.519;seam=.011;}
		if(finish==5){pitch=vec2(.87,.53);uv=p.xy;seam=.014;gain=.588;}
		if(finish==4){gain=.648;pitch=vec2(.264,.092);seam=.008;}
		if(finish==2){
			pitch=vec2(.245,.157);
			uv=vec2(uv.x,p.z*1.8);
			seam=.009;
			gain=.98;
		}
		vec2 q=uv/pitch;
		vec2 px=max(vec2(.001),fwidth(q)*.5);
		q.x+=.5*mod(floor(q.y),2.);
		vec2 f=fract(q);
		vec2 fade=1.-smoothstep(vec2(.18),vec2(.62),px);
		vec2 line=(1.-smoothstep(seam/pitch-px,seam/pitch+px,min(f,1.-f)))*fade;
		c*=1.+(seed(floor(q))-.5)*(finish==2?.34:.115)*fade.y;
		float joint=max(line.x,line.y);
		c=mix(c,finish==4?vec3(.64,.495,.36):c*.52,joint*(finish==4?.36:.82));
	}
	ALBEDO=c*gain;
	if(finish==5 || finish==7 || finish==9)EMISSION=c*vec3(.02,.042,.107);
	if(finish==8)EMISSION=c*vec3(.015,.05,.09);
	ROUGHNESS=.8;
}
