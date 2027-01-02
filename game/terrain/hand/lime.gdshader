shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://look/palette.gdshaderinc"
uniform sampler2DArray courses : filter_linear_mipmap_anisotropic,repeat_enable;
uniform int detail;
#define DD_SWITCH
#include "res://terrain/places/day.gdshaderinc"
varying vec3 grain;
varying vec3 edge;
varying vec3 face;
varying vec3 point;
void vertex(){
	point=VERTEX;
	edge=CUSTOM0.xyz;
	grain=CUSTOM1.xyz;
	face=NORMAL;
	POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
	int k=int(round(UV2.x));
	vec3 n=normalize(face);
	vec3 u=normalize(grain-dot(grain,n)*n+vec3(.00001));
	vec3 v=cross(n,u);
	vec4 m=texture(courses,vec3(UV,float(k==7?0:min(k,5))));
	if(k==6 || k>=8)m=vec4(.5);
	float l=1.+(m.a-.5)*(k==0?.17:(k==1?.31:.12));
	float joint=k==1?.27:(k==0?.082:(k==2?.30:.02));
	l+=joint*min(0.,m.b-.46);
	vec3 b=n;
	if(detail>0)b-=(u*(m.r-.5)+v*(m.g-.5))*(k==0?.119:(k==1?.31:.14));
	float d=min(min(edge.x,edge.y),edge.z);
	float w=k==3?.01:(k==1?.05:(k==2?.03:.025));
	if(k==7){
		w=.05;
		l+=.04*(m.a-.5);
		if(detail>0)b-=(u*(m.r-.5)+v*(m.g-.5))*.10;
	}
	if(k==11)w=.005;
	if(k>=8 && k<=10){
		bool tile=k==10;
		w=tile?.009:.03;
		vec2 width=tile?vec2(.26,.30):vec2(.60,.30);
		vec2 span=fwidth(UV);
		float near_weight=1.-smoothstep(.18,.78,max(span.x,span.y));
		vec2 f=fract(UV+vec2(.5*mod(floor(UV.y),2.),0.));
		vec2 margin=min(f,1.-f)*width;
		vec2 aa=max(.0006*vec2(1.),span*width*.51);
		vec2 face_w=smoothstep(vec2(.015)-aa,vec2(.015)+aa,margin);
		float joint_w=1.-face_w.x*face_w.y;
		float groove=(tile?.39:.29)*joint_w;
		if(tile)groove+=.11*pow(f.y,4.);
		l-=mix(tile?.12:.07,groove,near_weight);
		if(detail>0){
			vec2 facet=sign(f-.5)*(1.-smoothstep(vec2(.013),vec2(.032),margin));
			if(tile)facet.x+=.26*sin(f.x*6.28318);
			b+=(u*facet.x+v*facet.y)*.18*near_weight;
		}
	}
	if(k==12){
		// Dressed sandstone. Vary pitch either side of the nominal 60 cm,
		// keeping each shared mortar line in the same place on both blocks.
		vec2 footprint=fwidth(UV);
		float weight=1.-smoothstep(.15,.63,max(footprint.x,footprint.y));
		float course=floor(UV.y);
		float x=UV.x+.5*mod(course,2.);
		float t=floor(x+.5);
		float dx=x-t-.113*sin(2.41*t+course*1.53);
		float id=t+step(0.,dx);
		float rock=sin(3.91*id+course*2.37);
		float fy=fract(UV.y)-.5;
		vec2 dist=vec2(abs(dx)*.60,(.5-abs(fy))*.30);
		float chip=.0017*sin(UV.y*29.+UV.x*9.)+.0011*sin(UV.x*27.+UV.y*8.);
		dist+=vec2(chip,-chip);
		vec2 aa=max(vec2(.0009),footprint*vec2(.3,.15));
		vec2 top=smoothstep(vec2(.014)-aa,vec2(.014)+aa,dist);
		float grain_w=texture(courses,vec3(UV*vec2(.23,.115),0.)).a-.5;
		l=mix(.948,mix(.55,1.+.045*rock+.22*grain_w,top.x*top.y),weight);
		if(detail>0){
			vec2 slope=1.-smoothstep(vec2(.009),vec2(.039),dist);
			b+=weight*(u*sign(dx)*slope.x-v*sign(fy)*slope.y)*.23;
		}
		w=.03;
	}
	if(k==13)l=.65;
	float k0=(1.-smoothstep(0.,w,d))*(1.-smoothstep(.005,.027,max(length(dFdx(point)),length(dFdy(point)))));
	if(detail>1) {
		vec3 r=cross(dFdy(point),n),s=cross(n,dFdx(point));
		vec3 g=(r*dFdx(d)+s*dFdy(d))*sign(dot(dFdx(point),r));
		if(length(g)>.000000001)b-=normalize(g)*k0*.83;
	}
	vec3 dye=pow(clamp(COLOR.rgb,vec3(.002),vec3(1.)),vec3(2.2))*l;
	if(k!=9 && k!=12)dye*=mix(vec3(.71,.73,.81),vec3(1.),smoothstep(.0,.22,UV2.y));
	NORMAL=normalize(mat3(VIEW_MATRIX)*b);
	if(dot(NORMAL,VIEW)<0.)NORMAL=-NORMAL;
	ALBEDO=dye*vec3(.336,.335,.327);
	ROUGHNESS=.92;
	if(OUTPUT_IS_SRGB)ALBEDO=pow(ALBEDO,vec3(.4545));
	if(all(lessThan(abs(point.xz-vec2(7386.,8598.)),vec2(336.,312.))))ALBEDO=out_lin(hex_lin(COLOR.rgb)*l*(k==9 || k==12 ? vec3(1.) : mix(vec3(.71,.73,.81),vec3(1.),smoothstep(.0,.22,UV2.y))));
	DD_FINISH(hex_lin(COLOR.rgb)*l*(k==9||k==12?vec3(1.):mix(vec3(.71,.73,.81),vec3(1.),smoothstep(.0,.22,UV2.y))),n,1.,vec3(0.))
}
#ifdef DD_LIT
void light(){DD_LIGHT(dd_burley(NORMAL,LIGHT,VIEW,ROUGHNESS)*ATTENUATION*LIGHT_COLOR/PI)}
#endif
