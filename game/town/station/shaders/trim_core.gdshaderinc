render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
// 全街共用：颜色在顶点上，木纹和石面来自两张小贴图。UV 单位是米，x 顺着木料
uniform sampler2D wood:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 lp;
#include "res://kit/breeze.gdshaderinc"
uniform ivec4 pendant=ivec4(0);
uniform float hook_x=0.;
#ifdef FOLD_EDGES
uniform sampler2D collapse:filter_nearest,repeat_disable;
uniform float fold = 0.;
#endif
void vertex(){
#ifdef FOLD_EDGES
    vec4 shift=texelFetch(collapse,ivec2(VERTEX_ID & 1023,VERTEX_ID >> 10),0);
    vec3 target=(floor(VERTEX*4096.+.5)+floor(shift.rgb*255.+.5)-128.)/4096.;
    VERTEX=mix(VERTEX,target,fold*shift.a);
#endif
	lp=VERTEX;
	if((VERTEX_ID>=pendant.x && VERTEX_ID<pendant.y) ||
			(VERTEX_ID>=pendant.z && VERTEX_ID<pendant.w)){
		// One rigid rotation for both lower links, trim, board and reliefs.
		// The hinge line goes through both iron loops along local Z.
		vec3 pin=vec3(hook_x,3.60,.465);
		vec3 anchor=(MODEL_MATRIX*vec4(pin,1.)).xyz;
		vec2 wind=breeze_cloth(anchor,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,.5);
		float crosswind=breeze_local(wind,MODEL_MATRIX).x;
		float tilt=radians(6.)*clamp(crosswind,-1.,1.);
		float c=cos(tilt),s=sin(tilt);
		mat2 turn=mat2(vec2(c,s),vec2(-s,c));
		VERTEX.xy+=turn*(VERTEX.xy-pin.xy)-(VERTEX.xy-pin.xy);
		NORMAL.xy=turn*NORMAL.xy;
	}
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 float kd=UV2.x,cr=UV2.y,ao=COLOR.a;
 float px=length(fwidth(VERTEX))*.7;cr=mix(cr,max(cr,.72),smoothstep(.0025,.010,px)); // 远了，细缝里的暗线收掉，不会断成一点一点
 float bd=step(1.28,kd),bw=max(kd-1.3,.05),bi=floor(UV.y/bw),be=abs(UV.y-bw*floor(UV.y/bw+.5)),fw=max(fwidth(UV.y),.0004);
 float bh=fract(sin(bi*12.9898)*437.58);float gr=bd*clamp((.0032+fw*.5-be)/fw,0.,1.)*min(1.,.0064/fw);float ch=bd*(1.-smoothstep(.003,.010,be))*(1.-smoothstep(.004,.012,fw));kd=mix(kd,1.,bd);float w=smoothstep(.45,.55,kd),s=smoothstep(.05,.15,kd)*(1.-w);
 vec4 a=texture(wood,(UV+bd*vec2(bh*7.,bh*1.7))*vec2(.5,2.)),b=texture(rock,UV*.9);
 vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);vec2 ux=dFdx(UV),uy=dFdy(UV);vec3 T=dx*uy.y-dy*ux.y,Bi=-dx*uy.x+dy*ux.x;float dt=ux.x*uy.y-ux.y*uy.x;float q=dt<0.?-1.:1.;
 T=normalize(T*q+1e-9);Bi=normalize(Bi*q+1e-9);
 vec2 nn=(a.rg-.5)*.55*w*min(kd,1.)+(b.rg-.5)*2.*s*mix(.24,.09,step(.35,kd));nn.y+=ch*.45*sign(UV.y-bw*floor(UV.y/bw+.5));
 vec3 N0=normalize(NORMAL);vec3 n=normalize(N0+T*nn.x+Bi*nn.y);
 // 倒边的地方法线转得快：磨亮一点
 float cv=length(fwidth(N0))/max(1e-5,length(fwidth(VERTEX)));float edge=smoothstep(18.,70.,cv)*(1.-smoothstep(5.,11.,length(VERTEX)))*smoothstep(.45,.85,cr);
 float lum=1.+(a.b-.5)*.36*w*min(kd,1.1)+(b.b-.5)*.24*s*(1.-.5*step(.35,kd))+edge*.26;
 vec3 c=COLOR.rgb*COLOR.rgb*lum*(1.+bd*(bh-.5)*.09)*(1.-.62*gr)*mix(vec3(.46,.35,.31),vec3(1.),smoothstep(.05,.85,cr));
 vec3 wn=(INV_VIEW_MATRIX*vec4(n,0.)).xyz;
 ALBEDO=c*.36;float f=pow(1.-clamp(dot(n,VIEW),0.,1.),4.);
 EMISSION=c*shade_light(wn)*mix(.46,1.,ao)+sky_c*day_sky*f*.05*ao;
 NORMAL=n;ROUGHNESS=1.;
 town_finish(c,ao,ALBEDO,EMISSION);
}
void light(){float n=dot(NORMAL,LIGHT);float l=smoothstep(-.05,.45,n);DIFFUSE_LIGHT+=l*ATTENUATION*LIGHT_COLOR/PI;}
