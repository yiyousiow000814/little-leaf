shader_type spatial;
render_mode diffuse_burley;
uniform vec4 dye0:source_color;
uniform vec4 dye1:source_color;
uniform vec4 dye2:source_color;
uniform int pattern=0;
varying vec3 local;
varying flat int kind;
varying vec3 pigment;

#include "res://town/relative.gdshaderinc"

void vertex() {
	local=VERTEX;
	kind=int(255.*COLOR.a+.5);
	pigment=pow(COLOR.rgb,vec3(2.2));
	if(COLOR.r>.999) pigment=dye0.rgb;
	else if(COLOR.g>.999) pigment=dye1.rgb;
	else if(COLOR.b>.999) pigment=dye2.rgb;
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	vec3 c=pigment;
	ROUGHNESS=.88;
	float range_fade=1.-smoothstep(1.6,6.,-VERTEX.z);
	if(kind==0) {
		float thread=sin(425.*local.x)*sin(461.*local.y);
		c*=1.+.042*thread*range_fade*(1.-smoothstep(.003,.008,length(fwidth(local))));
		c*=.75+.25*smoothstep(.0,.05,local.y);
	} else if(kind==8) {
		float wash=sin(local.y*34.+local.x*13.)*cos(local.z*24.-local.x*8.);
		c*=.965+.045*wash;
		float soot=smoothstep(.84,.98,local.y)*(1.-smoothstep(1.29,1.6,local.y));
		float mouth=soot*(1.-smoothstep(.32,.51,abs(local.x)))*smoothstep(.18,.26,local.z);
		c*=1.-.41*mouth;
		EMISSION=vec3(.48,.109,.013)*mouth*(1.-smoothstep(.26,.57,local.z));
	} else if(kind==9) {
		vec2 uv=vec2(local.x/.704+.5,(local.y-1.02)/.334);
		float flame=0.;
		for(int j=0;j<5;j++){
			float k=float(j);
			float t=TIME*(1.63+.18*k)+k*2.71;
			float x=uv.x-.157-.162*k+.045*cos(3.8*k+1.2);
			x+=uv.y*(.097*sin(t)+.064*sin(9.*uv.y+t)+.03*sin(11.*uv.x+TIME));
			float h=max(.12,.45+.21*sin(t)+.17*cos(t*.71)+.09*sin(5.*k));
			float d=abs(x)*(6.6+1.7*cos(k*3.3))*(1.+uv.y)+uv.y/h;
			flame=max(flame,1.-smoothstep(.19,1.22,d));
		}
		float ember=(.78+.12*sin(uv.x*37.+.88*TIME))*(1.-smoothstep(.02,.25,uv.y));
		float heat=max(ember,flame)*(1.-smoothstep(.32,.52,abs(uv.x-.5)));
		EMISSION=vec3(.076,.012,.003)+vec3(2.4,.46,.065)*heat+vec3(.47,.63,.1)*heat*heat*heat;
	} else if(kind==11) {
		float cracks=sin(local.x*89.+sin(local.y*48.+local.z*44.));
		EMISSION=vec3(.79,.095,.016)*(.18+.65*smoothstep(.58,.93,cracks))*(.86+.14*cos(2.*TIME+local.x*33.));
	} else if(kind==10) {
		float crust=sin(87.*local.x+local.z*22.)*sin(local.z*114.+local.y*45.);
		c*=.96+.053*crust*range_fade;
		c=mix(c,vec3(.97,.72,.42),.17*smoothstep(.7,.98,(mat3(INV_VIEW_MATRIX)*NORMAL).y));
	} else if(kind==7) {
		float stripe=local.x+local.y*.38+.025*sin(local.z*14.);
		float tip=smoothstep(.12,.22,local.y);
		c*=1.-.18*tip*smoothstep(.21,.83,sin(stripe*85.));
		c*=.91+.13*smoothstep(.13,.31,local.y);
		ROUGHNESS=.98;
	} else if(kind==1 || kind==6) {
		float y=local.y+local.z+.0022*sin(local.x*13.+local.z*12.);
		float grain=sin(y*161.+2.*sin(8.*y))+.53*sin(y*487.+local.x*3.);
		c*=1.+.067*grain*range_fade*(1.-smoothstep(.003,.011,fwidth(y)));
		ROUGHNESS=.67;
	} else if(kind==2) {
		ROUGHNESS=.39;
		METALLIC=.43;
		float rim=1.-clamp(dot(NORMAL,VIEW),0.,1.);
		EMISSION=sqrt(c)*(.024+.045*rim*rim);
	} else if(kind==3) {
		float slip=sin(22.*local.y+17.*local.x)*sin(13.*local.y+18.*local.z);
		c*=1.+.033*slip;
		ROUGHNESS=.48;
	} else if(kind==5) {
		vec2 p=(local.xz+vec2(.70,.258))/vec2(1.40,1.168);
		if (local.z<-.314) c=dye1.rgb;
		else if(pattern==1 && max(abs(p.x-.5),abs(p.y-.5))<.5) {
			float index=mod(floor(p.x*6.)+floor(p.y*6.),3.);
			c=index<1.?dye1.rgb:(index<2.?dye2.rgb:dye0.rgb);
			vec2 side=abs(fract(p*6.+.5)-.5);
			c*=.78+.22*smoothstep(.0,.045,min(side.x,side.y));
		} else if(pattern==2 && abs(local.z-.53)<.23) {
			c=dye2.rgb*(.96+.04*cos(121.*local.z));
		}
		float d=min(abs(local.z+.32),abs(abs(local.x)-.72));
		c*=.73+.27*smoothstep(.0,.006,d);
	} else {
		vec2 p=vec2(local.x/.26+.5,(local.y-.3575)/.205);
		float x=p.x+p.y*(.06*sin(2.1*TIME+9.*p.y)+.028*cos(2.8*TIME+p.x*8.));
		float fire=0.;
		for(int i=0;i<4;i++) {
			float h=.61+.21*sin(TIME*2.31+float(i)*2.14)+.067*cos(TIME+float(i)*3.);
			float d=abs(x-.17-.219*float(i))*(1.+1.8*p.y);
			fire=max(fire,1.-smoothstep(.46,1.18,d*4.1+p.y/h));
		}
		float hot=max(fire,1.-smoothstep(.06,.31,p.y));
		float edge=smoothstep(.0,.085,min(.5-abs(p.x-.5),.5-abs(p.y-.5)));
		EMISSION=mix(vec3(.016,.006,.001),vec3(.034,.008,.006)+vec3(1.24,.35,.055)*hot*hot+vec3(.28,.32,.07)*pow(hot,4.),edge);
		c=vec3(.053,.015,.006);
	}
	ALBEDO=OUTPUT_IS_SRGB ? pow(c,vec3(1./2.2)) : c;
}

#ifdef SWING
// The lamp sits directly over the crossbar. Model indirect illumination
// from its paper diffuser instead of a point-size filament on bare timber.
void light() {
	vec3 light = LIGHT_COLOR*ATTENUATION/PI;
	vec3 flux = min(light, vec3(1.18));
	DIFFUSE_LIGHT += flux*max(0.,dot(NORMAL,LIGHT));
}
#endif
