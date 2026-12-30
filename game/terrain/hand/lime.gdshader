shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
uniform sampler2DArray courses : filter_linear_mipmap_anisotropic,repeat_enable;
uniform int detail;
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
	vec4 m=texture(courses,vec3(UV,float(min(k,5))));
	if(k==6)m=vec4(.5);
	float l=1.+(m.a-.5)*(k==0?.17:(k==1?.31:.12));
	float joint=k==1?.27:(k==0?.082:(k==2?.30:.02));
	l+=joint*min(0.,m.b-.46);
	vec3 b=n;
	if(detail>0)b-=(u*(m.r-.5)+v*(m.g-.5))*(k==0?.119:(k==1?.31:.14));
	float d=min(min(edge.x,edge.y),edge.z);
	float w=k==3?.01:(k==1?.05:(k==2?.03:.025));
	float k0=(1.-smoothstep(0.,w,d))*(1.-smoothstep(.005,.027,max(length(dFdx(point)),length(dFdy(point)))));
	if(detail>1) {
		vec3 r=cross(dFdy(point),n),s=cross(n,dFdx(point));
		vec3 g=(r*dFdx(d)+s*dFdy(d))*sign(dot(dFdx(point),r));
		if(length(g)>.000000001)b-=normalize(g)*k0*.83;
	}
	vec3 dye=pow(clamp(COLOR.rgb,vec3(.002),vec3(1.)),vec3(2.2))*l;
	dye*=mix(vec3(.71,.73,.81),vec3(1.),smoothstep(.0,.22,UV2.y));
	NORMAL=normalize(mat3(VIEW_MATRIX)*b);
	if(dot(NORMAL,VIEW)<0.)NORMAL=-NORMAL;
	ALBEDO=dye*vec3(.336,.335,.327);
	ROUGHNESS=.92;
	if(OUTPUT_IS_SRGB)ALBEDO=pow(ALBEDO,vec3(.4545));
}
