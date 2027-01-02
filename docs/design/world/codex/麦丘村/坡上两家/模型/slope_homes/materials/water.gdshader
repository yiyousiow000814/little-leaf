shader_type spatial;
render_mode unshaded,cull_back,depth_draw_never,shadows_disabled;
#include "res://house_11082/materials/anime_color.gdshaderinc"
// 池水：透明，越深越偏青；天的倒影是淡淡的、横着的软条；没有白线。深度写在 UV.x（米）
uniform sampler2D screen:hint_screen_texture,repeat_disable,filter_linear;
uniform sampler2D depth_tex:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 absorb=vec3(1.9,.62,.66);     // 每米吃掉多少红、绿、蓝
uniform vec3 deep=vec3(.16,.60,.56);      // #299a8f
uniform vec3 sky_low=vec3(.86,.93,.96);
uniform vec3 sky_high=vec3(.55,.74,.90);
varying vec3 wp;
float h2(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);}
float soft(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(h2(a),h2(a+vec2(1,0)),b.x),mix(h2(a+vec2(0,1)),h2(a+vec2(1)),b.x),b.y);}
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float behind(vec2 uv,mat4 inv,float z0){ // 水面后面的东西离水面多远（米，沿着镜头的方向）
	float d=texture(depth_tex,uv).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 p=inv*vec4(uv*2.-1.,d*2.-1.,1.);
#else
	vec4 p=inv*vec4(uv*2.-1.,d,1.);
#endif
	return max(0.,z0-p.z/p.w);
}
void fragment(){
	vec3 v=normalize(wp-CAMERA_POSITION_WORLD);
		vec2 drift=vec2(soft(wp.xz*3.+TIME*.10),soft(wp.zx*3.-TIME*.08))-.5;
	vec2 uv=SCREEN_UV+drift*.006*smoothstep(.02,.25,UV.x);
	float slant=length(VERTEX)/max(-VERTEX.z,.01);
	float path=behind(uv,INV_PROJECTION_MATRIX,VERTEX.z)*slant;
	if(path<=.0){uv=SCREEN_UV;path=behind(uv,INV_PROJECTION_MATRIX,VERTEX.z)*slant;}
	path=min(path*(1.+max(-v.y,.0))*.55,2.2);   // 光也要从水面走下来一次
	vec3 under=texture(screen,uv).rgb;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	under=hex_lin(under);
	vec3 d=hex_lin(deep)*(day_sky*.35+sun_k*.65);
#else
	vec3 d=before_tonemap(hex_lin(deep)*(day_sky*.35+sun_k*.65));
#endif
	vec3 k=exp(-absorb*path);
	vec3 c=under*k+d*(1.-exp(-1.5*path));
	// 倒影：沿着看过去的方向拉长，横向是软条
	vec2 f=normalize(INV_VIEW_MATRIX[2].xz+vec2(1e-4)),s=vec2(-f.y,f.x);
	vec2 q=vec2(dot(wp.xz,s)*.45,dot(wp.xz,f)*3.6+.25*sin(dot(wp.xz,s)*1.7+TIME*.25));
	float band=smoothstep(.56,.84,soft(q+TIME*.03)*.7+soft(q*2.1+7.)*.3);
	float fr=pow(1.-clamp(-v.y,0.,1.),3.);
	vec3 sk=hex_lin(mix(sky_low,sky_high,clamp(-v.y*1.3,0.,1.)))*day_sky;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	sk=before_tonemap(sk);
#endif
	// 细的亮光：短短的横条，慢慢闪
	vec2 g=vec2(dot(wp.xz,s)*2.2+TIME*.06,dot(wp.xz,f)*13.+1.2*sin(dot(wp.xz,s)*2.3));
	float glint=smoothstep(.80,.92,soft(g))*smoothstep(.45,.75,soft(wp.xz*.9+vec2(TIME*.05,3.)))*smoothstep(.05,.2,UV.x);
	band=max(band,glint*1.6);
	c=mix(c,sk,clamp((.06+.55*fr)*(.25+1.1*band),0.,.75)*smoothstep(-.005,.05,UV.x));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	c=lin_hex(c);
#endif
	ALBEDO=c;
}
