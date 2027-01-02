shader_type spatial;
render_mode world_vertex_coords, cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "res://terrain/snowline.gdshaderinc"

// Same 6 m samples as the ground. Corrected road-cut pages are excluded by
// the survey, so the grass never needs to read the fine local displacement.
uniform sampler2D terrain : filter_linear, repeat_disable;
uniform vec2 grass_fade;
global uniform vec4 dd_look;
global uniform vec3 dd_grass; // 只有樱花小镇不是 1
vec3 dd_meadow(vec3 c){return dd_grass==vec3(1.)?c:min(c*mix(vec3(1.),dd_grass,smoothstep(0.,.07,c.g-max(c.r,c.b))),vec3(.95));}
varying vec3 pigment;

#include "res://kit/breeze.gdshaderinc"
void vertex() {
	vec3 foot = MODEL_MATRIX[3].xyz;
	float local_height = (VERTEX.y-foot.y)/max(1.,length(MODEL_MATRIX[1].xyz));
	float radius = length(MODEL_MATRIX[0].xyz);
	float scale = clamp(radius*.29,.71,1.34);
	float grade = textureLod(terrain,VERTEX.xz / vec2(28008.,17604.),0.).r;
	vec2 wave = breeze_plant(vec3(VERTEX.x,grade,VERTEX.z),MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
	float detail = 1.-smoothstep(grass_fade.x,grass_fade.y,distance(CAMERA_POSITION_WORLD,foot));
	float clump = fract(sin(dot(foot.xz,vec2(.311,.721))+UV.y*13.)*1703.);
	float frost=thaw_influence(foot.xz)*thaw_cover(vec3(foot.x,grade,foot.z));
	detail *= smoothstep(.22,.49,clump)*(1.-smoothstep(.24,.90,frost));
	vec2 bay=foot.xz-vec2(7762.,5035.3);
	vec2 tea=vec2(dot(bay,vec2(-.813,-.5823)),dot(bay,vec2(.5823,-.813)));
	if((abs(tea.x)<5.58 && tea.y>-.1 && tea.y<2.28+.147*tea.x) ||
		all(lessThan(abs(bay+vec2(8.45,3.62)),vec2(2.33,3.28))))detail=0.;
	if(all(lessThan(abs(foot.xz-vec2(10701.87,6877.8)),vec2(3.63,2.12))))detail=0.;
	vec2 dock=foot.xz-vec2(10090.54,8643.53);
	vec2 pier=vec2(dot(dock,vec2(.1615,-.9869)),dot(dock,vec2(.9869,.1615)));
	if(pier.x> -5.34 && pier.x<5.45 && pier.y>-.02 && pier.y<2.4)detail*=smoothstep(.87,2.4,pier.y);
	vec2 lake=foot.xz-vec2(5898.,5868.);
	float shore=1.-smoothstep(24.,49.,length(lake));
	if(shore>0.){
		float row=length(lake-vec2(2.7,3.5));
		float yard=min(row,length(lake-vec2(3.,28.)));
		float cut=.29+.36*smoothstep(1.8,6.,yard)+.11*sin(lake.x*1.22+lake.y*.73);
		detail *= mix(1.,cut,shore);
	}
	VERTEX.y = grade + scale*local_height*detail - .09*(1.-detail);
	VERTEX.xz += .10*UV.x*detail*wave;
	pigment = pow(max(mix(COLOR.rgb,vec3(.77,.84,.8),frost*.78),vec3(.001)),vec3(2.2))*(1.+.08*length(wave)*UV.x);
	pigment=mix(pigment,pigment*vec3(.73,.71,.84)+vec3(.036,.029,.058),shore);
}
void fragment(){
	NORMAL = normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);
	ALBEDO = pigment;
	ROUGHNESS = .91;
	IRRADIANCE=vec4(0.,0.,0.,OUTPUT_IS_SRGB?dd_look.x:0.);
	if(dd_look.x>0. && OUTPUT_IS_SRGB){ // 影子里的草跟地面同一套，不会变黑
		vec3 c=dd_meadow(pow(max(pigment,vec3(0.)),vec3(1./2.2)));
		vec3 dark=pow(pow(c,vec3(2.2))*vec3(.50,.52,.80),vec3(1./2.2));
		EMISSION=dark*dd_look.x;ALBEDO=mix(ALBEDO,max(c-dark,vec3(0.)),dd_look.x);
	}
}
void light(){
	float day=OUTPUT_IS_SRGB?dd_look.x:0.;
	float wrap=max(0.,(dot(NORMAL,LIGHT)+ROUGHNESS)/((1.+ROUGHNESS)*(1.+ROUGHNESS))); // 原来的 diffuse_lambert_wrap
	DIFFUSE_LIGHT+=(1.-day)*wrap*ATTENUATION*LIGHT_COLOR/PI;
	if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=day*vec3(ATTENUATION)*min(1.,dot(LIGHT_COLOR,vec3(.42)));
}
