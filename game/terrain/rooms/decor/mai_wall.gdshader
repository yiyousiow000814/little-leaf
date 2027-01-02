shader_type spatial;
render_mode cull_disabled;
#include "res://town/relative.gdshaderinc"

uniform vec3 c0;
uniform vec3 c1;
uniform vec3 c2;
uniform vec3 c3;
uniform int surface_type=0;
uniform sampler2D art:filter_linear_mipmap_anisotropic, repeat_enable;
float noise2d(vec2 p){
	vec2 v=floor(p);
	vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
	vec4 a=fract(sin(dot(v,vec2(23.38,73.41))+vec4(0.,23.38,73.41,96.79))*271.3);
	return mix(mix(a.x,a.y,f.x),mix(a.z,a.w,f.x),f.y);
}
void vertex(){
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	if(!FRONT_FACING)NORMAL=-NORMAL;
	vec2 p=vec2(UV.x*3.,(1.-UV.y)*2.9);
	vec3 w=texture(art,vec2(UV.x,clamp(UV.y,.002,.998))).rgb;
	vec3 ink=clamp(c0*(1.-w.r-w.g-w.b)+c1*w.r+c2*w.g+c3*w.b,0.,1.);
	vec3 paint=mix(ink/12.92,pow((ink+.055)/1.055,vec3(2.4)),step(vec3(.04045),ink));
	float close=1.-smoothstep(3.,7.5,length(VERTEX));
	float coat=smoothstep(.05,.79,w.r+w.g+w.b);
	float texture_height=.0033*noise2d(p*vec2(2.1,2.7))+.00018*noise2d(p*17.);
	float relief=1.;
	float roughness=.91;
	if(surface_type==1){
		// Dry brush where the lime and colour coat meet.
		float streak=noise2d(p*vec2(3.,148.))-.5;
		texture_height+=.00022*streak;
		relief+=.028*streak*coat;
	}else if(surface_type==2 && p.y<1.01){
		float joint=1.-smoothstep(.001,.005,abs(fract(p.x/.15+.5)-.5)*.15);
		texture_height=.0008*noise2d(p*vec2(45.,2.1))-.006*joint;
		relief-=.093*joint;
		roughness=.69;
	}else if(surface_type==3){
		texture_height=.008*coat;
		roughness=mix(.9,.35,coat);
		relief+=.036*(noise2d(floor(p*6.))-.5)*coat;
	}else if(surface_type==4){
		texture_height+=.014*coat;
		roughness=mix(.9,.77,coat);
		relief-=.06*coat*(1.-coat);
	}else if(surface_type==5){
		texture_height*=.16;
		relief-=.03*(1.-smoothstep(.0007,.003,abs(fract(p.x/.6+.5)-.5)*.6));
		roughness=.95;
	}
	// Surface gradients in view space; no normal-map seam on a rotated wall.
	vec3 a=dFdx(VERTEX),b=dFdy(VERTEX);
	vec3 u=cross(b,NORMAL),v=cross(NORMAL,a);
	float det=dot(a,u);
	vec3 slope=(dFdx(texture_height)*u+dFdy(texture_height)*v)*sign(det)/max(abs(det),.0000001);
	NORMAL=normalize(NORMAL-slope*close*min(1.,.35/max(.001,length(slope))));
	float shade=mix(.83,1.,smoothstep(.0,.14,min(p.y,2.98-p.y)));
	paint*=mix(1.,relief,close)*shade;
	ALBEDO=OUTPUT_IS_SRGB?pow(paint,vec3(1./2.2)):paint;
	ROUGHNESS=roughness;
}
