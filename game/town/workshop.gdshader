shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
varying vec3 local;
void vertex(){
	local=VERTEX;
	if(UV.x>1.){
		float height=max(VERTEX.y-1.,0.);
		float flow=sin(TIME*3.8+UV.y*8.4)+.44*cos(TIME*6.3+UV.y*3.1);
		VERTEX.x+=height*(.19*flow+.12*sin(33.*height-4.7*TIME+UV.y));
		VERTEX.y+=height*.23*flow;
	}
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	NORMAL=faceforward(NORMAL,-VIEW,NORMAL);
	ALBEDO=COLOR.rgb;
	ROUGHNESS=.85;
	if(UV.x<0.){
		vec2 d=local.xz-vec2(UV.y,0.);
		float ripple=sin(49.*length(d+.016)-TIME*1.36);
		vec3 reflected=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,NORMAL);
		float edge=pow(1.-abs(dot(NORMAL,VIEW)),3.);
		float gleam=dot(reflected,normalize(vec3(.31,.51,-.75)))+.012*ripple;
		ALBEDO*=.71+.05*ripple;
		EMISSION=vec3(.68,.78,.97)*(.20*smoothstep(.937,.968,gleam)+.24*edge+.026);
		ROUGHNESS=.25;
	}else if(UV.x>1.){
		float y=local.y-1.021;
		float t=y/(.069+.129*(1.-abs((UV.y-5.5)*.044)*2.7)+.06*cos(15.*UV.y));
		vec3 flame=mix(vec3(1.,.49,.056),vec3(.79,.042,.004),smoothstep(.04,.87,t));
		ALBEDO=vec3(.0);
		EMISSION=flame*(2.36-1.85*t);
	}else if(UV.x>0.){
		float pulse=.9+.09*sin(3.8*TIME+UV.y)+.04*sin(7.41*TIME+UV.y*4.);
		EMISSION=COLOR.rgb*UV.x*pulse*1.6;
	}
}
