shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec4 sources[40];
uniform vec4 tints[40];
uniform int count;
uniform float wet;
uniform float evening;
uniform bool diffuse;
uniform vec4 area=vec4(25054.,10580.,44.,6.6);
uniform sampler2D wash : repeat_disable, filter_linear;
varying vec3 world;
#include "res://town/relative.gdshaderinc"
void vertex() {
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec2 extent=abs(world.xz-area.xy);
	if(extent.x>area.z || extent.y>area.w)discard;
	vec3 face=cross(dFdx(world),dFdy(world));
	if(abs(face.y)<.70*length(face))discard;
	float a=texture(grain,world.xz/4.7).r-.5;
	float b=texture(grain,world.zx/7.1).r;
	float pool=smoothstep(.30,.72,texture(grain,world.xz/61.).r*.75+.25*b);
	vec3 v=normalize(world-CAMERA_POSITION_WORLD);
	vec3 r=vec3(v.x+a*.03,-v.y,v.z+(b-.5)*.03);
	float inv=1./max(dot(r.xz,r.xz),.0001);
	vec3 light=vec3(0.);
	int active_sources=wet>.001?count:0;
	for(int i=0;i<active_sources;i++) {
		vec3 delta=sources[i].xyz-world;
		float distanceAlong=dot(delta.xz,r.xz)*inv;
		if(distanceAlong<0. || delta.y<=0.)continue;
		vec2 lateral=delta.xz-r.xz*distanceAlong;
		float rise=delta.y-r.y*distanceAlong;
		float radius=sources[i].w*(1.2-.4*pool)+.018*distanceAlong;
		float blur=dot(lateral,lateral)/(radius*radius)+rise*rise/9.;
		light+=tints[i].rgb*tints[i].a*exp(-blur);
	}
	float fresnel=.42+.4*pow(max(0.,1.-abs(v.y)),3.);
	float edge=(1.-smoothstep(area.z-5.,area.z,extent.x))*(1.-smoothstep(area.w-2.1,area.w,extent.y));
	vec3 bounce=diffuse?texture(wash,(world.xz-vec2(25010.,10573.25))/vec2(88.,13.5)).rgb*0.047:vec3(0.);
	ALBEDO=bounce*evening*edge+light/(1.+.55*max(max(light.r,light.g),light.b))*fresnel*mix(.55,1.,pool)*1.25*wet*evening*edge;
}
