shader_type spatial;
// 车厢里面。COLOR.r 灯照到多少，COLOR.g 角落的明暗，COLOR.b 每一件自己的深浅；UV2.x 离挂的地方多远
render_mode ambient_light_disabled, cull_disabled;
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
uniform int car = 0;
uniform bool lacquer = false;
uniform bool nook = false;
uniform bool rib = false;
uniform bool lining = false;
uniform bool partition = false;
uniform vec4 read_lights[12];
uniform int read_count = 0;
uniform bool oak_door = false;
uniform bool lantern = false;
uniform float pile = 0.0;
uniform vec3 bounce = vec3(0.0);
uniform float fill = 0.62;         // 窗外天光有多亮
uniform float sway = 0.0;          // 这一件会不会动
varying vec3 op;
float h(vec3 p){p=fract(p*0.3183+0.1);p*=17.0;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x);vec3 f=fract(x);f=f*f*(3.0-2.0*f);
	return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z);}
// The old reflection depended only on screen Y, leaving vertical
// cylinders almost unlit. Work in local metres so the grain follows
// the fittings and the soft window reflections follow the carriage.
uniform int alloy = 0; // 1 satin brass, 2 antique brass, 3 copper, 4 steel
varying vec3 local_eye;
varying vec3 local_normal;

float brush_lines(float x) {
	float i=floor(x);
	float u=smoothstep(0.,1.,fract(x));
	return mix(h(vec3(i,7.,13.)),h(vec3(i+1.,7.,13.)),u)-.5;
}

vec3 satin(vec3 source, float occlusion, float lamp_weight, float lamps) {
	vec3 v=normalize(local_eye);
	vec3 n=normalize(local_normal);
	vec3 r=reflect(-v,n);
	float rim=pow(1.-min(1.,abs(dot(n,v))),3.);
	// Circumferential turning on shafts, lengthwise brushing on flat tops.
	// Filter both scales out before the strokes become subpixel.
	float top=smoothstep(.64,.96,abs(n.y));
	vec2 xy=vec2(op.y,op.z)*620.;
	vec2 footprint=fwidth(xy);
	vec2 gain=1.-smoothstep(vec2(.38),vec2(1.45),footprint);
	// Break up continuous lathe rings, without time-varying noise.
	float drift=dot(op.xz,vec2(7.5,11.2));
	float brush=mix(brush_lines(xy.x+drift)*gain.x,brush_lines(xy.y+op.x*8.)*gain.y,top);
	vec3 tint=source;
	if(alloy==1)tint=mix(source,vec3(.48,.337,.19),.82);
	if(alloy==2)tint=mix(source,vec3(.26,.16,.082),.79);
	if(alloy==3)tint=mix(source,vec3(.54,.25,.157),.73);
	if(alloy==4)tint=mix(source,vec3(.45,.48,.51),.79);
	float patina=alloy==2?.65:1.;
	float light_level=1.-smoothstep(.30,1.,lamps);
	float exposure=mix(.73,1.,light_level)*mix(.72,1.,occlusion);
	// Broad daylight through the sides, softer return from the ceiling
	// and the lamp row. Avoid hard reflected stripes on small hardware.
	float pane=pow(abs(r.z),6.)*(1.-smoothstep(.36,.98,abs(r.y-.18)));
	float overhead=smoothstep(-.1,.86,r.y);
	float softbox=pow(max(0.,dot(r,normalize(vec3(-.34,.72,.61)))),12.);
	float sconce=pow(max(0.,dot(r,normalize(vec3(.82,.44,-.37)))),9.);
	float window=mix(.24,.51,light_level)*pane;
	vec3 body=tint*(.18+.22*overhead+.14*lamp_weight*lamps);
	vec3 sheen=mix(tint,vec3(.90,.83,.73),.29);
	vec3 lit=body+patina*sheen*(window*vec3(.91,.97,1.07)+.19*rim);
	lit+=patina*mix(tint,vec3(.93,.73,.47),.42)*sconce*(.12+.25*lamps);
	lit+=patina*sheen*softbox*(alloy==4?.45:.19);
	if(alloy==4)lit*=vec3(.92,.97,1.03);
	return lit*exposure*(1.+.075*brush);
}

void vertex(){
	if(sway>0.0){
		vec3 o=MODEL_MATRIX[3].xyz; float w=UV2.x*UV2.x*train_wind.w*sway;
		VERTEX+=(train_wind.xyz*(0.6+0.4*sin(TIME*1.3+o.x*2.1+UV2.x*2.0))+vec3(0.18*sin(TIME*1.9+o.x+VERTEX.x*3.0),0.0,0.0))*w;
	}
	op=VERTEX;
	// Fit the *whole* ceiling under the shell with a continuous falloff.
	// A hard height cap used to merge the lining and both faces of the ribs.
	if(car>=6){
		float side=smoothstep(1.02,1.79,abs(op.z));
		VERTEX.y-=(.055+.33*side)*smoothstep(2.21,3.12,op.y);
	}
	local_normal=NORMAL;
	local_eye=transpose(mat3(MODELVIEW_MATRIX))*(-(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz);
}
// Only the internal gangways, in this standalone training scene.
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
	if(nook){
		// Avoid long, shelf-shaped AO smears across the reading nook.
		ao=mix(ao,.62,.88*smoothstep(.25,.8,op.y));
	}
	// Irregular vertex spacing on the alcove creates narrow interpolated
	// spikes. Keep the bake at joins, roll it off across the flat panel.
	float soffit=1.0;
	if(partition){
		float edge=min(op.z+.39,1.65-op.z);
		float field=smoothstep(.03,.31,edge)*smoothstep(.37,.59,op.y);
		ao=mix(ao,max(ao,.87),field);
		soffit=1.-.22*smoothstep(1.79,2.66,op.y);
	} float f=1.0-clamp(dot(n,VIEW),0.0,1.0);
	c*=mix(1.,mix(.93,1.07,COLOR.b),kind==4?.31:1.);
	// Soft contact under the actual alcove pots and tea service.
	if(car==7 && kind==4){
		vec2 q=op.xz;
		q.x-=4.29*round((q.x+.22)/4.29);
		if(abs(op.y-.46)<.003){
			c*=mix(.50,1.,smoothstep(.039,.105,distance(q,vec2(-.22,.13))));
		}
		if(abs(op.y-.695)<.003){
			q.x=op.x-4.29*round((op.x+1.945)/4.29);
			float kettle=smoothstep(.05,.132,distance(q,vec2(-1.945,.605)));
			float cup=smoothstep(.018,.061,min(distance(q,vec2(-1.685,.805)),distance(q,vec2(-2.305,.785))));
			float dish=smoothstep(.04,.104,distance(q,vec2(-2.04,.89)));
			c*=.56+.44*min(kettle,min(cup,dish));
		}
	}
	if(kind==4 && !rib){
		// Fine, low-contrast fibres, filtered before they become subpixel.
		vec3 q=axis==0 ? op.xyz : (axis==1 ? op.yxz : op.zxy);
		q*=vec3(.93,58.,58.);
		float fade=1.-smoothstep(.35,1.45,length(fwidth(q)));
		c*=1.+grain*fade*(2.*n3(q)-1.);
	}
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
	if(lacquer){
		// Keep the green lacquer and its inlaid brass pattern separate
		// from the warm, unpainted walnut door.
		float inlay=smoothstep(.05,.29,c.r);
		vec3 sheen=vec3(.020,.022,.016)+vec3(.078,.053,.021)*pow(COLOR.r,2.)*train_lamp;
		e=mix(c*vec3(.62,.87,.77)+sheen,c*vec3(1.12,.855,.56),inlay)
			*mix(.66,1.18,smoothstep(0.,1.,COLOR.r)*train_lamp+.3*ao);
		ALBEDO=c*.28;
	}
	if(car==5){
		e*=1.19;
		// Low, diffuse pile on the observation suite rug, below the ottomans.
		if(kind==3 && op.y<.024 && op.x>4.9 && op.x<7. && abs(op.z-.2)<1.){
			e+=vec3(.048,.075,.053)*(.57+.43*train_lamp)*smoothstep(.005,.019,op.y);
		}
	}
	if(car<=1 && kind!=7) e*=1.13;
	if(car>=3 && car<=5 && kind==3){
		// Velvet nap under a low reading lamp. Keep the original suite colourways.
		e+=c*vec3(.34,.17,.105)*train_lamp*pow(max(.0,up),2.);
	}
	if(car<6 && kind==3){
		// Velvet darkens gently down the folds, away from the reading lights.
		e*=mix(.69,.89,smoothstep(.05,.77,COLOR.r));
	}
	if(kind==1 && alloy==0){ vec3 r=reflect(-VIEW,n); float a=r.y*0.5+0.5; // 金属：画出来的反光，不靠环境
		float b=smoothstep(0.42,0.50,a)*(1.0-smoothstep(0.62,0.72,a)); vec3 mm=c*(0.30+0.55*smoothstep(0.15,0.95,a))+mix(c,vec3(1.0,0.95,0.85),0.6)*b*0.55; ALBEDO=c*0.4; e=mm*(amb*0.75+l*1.1+0.05);}
	if(kind==3) e+=c*pow(f,2.5)*1.12*(amb*0.5+l);
	if(kind==5) e+=(amb*0.16+l*0.18)*pow(f,3.0);
	if(kind==6||kind==8) e+=c*0.18*sky;
	if(kind==6 && car>=6 && sway>0.) e*=mix(vec3(.69,.79,.59),vec3(1.32,1.11,.89),ao);
	if(kind==7) e=mix(c*0.55*amb,mix(c,vec3(1.0,0.93,0.78),0.35)*1.15,train_lamp);
	if(car==6) {
		float value=max(e.r,max(e.g,e.b));
		e=max(vec3(0.),mix(vec3(value),e,1.15));
	}
	if(kind==7 && car<6){
		e*=vec3(1.,.834,.64);
	}
	if(lantern){
		e=vec3(1.,.54,.18)*(.79+.42*train_lamp)*(1.-.18*f);
		ALBEDO=c*.12;
	}
	if(car>=6){
		// Leave headroom for the actual moving sun between the mullions.
		float afternoon=1.-smoothstep(.26,.79,train_lamp);
		if(kind!=7 && kind!=1) e*=mix(1.,.76,afternoon);
		if(kind==4) e*=vec3(.944,.955,.969);
		float ceiling=smoothstep(2.28,2.65,op.y);
		if(lining){
			// Warm reflected light in the recess behind the ash ribs.
			e=mix(e,vec3(.324,.246,.123)*(.65+.26*train_lamp),ceiling);
			ALBEDO*=1.-ceiling*.92;
		}
		if(rib){
			vec3 normal=normalize(cross(dFdx(op),dFdy(op)));
			float face=smoothstep(.1,.94,abs(normal.x));
			float edge=smoothstep(.04,.89,COLOR.a);
			float level=mix(.99,.37+.33*edge,face)*mix(.81,1.08,smoothstep(-1.6,1.6,op.z));
			level*=.86+.14*smoothstep(.0,.43,1.69-abs(op.z));
			e=c*level*vec3(.94,.916,.825)*(.88+.26*train_lamp);
			ALBEDO=c*.10;
		}
	}
	// Ceiling bounce follows dusk, while actual bulbs and paper lamps stay lit.
	if(car>=7 && !rib && kind!=7 && kind!=1){
		// Pale sky return on linen, tatami and unfinished ash.
		float bounce_sky=dot(e,vec3(.2126,.7152,.0722));
		e=mix(e,vec3(bounce_sky)*vec3(.94,.991,1.06),kind==4?.136:.092);
	}
	if(kind!=7 && !lantern){
		if(car>=6) e*=mix(vec3(1.),vec3(.55,.47,.43),smoothstep(.30,.98,train_lamp));
		else e+=c*vec3(.14,.16,.18)*(1.-smoothstep(.25,.64,train_lamp));
	}
	if(alloy!=0){
		e=satin(c,ao,COLOR.r,train_lamp);
		ALBEDO=c*.11;
		ROUGHNESS=alloy==2?.56:.42;
	}else{
		ROUGHNESS=1.;
	}
	EMISSION=e;
}
void light(){
	float d=smoothstep(0.06,0.22,clamp(dot(NORMAL,LIGHT),0.0,1.0));
	// The climate rig also illuminates the terrain. Limit its contribution
	// inside to the reference sun, preserving shadow and day/night variation.
	vec3 key=LIGHT_COLOR;
	if(LIGHT_IS_DIRECTIONAL){
		float daylight=min(.9,max(key.r,max(key.g,key.b)));
		key=daylight*(car>=6 ? vec3(1.,.807,.535) : vec3(1.,.434,.216));
	}
	if(car<6) key*=vec3(.72,.81,.94);
	float strength=.24;
	if(car>=6 && LIGHT_IS_DIRECTIONAL) {
		strength=mix(.24,.83,smoothstep(.01,.6,max(LIGHT_COLOR.r,LIGHT_COLOR.g)));
		if(kind==7 || rib)strength*=.17;
		else if(kind==2 || kind==3 || kind==5)strength*=.84;
	}
	if(alloy!=0){
		// A broad, shadowed glint from the actual sun and carriage lights.
		vec3 half_dir=normalize(LIGHT+VIEW);
		float glint=pow(max(dot(NORMAL,half_dir),0.),alloy==2?15.:24.);
		SPECULAR_LIGHT+=glint*d*ATTENUATION*mix(key,vec3(dot(key,vec3(.21,.72,.07))),.40)*.19;
	}
	DIFFUSE_LIGHT+=d*ATTENUATION*key*strength;
}
