// 房子和院子共用：木头、软影、暗面的颜色
uniform float q_wood=0.;
float h2(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float soft(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*b*(b*(b*6.-15.)+10.);return mix(mix(h2(a),h2(a+vec2(1,0)),b.x),mix(h2(a+vec2(0,1)),h2(a+vec2(1)),b.x),b.y)-.5;}
// 写法照共用的 coat.gdshader。a 材质颜色；ao 烤好的软影（顶点颜色的 A）；wood 1=没刷漆的木头；at 这一件自己的坐标
void coat(inout vec3 a,out vec3 sh,vec3 n,vec3 at,float dist,float ao,float wood){
	if(wood>.01){ // 木头：大片的深浅慢慢变，冷暖也差一点，少一点红；不做旧
		float w1=soft(at.xz*vec2(.55)+at.y*vec2(.21,.33)),w2=soft(vec2(dot(at.xz,vec2(1.,.83))*2.4,at.y*.45)+11.);
		a=mix(a,vec3(dot(a,vec3(.3,.6,.1))),.03*q_wood*wood);a*=mix(vec3(1.),vec3(.965,1.005,.90),q_wood*wood);
		a*=vec3(1.)+q_wood*wood*(w1*vec3(.40,.42,.46)+w2*vec3(.34,.36,.30));
		a*=mix(vec3(1.),vec3(.90,.93,.98),q_wood*wood*(1.-smoothstep(.35,.9,ao)));
	}
	a*=mix(vec3(.80,.74,.70),vec3(1.),smoothstep(.15,.85,ao)); // 角落积的灰，晒到太阳也看得到
	sh=mix(shade_sky*vec3(1.05,1.02,1.12),shade_low,clamp(.18-n.y*.55,0.,.75));
	sh=mix(sh,shade_side*mix(vec3(.70,.78,.90),vec3(1.05),wood),q_side*(1.-smoothstep(.15,.75,n.y)*mix(1.,.2,wood)));
	sh*=1.+.12*max(n.y,0.)-.16*max(-n.y,0.);
	float foot=mix(ao,smoothstep(.45,.97,ao),q_eave);
	sh*=mix(vec3(.77,.75,.84),vec3(1.05),ao)*mix(vec3(1.),mix(vec3(.74,.75,.80),vec3(1.),foot),q_eave);
	a*=mix(vec3(1.),mix(vec3(.80,.77,.76),vec3(1.),foot),q_eave);
}
