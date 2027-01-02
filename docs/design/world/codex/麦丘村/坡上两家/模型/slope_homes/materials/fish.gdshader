shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 顶点颜色 = 材质本身的颜色（线性，色号表里的 #RRGGBB）；detail 只有很轻的深浅，平均值是 1
uniform sampler2D detail:filter_linear_mipmap_anisotropic,repeat_enable,hint_default_white;
uniform float detail_on=1.;
uniform float sun_on=1.;  // 0：窗后面的房间，不吃太阳
varying vec3 wn;varying float wy;
uniform float ground=0.;  // 院子地面的世界高度，脚本填
// 鱼：头朝 +X，身体从头到尾慢慢弯，越靠尾巴摆得越大。phase、beat、turn 由脚本每一帧填
uniform float len=.34;
uniform float phase=0.;
uniform float beat=1.;   // 游得快就摆得大；停下来只剩一点点
uniform float turn=0.;   // 转弯的时候身体跟着弯
void vertex(){
	float s=clamp(.5-VERTEX.x/len,0.,1.25);
	float amp=len*(.012+.125*s*s)*beat;
	float y=amp*sin(phase-s*4.4)-amp*.25*sin(phase)+turn*len*(s-.35)*(s-.35)*sign(s-.35);
	float dy=(len*.25*s*beat*sin(phase-s*4.4)-4.4*amp*cos(phase-s*4.4))/len;
	float side=max(0.,abs(VERTEX.z)-.092*len)*smoothstep(.16,.22,s)*(1.-smoothstep(.42,.5,s));  // 胸鳍慢慢划
	VERTEX.y+=side*(.35+.45*sin(phase*.5+1.));
	VERTEX.z+=y;
	NORMAL=normalize(vec3(NORMAL.x+dy*NORMAL.z,NORMAL.y,NORMAL.z));
	wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;wy=(MODEL_MATRIX*vec4(VERTEX,1.)).y;}
void fragment(){
	vec3 d=hex_lin(texture(detail,UV).rgb);
	vec3 a=COLOR.rgb*mix(vec3(1.),d,detail_on);
	vec3 n=normalize(wn);vec3 e,al;
	// 磨圆的棱边：朝天那条亮一点，朝地那条暗一点，近看才有厚度
	a*=1.+.11*smoothstep(.12,.5,n.y)*(1.-smoothstep(.8,.95,n.y))-.12*smoothstep(.12,.5,-n.y);
	// 手绘的渐变：墙脚暖，往上慢慢变成天光的颜色；朝上的面最亮，朝下的面压暗
	vec3 sh=mix(shade_low,shade_sky,smoothstep(.0,3.2,wy-ground)*(1.-max(-n.y,0.))*.85+.15);
	sh*=1.+.12*max(n.y,0.)-.22*max(-n.y,0.);
	anime(a,sh,e,al);
	EMISSION=e;ALBEDO=lamp_albedo(a);sun_over=over(al,a);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=sun_on*(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,0.);}
