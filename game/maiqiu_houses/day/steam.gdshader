shader_type spatial;
// 烟囱的热气：一团一团圆圆的，朝上的边亮、底下淡紫灰，边缘软一点点
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled;
#include "颜色.gdshaderinc"
uniform vec3 top_hex=vec3(1.,.992,.965);
uniform vec3 low_hex=vec3(.843,.847,.890);
uniform vec3 day=vec3(1.);   // 天色，中午 1，晚上跟 set_light 的天光一起变暗
varying float seed;
void vertex(){
	seed=INSTANCE_CUSTOM.x/6.2831+float(INSTANCE_ID)*.37;
	mat4 b=mat4(normalize(INV_VIEW_MATRIX[0]),normalize(INV_VIEW_MATRIX[1]),normalize(INV_VIEW_MATRIX[2]),MODEL_MATRIX[3]);
	float s=length(MODEL_MATRIX[0].xyz);b[0]*=s;b[1]*=s;b[2]*=s;MODELVIEW_MATRIX=VIEW_MATRIX*b;
}
float puff(vec2 p,float k){
	float d=length(p)-.27;
	for(int i=0;i<5;i++){float a=6.2831*(float(i)/5.+k);d=min(d,length(p-vec2(cos(a),sin(a))*(.20+.05*sin(k*40.+float(i)*2.3)))-(.16+.045*sin(k*23.+float(i)*4.1)));}
	return d;
}
void fragment(){
	vec2 p=UV-.5;p.y=-p.y;float d=puff(p,seed);float a=smoothstep(.02,-.045,d);
	float l=smoothstep(-.20,.16,p.y-.10*sin(p.x*9.+seed*30.));
	ALBEDO=out_hex(mix(low_hex,top_hex,l)*day);ALPHA=a*COLOR.a;
}
