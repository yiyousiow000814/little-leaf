shader_type spatial;
render_mode ambient_light_disabled,specular_disabled;
#include "res://maiqiu_houses/materials/anime_color.gdshaderinc"
// 街上的石板、路缘、排水石：每一块自己的颜色在顶点颜色里（线性），这里只加很淡的手绘深浅。不用贴图
uniform float wet=0.;  // 下雨 1：石头颜色变深。天气系统来填
varying vec3 wn;varying vec3 wp;
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void fragment(){
	vec2 p=mod(wp.xz,1024.);
	float big=vn(p*.9)*.6+vn(p*2.3+7.)*.4;                       // 一大片一大片的深浅
	float brush=smoothstep(.52,.74,vn(p*vec2(3.1,7.)+vn(p*2.)*3.)); // 笔触
	float near=1.-smoothstep(9.,24.,length(wp-CAMERA_POSITION_WORLD));
	float dots=smoothstep(.80,.92,vn(p*26.))*near;                // 近看才有的小麻点
	vec3 a=COLOR.rgb*(.955+.09*big)*(1.+.035*brush-.055*dots)*mix(vec3(1.),vec3(.62,.64,.68),wet);
	vec3 n=normalize(wn);vec3 e,al;
	a*=1.+.10*smoothstep(.12,.5,n.y)*(1.-smoothstep(.8,.95,n.y));
	vec3 sh=mix(shade_low,shade_sky,.15);
	sh*=1.+.12*max(n.y,0.)-.22*max(-n.y,0.);
	anime(a,sh,e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.);}
