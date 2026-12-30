shader_type spatial;
render_mode cull_disabled,unshaded,depth_draw_never;
#include "res://town/relative.gdshaderinc"
uniform int kind=0;
varying float alpha;
void vertex(){
	vec3 seed=INSTANCE_CUSTOM.rgb;
	vec3 p=VERTEX;
	alpha=1.;
	if(kind==2){
		float angle=(.20+.09*seed.y)*TIME+TAU*seed.x;
		vec2 radial=vec2(cos(angle),sin(angle));
		p.y+=abs(p.x)*(.21*sin(TIME*14.+seed.y*18.)*smoothstep(-.1,.58,sin(angle*5.))-.06);
		p.xz=radial*p.x+vec2(radial.y,-radial.x)*p.z+radial*(14.+11.*seed.y);
		p.y+=6.*seed.z+sin(angle*3.)*1.9;
	}else{
		float t=fract(TIME*(kind==0?1.25:.29)+seed.z);
		float size=(kind==0?.15:.75+t*1.5)*(.64+.8*seed.y);
		p=mat3(INV_VIEW_MATRIX)*p*size;
		p.xz+=vec2(cos(seed.x*TAU),sin(seed.x*TAU))*seed.y*1.8;
		p.y+=kind==0?sin(PI*t)*(.26+.32*seed.x):t*2.65;
		if(kind==1)p.xz+=t*vec2(.9,.25);
		alpha=sin(t*PI);
	}
	POSITION=relative_clip(p,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	if(kind==2){
		ALBEDO=vec3(.025,.02,.025);
		ALPHA=1.;
	}else{
		float radius=length(UV-.5);
		float feather=1.-smoothstep(.06,kind==1?.49:.36,radius);
		ALBEDO=vec3(.89,.87,.76);
		ALPHA=alpha*feather*(kind==1?.105:.71);
	}
}
