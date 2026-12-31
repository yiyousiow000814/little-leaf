shader_type spatial;
render_mode cull_disabled, depth_draw_never, specular_disabled;
#include "res://town/relative.gdshaderinc"

varying vec3 local;
varying vec3 flat_normal;
void vertex(){
	vec3 d=VERTEX-vec3(9881.99,88.3,9859.27);
	local=vec3(dot(d.xz,vec2(.9394,-.3429)),dot(d.xz,vec2(-.3429,-.9394)),d.y);
	flat_normal=NORMAL;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

void fragment(){
	vec3 eye=mat3(INV_VIEW_MATRIX)*VIEW;
	vec3 n=normalize(flat_normal);
	// Smooth the 38 m shed only. Keep its vertical fanlights and
	// the separate staircase roofs on their own planes.
	if(local.z>=9.19 && abs(n.y)>.3){
		n=normalize(vec3(-.3429,0.,-.9394)*(local.y-29.05)+vec3(0.,local.z+6.35556,0.));
	}
	if(dot(n,eye)<0.)n=-n;
	NORMAL=mat3(VIEW_MATRIX)*n;
	float edge=pow(1.-clamp(dot(eye,n),0.,1.),3.);
	vec3 r=reflect(-eye,n);
	float u=abs(n.y)<.3?local.y:local.x;
	float v=abs(n.y)<.3?local.z:local.y;
	float t=(u*.63-v*.98+dot(r,vec3(3.,2.,1.)))*.123;
	float w=clamp(fwidth(t),.001,.12);
	float band=smoothstep(.14-w,.14+w,fract(t))*(1.-smoothstep(.215-w,.215+w,fract(t)));
	float cloud=smoothstep(.1,.92,r.y)*(.52+.16*sin(t*2.6)+.12*sin(t*5.6));
	ALBEDO=mix(vec3(.32,.56,.57),vec3(.84,.89,.79),cloud+.27*band);
	ALPHA=.125+.235*edge+.18*cloud+.091*band;
	ROUGHNESS=.32;
}
