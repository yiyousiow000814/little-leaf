shader_type spatial;
render_mode ambient_light_disabled,specular_disabled,blend_mix,depth_draw_never,cull_disabled,shadows_disabled;
#include "res://maiqiu_houses/materials/anime_color.gdshaderinc"
uniform vec3 low=vec3(.83,.92,.97);
uniform vec3 high=vec3(.53,.72,.90);
varying vec3 wn;varying vec3 wp;
void vertex(){wn=(MODEL_MATRIX*vec4(NORMAL,0.)).xyz;wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
	vec3 v=normalize(wp-CAMERA_POSITION_WORLD);vec3 n=normalize(wn);n*=-sign(dot(n,v));vec3 r=reflect(v,n);
	float f=pow(1.-abs(dot(n,v)),3.);vec3 c=hex_lin(mix(low,high,smoothstep(.0,.6,r.y)));
	float streak=smoothstep(.0,.02,fract((wp.x+wp.z)*.9+wp.y*.75)-.62)*(1.-smoothstep(.16,.18,fract((wp.x+wp.z)*.9+wp.y*.75)-.62));
	vec3 x=before_tonemap(c*day_sky*.92);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	x=lin_hex(x);
#endif
	ALBEDO=vec3(0.);EMISSION=x;ALPHA=clamp(.16+.55*f+.14*streak,0.,.85);
}
