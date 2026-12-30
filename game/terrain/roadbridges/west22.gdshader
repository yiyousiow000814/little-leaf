shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
varying vec3 site;
varying vec3 axis;
void vertex(){
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
	site=VERTEX-vec3(3490.,24.,10481.);
	axis=NORMAL;
}
void fragment(){
	vec3 n=normalize(axis);
	vec3 pigment=COLOR.rgb;
	if(abs(n.y)<.23 && COLOR.r>.58 && COLOR.r<.69){
		// Half-bonded stone courses. Only the vertical ashlar takes joints.
		vec2 uv=vec2(abs(n.x)>abs(n.z)?site.z:site.x,site.y)/vec2(1.16,.47);
		vec2 filter_width=max(fwidth(uv),vec2(.001));
		uv.x+=mod(floor(uv.y),2.)*.5;
		vec2 block=floor(uv);
		vec2 edge=abs(fract(uv)-.5);
		vec2 inside=1.-smoothstep(vec2(.482,.469)-filter_width*.5,vec2(.492,.486)+filter_width*.5,edge);
		float stone=fract(52.982*fract(dot(block,vec2(.06711,.005838))));
		float fade=1.-smoothstep(.09,.52,max(filter_width.x,filter_width.y));
		pigment*=1.+fade*((stone-.5)*.095-.16*(1.-inside.x*inside.y));
	}
	NORMAL=FRONT_FACING?NORMAL:-NORMAL;
	ALBEDO=pow(pigment,vec3(2.2));
	ROUGHNESS=.92;
}
