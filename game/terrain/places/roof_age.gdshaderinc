#ifndef ROOF_AGE
#define ROOF_AGE
// 屋顶的旧：每片瓦自己的深浅和冷暖，加上一片一片的褪色。数字从设计图量来。
// 只改颜色，不改形状。远处瓦缝看不清的时候，一片一片的褪色还在。
float ra_h(vec2 ra_p){vec3 q=fract(ra_p.xyx*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float ra_n(vec2 ra_p){vec2 i=floor(ra_p),f=fract(ra_p);f=f*f*(3.-2.*f);return mix(mix(ra_h(i),ra_h(i+vec2(1.,0.)),f.x),mix(ra_h(i+vec2(0.,1.)),ra_h(i+vec2(1.,1.)),f.x),f.y);}
// 瓦的种类：看底色就知道，不用另外给。红的是陶瓦，灰蓝的是石板，其他是木瓦和干草
// c 线性底色；w 世界坐标（米）；st 沿屋檐、沿坡往上（米）；id 第几片；near 1=看得清一片一片的瓦
vec3 roof_age(vec3 c,vec3 w,vec2 st,vec2 id,float near){
	float top=max(c.r,max(c.g,c.b)),red=clamp((c.r-c.b)/max(top,.001)*1.35-.25,0.,1.),blue=step(c.r,c.b);
	// 每间屋子旧的程度不一样：.7 到 1.2
	float old=.7+.5*ra_n(w.xz/19.+7.);
	// 每片瓦：深浅约 8%，冷暖约 3%，二十片里有一片特别深
	float a=ra_h(id+3.1),b=ra_h(id+17.7),d=ra_h(id+41.3);
	float g=(a+b+d-1.5)*2.,k=(ra_h(id+71.9)+ra_h(id+5.3)-1.)*2.4;
	c*=1.+near*(.062*g-.13*step(.955,ra_h(id+91.7)));
	c*=mix(vec3(1.),vec3(1.+.03*k,1.,1.-.03*k),near);
	// 晒久了，整面都淡一点
	c=mix(c,vec3(dot(c,vec3(.2126,.7152,.0722)))*vec3(1.08,.98,1.),.17*red*old);
	// 一片一片的褪色：横着长：大的三米，小的一米，边上一片瓦一片瓦地散开，所以不会像污渍
	vec2 e=st*vec2(.68,1.)+w.xz*.05,s=e+(vec2(a,b)-.5)*.95*near;
	float big=ra_n(s/2.3)*.58+ra_n(s/.9+11.)*.42,mid=ra_n(s/1.8+31.)*.6+ra_n(s/.8+5.)*.4;
	float cool=smoothstep(.40,.70,big)*old,warm=smoothstep(.50,.76,mid)*old*(1.-.7*smoothstep(.40,.70,big));
	float l=dot(c,vec3(.2126,.7152,.0722));
	vec3 pale=mix(c,vec3(l)*mix(vec3(1.05,1.03,.93),vec3(1.06,.98,1.02),max(red,blue)),mix(.50,.62,red))*mix(.86,.83,red);
	c=mix(c,pale,clamp(cool,0.,1.)*mix(.8,.62,red));
	c=mix(c,c*mix(mix(vec3(1.17,1.07,.84),vec3(1.05,1.03,.90),blue),vec3(1.15,1.02,.84),red),clamp(warm,0.,1.)*mix(.75,.5,red));
	return c;
}
// 平瓦：下边两个角是圆的，一行错开半片。size 一片露出来的宽和高（米），lip 圆角（0 = 方的石板、木瓦）
// 返回 x=缝和上一片的影子（0..1，乘进颜色），y=看得清多少，id=第几片
vec2 roof_tile(vec2 st,vec2 size,float lip,out vec2 id){
	float row=floor(st.y/size.y),x=st.x/size.x+.5*mod(row,2.);
	float wide=(ra_h(vec2(row,13.))-.5)*.22;x+=wide;
	id=vec2(floor(x),row);
	vec2 t=vec2(fract(x),fract(st.y/size.y));
	vec2 aa=max(fwidth(st),vec2(.0004));
	t.y+=(ra_h(id+23.)-.5)*.05;                              // 每片放得不完全齐
	vec2 d=vec2((.5-abs(t.x-.5))*size.x,t.y*size.y);
	float r=max(lip-d.x,0.),low=lip-sqrt(max(lip*lip-r*r,0.)); // 圆角露出下面那一片
	float y=d.y-low;
	float over=1.-smoothstep(-aa.y*.6,aa.y*.6+.002,y);          // 圆角外面：下一片，暗一点
	float under=exp(-max(y,0.)/.018)*(1.-over);                // 瓦的下沿
	float side=(1.-smoothstep(.001,.003+aa.x*.7,d.x));
	float near=1.-smoothstep(.28,.85,max(aa.x/size.x,aa.y/size.y));
	float dark=max(max(over*.36,side*.20),under*.09);
	return vec2(mix(.955,1.-dark,near),near);
}
#endif
