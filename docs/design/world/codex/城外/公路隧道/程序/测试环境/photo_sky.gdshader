shader_type sky;
// 设计图的天：上深下浅的蓝、斜斜的卷云、远处一堆堆有体积的积云，慢慢往一边飘；早晚只换颜色，不换贴图
uniform float exposure=.725;
uniform sampler2D cumulus:filter_linear_mipmap,repeat_enable;       // 积云.png：R 受光，G 云里的高低，B 远处有多淡，A 透明
uniform sampler2D cirrus:filter_linear_mipmap,repeat_enable;        // 卷云.png：可以平铺的噪点
uniform vec3 c0=vec3(.914,.953,.973);                // 地平线
uniform vec3 c1=vec3(.835,.910,.960);
uniform vec3 c2=vec3(.720,.870,.960);
uniform vec3 c3=vec3(.545,.785,.930);
uniform vec3 c4=vec3(.370,.640,.860);                // 抬头 25 度
uniform vec3 c5=vec3(.200,.460,.760);                // 头顶
uniform vec3 cloud_lit=vec3(1.,1.,1.);
uniform vec3 cloud_mid=vec3(.93,.955,.975);
uniform vec3 cloud_low=vec3(.765,.840,.915);
uniform vec3 fog=vec3(.894,.925,.918);
uniform float face_to=0.;                            // 积云全景的中间朝哪里（弧度），拍照的方向对准它
uniform float stars=0.;                             // 晚上的星，0 到 1
uniform float drift=1.;                              // 云飘多快

vec3 hex_lin(vec3 c){return pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4));}
vec3 before_tonemap(vec3 y){ // y：想在屏幕上看到的颜色（线性）
	y=min(y,vec3(.93))*0.781071;
	y=mat3(vec3(0.643038,0.059269,0.005962),vec3(0.311187,0.931436,0.063929),vec3(0.045775,0.009295,0.930118))*y;
	vec3 a=1.-.983729*y,b=.0245786-.432951*y,c=-.000090537-.238081*y;
	vec3 t=(-b+sqrt(max(b*b-4.*a*c,vec3(0.))))/(2.*a);
	t=mat3(vec3(1.764741,-0.147028,-0.036337),vec3(-0.675778,1.160252,-0.162436),vec3(-0.088963,-0.013224,1.198773))*t;
	return max(t,vec3(0.))/(1.8*exposure);
}


float h3(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
void sky(){
	vec3 d=EYEDIR;float e=d.y/max(length(d.xz),.05),t=max(e,0.)/.464;
	vec3 c=mix(c0,c1,smoothstep(0.,.12,t));c=mix(c,c2,smoothstep(.10,.38,t));c=mix(c,c3,smoothstep(.34,.72,t));c=mix(c,c4,smoothstep(.66,1.05,t));c=mix(c,c5,smoothstep(1.,3.4,t));
	if(stars>0.){
		vec3 g=d*95.,i=floor(g);float r=h3(i);          // 一格最多一颗，大小和亮度不同，慢慢闪
		float q=step(.972,r)*(.35+.65*h3(i+7.))*smoothstep(.34,.06,length(g-i-.5-.25*(vec3(h3(i+1.),h3(i+2.),h3(i+3.))-.5)));
		c=mix(c,vec3(.93,.95,1.),q*stars*smoothstep(.03,.3,d.y)*(.8+.2*sin(TIME*1.3+r*900.)));
	}
	float az=atan(d.x,d.z)-face_to;az=-(az-TAU*floor(az/TAU+.5)); // 往右是正
	float x=(abs(az)>2.?sign(az)*(4.-abs(az)):az)*.667+.5,y=.55*.5625-min(e,2.)*.667;
	vec2 q=vec2(x*.33-y*.1,y*1.7+x*.25)*vec2(1.2,1.3)+vec2(TIME*.00035*drift,0.);
	float n=(textureLod(cirrus,q,0.).r-.5)*6.;
	c=mix(c,mix(vec3(1.),mix(c,cloud_lit,.62),step(.001,stars)),smoothstep(.2,2.4,n)*smoothstep(.25,.6,t)*(1.-smoothstep(2.5,5.,t))*.62);
	vec2 u=vec2(az/TAU+.5+TIME*.00003*drift,1.-e/.7493);
	if(e<.74){
		vec4 k=textureLod(cumulus,u,0.);
		vec3 m=mix(mix(cloud_low,cloud_mid,smoothstep(.2,.62,k.g)),cloud_lit,smoothstep(.25,.85,k.r));
		c=mix(c,mix(m,fog,k.b*.8),k.a*smoothstep(-.01,.02,e));
	}
	COLOR=1.055*pow(max(before_tonemap(hex_lin(c)),vec3(0.)),vec3(1./2.4))-.055;
}
