shader_type spatial;
// 车厢里面。COLOR.r 灯照到多少，COLOR.g 角落的明暗，COLOR.b 每一件自己的深浅；UV2.x 离挂的地方多远
render_mode ambient_light_disabled, cull_disabled, specular_disabled;
global uniform float train_lamp;   // 0 关灯，1 全开
global uniform vec4 train_wind;    // xyz 风从哪边来，w 多大（米）
uniform vec4 base : source_color = vec4(1.0);
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform bool has_tex = false;
uniform int kind = 0;              // 0 普通 1 金属 2 布 3 绒 4 木 5 石和瓷 6 叶 7 灯 8 纱
uniform vec3 sky : source_color = vec3(0.80, 0.86, 0.95);
uniform vec3 ground : source_color = vec3(0.55, 0.50, 0.48);
uniform vec3 lamp : source_color = vec3(1.0, 0.72, 0.42);
uniform int axis = 0;              // 木纹的方向：0 沿 x，1 沿 y（高），2 沿 z
uniform float grain = 0.2;
uniform vec3 shade : source_color = vec3(0.67, 0.58, 0.68); // 角落的颜色，浅木车厢用亮一点的
uniform bool partition = false;
uniform vec4 read_lights[12];
uniform int read_count = 0;
uniform bool oak_door = false;
uniform bool lantern = false;
uniform float pile = 0.0;
uniform vec3 bounce = vec3(0.0);
uniform float fill = 0.62;         // 窗外天光有多亮
uniform float sway = 0.0;          // 这一件会不会动
varying vec3 op; varying vec3 wn; varying vec3 wp;
float h(vec3 p){p=fract(p*0.3183+0.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x);vec3 f=fract(x);f=f*f*(3.0-2.0*f);
	return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
void vertex(){
	if(sway>0.0){
		vec3 o=MODEL_MATRIX[3].xyz; float w=UV2.x*UV2.x*train_wind.w*sway;
		VERTEX+=(train_wind.xyz*(0.6+0.4*sin(TIME*1.3+o.x*2.1+UV2.x*2.0))+vec3(0.18*sin(TIME*1.9+o.x+VERTEX.x*3.0),0.0,0.0))*w;
	}
	op=VERTEX; wn=normalize(MODEL_NORMAL_MATRIX*NORMAL); wp=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
}
// Only the internal gangways, in this standalone training scene.
uniform int car = 0;
void fragment(){
    float x = op.x;
    float a = abs(x);
    bool end = x < 0.0 ? (car != 0 && car != 6) : (car != 5 && car != 9);
    if (end && op.y > 0.003 && op.y < 2.10) {
        if (a > (car < 6 || car == 7 ? 9.39 : 8.23) && abs(op.z) < 0.50) discard;
        if ((car == 3 || car == 4) && a > 7.92 && a < 8.47 && abs(op.z-1.03)<0.49) discard;
        if (car == 7 && a > 8.21 && a < 8.91 && abs(op.z+1.06)<0.40) discard;
    }
    if (car>=6 && end && a>8.44 && a<8.69 && op.z>0.48 && op.z<1.60 && op.y>.55 && op.y<2.2) discard;
	vec3 c=base.rgb; if(has_tex) c=texture(tex,UV).rgb*base.rgb;
	// Light scattered back from the warm weave, proportional to its pattern.
	c+=pile*c.r*vec3(.26,.68,.58);
	vec3 n=normalize(NORMAL); float up=(INV_VIEW_MATRIX*vec4(n,0.0)).y*0.5+0.5; float ao=COLOR.g;
	// Irregular vertex spacing on the alcove creates narrow interpolated
	// spikes. Keep the bake at joins, roll it off across the flat panel.
	float soffit=1.0;
	if(partition){
		float edge=min(op.z+.39,1.65-op.z);
		float field=smoothstep(.03,.31,edge)*smoothstep(.37,.59,op.y);
		ao=mix(ao,max(ao,.87),field);
		soffit=1.-.22*smoothstep(1.79,2.66,op.y);
	} float f=1.0-clamp(dot(n,VIEW),0.0,1.0);
	c*=mix(0.93,1.07,COLOR.b);
	if(kind==4){ // 木：顺着长的那一边的纹
		vec3 q=op*22.0; if(axis==0) q.x=op.x*1.5; else if(axis==1) q.y=op.y*1.5; else q.z=op.z*1.5; float g=n3(q);
		c*=mix(1.0-grain,1.0+grain,smoothstep(0.25,0.75,g));}
	if(kind==2||kind==3) c*=0.96+0.08*n3(op*90.0);
	if(kind==5) c*=0.90+0.20*n3(op*7.0);
	ALBEDO=c;
	// 暗的地方偏紫，不只是变黑
	vec3 amb=mix(ground,sky,up); amb*=mix(shade,vec3(1.0),smoothstep(0.0,0.8,ao));
	vec3 l=lamp*train_lamp*(COLOR.r*1.05);
	l+=bounce*train_lamp*mix(.54,1.,smoothstep(.0,.82,ao));
	vec3 e=c*(amb*fill+l)*soffit;
	if(car<6){
		// Diffuse return from the warm upper lights into the dark walnut.
		float incident=pow(clamp(COLOR.r,0.,1.),.6);
		vec3 return_light=(car==3 || car==4) ? vec3(.144,.086,.049) : vec3(.095,.058,.038);
		if(oak_door){
			// The flat timber has very sparse triangles in the light bake.
			// Retain creases and illuminate the door independently of their diagonal.
			incident=.36;
			ao=mix(.82,ao,.3);
			e=c*(amb*fill+bounce*train_lamp+lamp*train_lamp*.25);
		}
		float pool_light=0.;
		for(int i=0;i<read_count;i++){
			vec3 delta=op-read_lights[i].xyz;
			pool_light+=read_lights[i].w/(.11+dot(delta,delta))*max(0.,1.-dot(delta,delta));
		}
		e+=pool_light*train_lamp*(c+.06)*vec3(.65,.315,.11);
		e+=return_light*train_lamp*mix(.4,1.,ao)*(.42+incident);
		if(car==1 || car==2) e+=c*train_lamp*vec3(.24,.12,.065);
	}
	if(car==5) e*=1.19;
	if(kind==1){ vec3 r=reflect(-VIEW,n); float a=r.y*0.5+0.5; // 金属：画出来的反光，不靠环境
		float b=smoothstep(0.42,0.50,a)*(1.0-smoothstep(0.62,0.72,a)); vec3 mm=c*(0.30+0.55*smoothstep(0.15,0.95,a))+mix(c,vec3(1.0,0.95,0.85),0.6)*b*0.55; ALBEDO=c*0.4; e=mm*(amb*0.75+l*1.1+0.05);}
	if(kind==3) e+=c*pow(f,2.5)*1.6*(amb*0.5+l);
	if(kind==5) e+=(amb*0.16+l*0.18)*pow(f,3.0);
	if(kind==6||kind==8) e+=c*0.18*sky;
	if(kind==7) e=mix(c*0.55*amb,mix(c,vec3(1.0,0.93,0.78),0.35)*1.15,train_lamp);
	if(car==6) {
		float value=max(e.r,max(e.g,e.b));
		e=max(vec3(0.),mix(vec3(value),e,1.15));
	}
	if(lantern){
		e=vec3(1.,.54,.18)*(.79+.42*train_lamp)*(1.-.18*f);
		ALBEDO=c*.12;
	}
	EMISSION=e; ROUGHNESS=1.0;
}
void light(){
	float d=smoothstep(0.06,0.22,clamp(dot(NORMAL,LIGHT),0.0,1.0));
	// The climate rig also illuminates the terrain. Limit its contribution
	// inside to the reference sun, preserving shadow and day/night variation.
	vec3 key=LIGHT_COLOR;
	if(LIGHT_IS_DIRECTIONAL){
		float daylight=min(.9,max(key.r,max(key.g,key.b)));
		key=daylight*(car>=6 ? vec3(1.,.871,.687) : vec3(1.,.434,.216));
	}
	if(car<6) key*=vec3(.72,.81,.94);
	DIFFUSE_LIGHT+=d*ATTENUATION*key*.24;
}
