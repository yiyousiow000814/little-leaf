shader_type spatial;
// Ribbed blown glass: gold at the heart, sea green at the rim and lip.
render_mode cull_back, blend_mix, depth_draw_always, unshaded, shadows_disabled;
#include "res://terrain/petals/dusk.gdshaderinc"
 uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
uniform float ribs = 16.;
uniform vec4 buds[4]; // centre x, foot y, centre z, scale
varying vec3 o;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
     o = VERTEX; }
void fragment(){
	vec4 b = buds[0]; float d = 1e9;
	for(int i=0;i<4;i++){ float q = length(o.xz-buds[i].xz); if(q<d){ d = q; b = buds[i]; } }
	float h = clamp((o.y-b.y)/(.665*b.w),0.,1.);
	float a = atan(o.x-b.x,o.z-b.z);
	float f = 1.-clamp(dot(normalize(NORMAL),VIEW),0.,1.);
	float r = .5+.5*cos(a*ribs);
	vec3 gold = vec3(1.,.70,.30), pale = vec3(1.,.90,.66), sea = vec3(.10,.55,.52), deep = vec3(.02,.20,.24);
	float core = exp(-pow((h-.34)/.30,2.))*(1.-f*.85);
	vec3 c = mix(sea,gold,smoothstep(.12,.62,core));
	c = mix(c,pale*1.5,smoothstep(.55,1.,core));
	c = mix(c,deep,smoothstep(.55,1.,f)*.55);
	c *= .74+.42*r;
	// hand-blown: slow streaks in the wall, seeds of air, a bright edge on every rib
	float st = texture(fibre,vec2(a*.8,h*.5)).r; c *= .82+.34*st;
	float sd = texture(fibre,vec2(a*2.3,h*2.6)+.3).r; c += vec3(1.,.95,.8)*smoothstep(.80,.88,sd)*.45;
	c += vec3(.75,.9,1.)*pow(clamp(cos(a*ribs-.9),0.,1.),26.)*(.25+.35*h);
	c += vec3(.55,.95,.90)*smoothstep(.955,1.,h)*.8;
	c += vec3(.8,.95,1.)*pow(r,10.)*smoothstep(.3,.9,f)*.35;
	ALBEDO = mix(vec3(.35,.55,.58)*(.6+.4*r),c,lit);
	ALPHA = mix(.45,.93,max(lit*smoothstep(.05,.6,core),f*.9));
}
