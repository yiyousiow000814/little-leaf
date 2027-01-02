shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,cull_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 叶子、花、草：两面都看得到，背光的一面也透一点
uniform float detail_on=1.;
varying vec3 wn;
// 荷叶浮着：每片跟着自己的中心（UV）慢慢漂一两厘米，轻轻转、轻轻起伏，花跟着叶子
void vertex(){
	vec2 c=UV;float q=c.x*3.1+c.y*5.3;vec2 r=VERTEX.xz-c;float a=.05*sin(TIME*.31+q);
	r=mat2(vec2(cos(a),sin(a)),vec2(-sin(a),cos(a)))*r;
	VERTEX.xz=c+r+vec2(sin(TIME*.43+q),cos(TIME*.36+q*1.7))*.012;
	VERTEX.y+=.0025*sin(TIME*1.1+q*2.)+dot(r,vec2(sin(TIME*.9+q),cos(TIME*.8+q)))*.02;
	wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;}
void fragment(){
	vec3 d=vec3(1.);
	vec3 a=COLOR.rgb*mix(vec3(1.),d,detail_on);
	vec3 n=normalize(wn);vec3 e,al;
	// 一团叶子：上面亮、偏黄，下面深、偏青
	float u=smoothstep(-.7,.9,n.y);
	a*=mix(vec3(.66,.80,.90),vec3(1.16,1.10,.92),u);
	anime(a,shade_sky*mix(.80,1.12,u),e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,1.);}
