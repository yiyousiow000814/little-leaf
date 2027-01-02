shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
uniform float through=.35;
uniform bool edging=false;
varying vec3 wn;
#include "res://kit/breeze.gdshaderinc"
void vertex(){
	// Only awnings carry a positive bar height. The tensioned rows and
	// the separate flowers and backing meshes use their exact rest pose.
	if(edging && UV2.x>0.){
		// All vertices below the same point sample that point on the bar.
		float extension=(2.97-UV2.y)*(1.4/.52);
		vec3 anchor=(MODEL_MATRIX * vec4(VERTEX.x,UV2.y,extension,1.)).xyz;
		vec2 wind=breeze_cloth(anchor,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,.25);
		vec3 flow=breeze_local(wind,MODEL_MATRIX);
		// An along-bar gust only tugs at the hem. Crosswind billows it.
		vec2 drift=vec2(.22*flow.x,flow.z)*(.05*UV2.x*UV2.x);
		float drop=UV2.y-VERTEX.y;
		VERTEX.xz+=drift;
		VERTEX.y+=drop-sqrt(max(0.,drop*drop-dot(drift,drift)));
		NORMAL.y+=2.*dot(NORMAL.xz,drift)/max(.001,drop);
	}
	wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 vec3 n=normalize(wn);float ao=COLOR.a;
 vec3 c=COLOR.rgb*COLOR.rgb*mix(vec3(.62,.80,.98),vec3(1.),smoothstep(.0,.7,ao));   // 里层的叶子偏冷
 ALBEDO=c*.45;EMISSION=c*(shade_light(n)*mix(.30,1.12,ao)+through*.22*ao*vec3(1.,.95,.6)*day_ground);
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
 town_finish(c,ao,ALBEDO,EMISSION);
}
void light(){float n=dot(NORMAL,LIGHT);float l=smoothstep(-.1,.5,n)+through*smoothstep(0.,.8,-n);DIFFUSE_LIGHT+=l*ATTENUATION*LIGHT_COLOR/PI;}
