shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
#include "res://kit/breeze.gdshaderinc"
uniform float through=0.;
uniform float gathered=1.;
uniform float vent=0.;
varying vec3 wn;

void vertex(){
	vec3 p=VERTEX;
	vec3 n=NORMAL;
	p.x+=UV2.y*(1.-gathered);
	if(UV.x>=0.){
		// Spread folds between the rings as the two panels meet.
		float relax=(1.-gathered)*smoothstep(.0,.16,UV2.x);
		p.z=mix(p.z,-.285+(p.z+.285)*.65,relax);
		// Meet the opposite edge in depth as well as width when closed.
		p.z=mix(-.285,p.z,smoothstep(0.,.025,abs(p.x)));
		n.x*=mix(.44,1.,gathered);
		if(vent>0. && UV2.x>0.){
			vec3 anchor=MODEL_MATRIX[3].xyz+vec3(0.,1.5,0.);
			vec2 w=breeze_cloth(anchor,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,.25);
			float gain=min(.15,.070/max(.001,length(w)));
			vec3 flow=breeze_local(w*gain,MODEL_MATRIX);
			flow.x*=1.-smoothstep(.35,.53,abs(p.x));
			p+=flow*(vent*pow(UV2.x,1.6));
		}
	}
	wn=normalize(MODEL_NORMAL_MATRIX*n);
	POSITION=relative_clip(p,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	vec3 n=normalize(wn);float ao=COLOR.a;
	vec3 c=COLOR.rgb*COLOR.rgb*mix(vec3(.62,.80,.98),vec3(1.),smoothstep(.0,.7,ao));
	ALBEDO=c*.45;EMISSION=c*(shade_light(n)*mix(.30,1.12,ao)+through*.22*ao*vec3(1.,.95,.6)*day_ground);
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);float l=smoothstep(-.1,.5,n)+through*smoothstep(0.,.8,-n);DIFFUSE_LIGHT+=l*ATTENUATION*LIGHT_COLOR/PI;}
