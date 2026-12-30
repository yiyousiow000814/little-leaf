shader_type spatial;
#include "res://town/relative.gdshaderinc"
// 车厢里面。COLOR.r 灯照到多少，COLOR.g 角落的明暗，COLOR.b 每一件自己的深浅；UV2.x 离挂的地方多远
render_mode cull_disabled, specular_disabled, depth_draw_always;
global uniform float train_lamp;   // 0 关灯，1 全开
global uniform vec4 train_wind;    // xyz 风从哪边来，w 多大（米）
uniform vec4 base : source_color = vec4(1.0);
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_tex = false;
uniform int kind = 0;              // 0 普通 1 金属 2 布 3 绒 4 木 5 石和瓷 6 叶 7 灯 8 纱 9 书 10 编的篮子
uniform vec3 sky : source_color = vec3(0.80, 0.86, 0.95);
uniform vec3 ground : source_color = vec3(0.55, 0.50, 0.48);
uniform vec3 lamp : source_color = vec3(1.0, 0.72, 0.42);
uniform int axis = 0;              // 木纹的方向：0 沿 x，1 沿 y（高），2 沿 z
uniform float grain = 0.2;
uniform vec3 shade : source_color = vec3(0.67, 0.58, 0.68); // 角落的颜色，浅木车厢用亮一点的
uniform float fill = 0.62;         // 窗外天光有多亮
uniform float deep = 1.0;          // 游戏的调色会把浅色冲淡，这里先压深
uniform float sway = 0.0;          // 这一件会不会动
varying vec3 op; varying vec3 wn; varying vec3 wp;
float h(vec3 p){p=fract(p*0.3183+0.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x);vec3 f=fract(x);f=f*f*(3.0-2.0*f);
	return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
void vertex(){NORMAL=normalize(NORMAL+vec3(0.013,0.017,0.011)); // 同一个面上正反两个法线中间会变成零，那一点会发白
	
	if(sway>0.0){
		vec3 o=MODEL_MATRIX[3].xyz; float w=UV2.x*UV2.x*train_wind.w*sway;
		VERTEX+=(train_wind.xyz*(0.6+0.4*sin(TIME*1.3+o.x*2.1+UV2.x*2.0))+vec3(0.18*sin(TIME*1.9+o.x+VERTEX.x*3.0),0.0,0.0))*w;
	}
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);op=VERTEX; wn=MODEL_NORMAL_MATRIX*NORMAL; wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}
void fragment(){
	vec3 c=base.rgb; if(has_tex) c=texture(tex,UV).rgb*base.rgb;
	vec3 n=dot(NORMAL,NORMAL)>1e-6?normalize(NORMAL):VIEW; NORMAL=n;  // 有的点没有法线，会变成一个发亮的白点
	 float up=(INV_VIEW_MATRIX*vec4(n,0.0)).y*0.5+0.5; float ao=COLOR.g; float f=clamp(1.0-dot(n,VIEW),0.001,1.0);
	c=pow(max(c,vec3(0.0001)),vec3(kind==4?deep:mix(1.0,deep,0.4)));
	c*=mix(0.93,1.07,COLOR.b);
	if(kind==4){ // 木：顺着长的那一边的纹
		vec3 q=op*22.0; if(axis==0) q.x=op.x*1.5; else if(axis==1) q.y=op.y*1.5; else q.z=op.z*1.5; float g=n3(q);
		c*=mix(1.0-grain,1.0+grain,smoothstep(0.25,0.75,g));}
	if(kind==2||kind==3) c*=0.96+0.08*n3(op*90.0);
	if(kind==5) c*=0.90+0.20*n3(op*7.0);
	if(kind==9){ // 书：书脊圆圆的，上下两条线、一块写书名的地方；纸边一层一层
		c=mix(vec3(dot(c,vec3(0.3,0.5,0.2))),c,0.72)*mix(0.72,1.06,COLOR.b); c=mix(c,c*vec3(1.06,0.98,0.88),0.6);
		float v=1.0-UV.y; vec3 ink=dot(c,vec3(0.33))>0.42?c*0.42:mix(c,vec3(0.93,0.80,0.52),0.78);
		if(UV.x>4.5){c=vec3(0.86,0.79,0.66)*(0.80+0.16*step(0.5,fract(UV.x*0.8)));}
		else if(UV.x<1.5){
			float r=sin(clamp(UV.x,0.0,1.0)*3.14159); float band=step(0.10,v)*step(v,0.118)+step(0.135,v)*step(v,0.143)+step(0.875,v)*step(v,0.893);
			float t=step(0.55,v)*step(v,0.78); float word=step(0.24,UV.x)*step(UV.x,0.76)*step(0.42,fract(v*26.0+COLOR.b*3.0))*t*step(0.3,n3(vec3(floor(v*26.0)*3.7,COLOR.b*90.0,UV.x*4.0)));
			c=mix(c,ink,clamp(band*step(0.35,COLOR.b)+word*0.8,0.0,1.0)); c*=mix(0.58,1.05,pow(r,0.55)); c*=0.94+0.12*n3(op*vec3(160.0,160.0,160.0));}
		c*=mix(0.72,1.0,smoothstep(0.0,0.16,v));}
	if(kind==10){ // 藤编：一上一下
		vec2 q=vec2(op.x+op.z,op.y)*vec2(38.0,56.0); float o=mod(floor(q.y),2.0)*0.5; float w=abs(sin((q.x*0.5+o)*3.14159))*sqrt(abs(sin(q.y*3.14159))); c*=mix(0.50,1.12,smoothstep(0.05,0.75,w));}
	if(sway>0.0&&(kind==3||kind==8)){ // 布的折：侧过去的地方深，上面收紧，下面一道缝边
		float s=smoothstep(0.12,0.90,f); vec3 deepc=kind==8?vec3(0.70,0.66,0.72):vec3(0.50,0.42,0.52); c*=mix(vec3(1.0),deepc,s);
		c*=mix(0.78,1.0,smoothstep(0.0,0.05,UV2.x)); c*=1.0-0.20*(smoothstep(0.950,0.953,UV2.x)-smoothstep(0.957,0.960,UV2.x));
		c*=0.95+0.10*n3(vec3(UV.x*260.0,UV.y*22.0,0.0));}
	if(isnan(c.r+c.g+c.b)||isinf(c.r+c.g+c.b)) c=base.rgb;  // 偶尔有一点算不出来，会发白
	ALBEDO=c;
	// 暗的地方偏紫，不只是变黑
	vec3 amb=mix(ground,sky,up); amb*=mix(shade,vec3(1.0),smoothstep(0.0,0.8,ao));
	vec3 l=lamp*train_lamp*(COLOR.r*1.05);
	vec3 e=c*(amb*fill+l);
	if(kind==1){ vec3 r=reflect(-VIEW,n); float a=r.y*0.5+0.5; // 金属：画出来的反光，不靠环境
		float b=smoothstep(0.42,0.50,a)*(1.0-smoothstep(0.62,0.72,a)); vec3 mm=c*(0.30+0.55*smoothstep(0.15,0.95,a))+mix(c,vec3(1.0,0.95,0.85),0.6)*b*0.55; ALBEDO=c*0.4; e=mm*(amb*0.75+l*1.1+0.05);}
	if(kind==3) e+=c*pow(f,2.5)*1.6*(amb*0.5+l);
	if(kind==5) e+=(amb*0.16+l*0.18)*pow(f,3.0);
	if(kind==6) e+=c*0.18*sky;
	if(kind==7) e=mix(c*0.55*amb,mix(c,vec3(1.0,0.93,0.78),0.35)*1.15,train_lamp);
	EMISSION=clamp(e,vec3(0.0),vec3(3.0)); ALPHA=mix(0.74,0.96,smoothstep(0.1,0.8,f)); ALPHA=max(ALPHA,step(0.95,UV2.x)*0.94); ROUGHNESS=1.0;
}
void light(){
	float d=dot(NORMAL,LIGHT); d=d>0.06?smoothstep(0.06,0.22,min(d,1.0)):0.0; float a=ATTENUATION; a=a>0.0?min(a,1.0):0.0; // 算不出来的点当作没有照到
	if(d*a>0.0) DIFFUSE_LIGHT+=d*a*LIGHT_COLOR*0.16; }
