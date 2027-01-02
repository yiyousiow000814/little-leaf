shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled, fog_disabled, ambient_light_disabled, specular_disabled;
varying vec3 lamp_day;
#include "res://terrain/worldlight.gdshaderinc"
#include "res://terrain/snowline.gdshaderinc"
#include "res://terrain/places/mai_sun.gdshaderinc"
varying float grass_zone;
uniform float reach = 60.;
global uniform vec4 dd_look;
global uniform vec3 dd_grass; // 只有樱花小镇不是 1
vec3 dd_meadow(vec3 c){return dd_grass==vec3(1.)?c:min(c*mix(vec3(1.),dd_grass,smoothstep(0.,.07,c.g-max(c.r,c.b))),vec3(.95));}
varying vec3 leaf_color;
varying float depth_m;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	depth_m = distance(root,CAMERA_POSITION_WORLD);
	grass_zone=UV.x<.5?mai_zone(root.xz):0.;
	// Successive seed prefixes (32, 12, 4.6 per m²). Thin the surplus
	// blades before the CPU changes cells, without an alpha/dither pass.
	float rank = INSTANCE_CUSTOM.a;
	float phase = fract(root.x*7.3 + root.z*3.1);
	float scale = reach/60.;
	float fade = rank > .375 ? 16.*scale : (rank > .14375 ? 36.*scale : reach);
	float keep = 1. - smoothstep(fade*.76,fade,depth_m+phase*3.);
	// Keep one snow weight for the entire stem, including its flower.
	float zone = thaw_influence(root.xz);
	float frost = zone>0. ? zone*thaw_cover(root) : 0.;
	keep *= 1.-smoothstep(.19+.17*phase,.72+.22*phase,frost);
	float widen = 1. + .45*smoothstep(10.,16.,depth_m/scale) + .75*smoothstep(26.,36.,depth_m/scale);
	VERTEX.xz *= widen;
	if(all(lessThan(abs(root.xz-vec2(14230.,8178.)),vec2(43.,15.))))keep=0.;
	vec2 bay=root.xz-vec2(7762.,5035.3);
	vec2 tea=vec2(dot(bay,vec2(-.813,-.5823)),dot(bay,vec2(.5823,-.813)));
	if((abs(tea.x)<5.58 && tea.y>-.1 && tea.y<2.28+.147*tea.x) ||
		all(lessThan(abs(bay+vec2(8.45,3.62)),vec2(2.33,3.28))))keep=0.;
	if(all(lessThan(abs(root.xz-vec2(10701.87,6877.8)),vec2(3.63,2.12))))keep=0.;
	vec2 dock=root.xz-vec2(10090.54,8643.53);
	vec2 pier=vec2(dot(dock,vec2(.1615,-.9869)),dot(dock,vec2(.9869,.1615)));
	if(pier.x> -5.34 && pier.x<5.45 && pier.y>-.02 && pier.y<2.4)keep*=smoothstep(.87,2.4,pier.y);
	vec2 lake=root.xz-vec2(5898.,5868.);
	float shore=1.-smoothstep(24.,49.,length(lake));
	if(shore>0.){
		float row=length(lake-vec2(2.7,3.5));
		float yard=min(row,length(lake-vec2(3.,28.)));
		float cut=.29+.36*smoothstep(1.8,6.,yard)+.11*sin(lake.x*1.22+lake.y*.73);
		keep *= mix(1.,cut,shore);
	}
	VERTEX *= keep;
	// Gusts travel across adjacent plants. Leave stems fixed at the root.
	vec2 bend = breeze_plant(root,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
	// The blades next to thresholds have been cut lower by the soil mask.
	float flex = min(.10, .39*length(MODEL_MATRIX[1].xyz));
	VERTEX += breeze_local(flex*bend*UV.y*UV.y*keep, MODEL_MATRIX);
	vec3 low = COLOR.rgb*vec3(.66,.78,.70);
	vec3 high = min(COLOR.rgb*vec3(1.13,1.10,1.0),vec3(1.));
	vec3 tint = UV.x>.5 ? INSTANCE_CUSTOM.rgb : mix(low,high,smoothstep(0.,1.,UV.y));
	if (UV.x>1.5) tint=vec3(.99,.72,.22);
	if(UV.x<.5)tint=dd_meadow(tint);
	tint = mix(tint,vec3(.76,.84,.79),frost*(.41+.43*UV.y));
	leaf_color = OUTPUT_IS_SRGB ? tint : mix(tint/12.92,pow((tint+.055)/1.055,vec3(2.4)),step(vec3(.04045),tint));
	leaf_color=mix(leaf_color,leaf_color*vec3(.73,.71,.84)+vec3(.036,.029,.058),shore);
}

void fragment() {
	lamp_day = OUTPUT_IS_SRGB?mix(leaf_color/12.92,pow((max(leaf_color,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),leaf_color)):leaf_color;
	vec3 c = world_air(leaf_color,depth_m);
	EMISSION = c*(1.-.62*sun_share);
	ALBEDO = c*(.62*sun_share);
	if(dd_look.x>0. && OUTPUT_IS_SRGB){ // 影子里的草跟地面同一套，不会变黑
		vec3 dark=mix(c,pow(pow(max(c,vec3(0.)),vec3(2.2))*vec3(.50,.52,.80),vec3(1./2.2)),sun_share);
		EMISSION=mix(EMISSION,dark,dd_look.x);ALBEDO=mix(ALBEDO,max(c-dark,vec3(0.)),dd_look.x);
	}
	if(grass_zone>0.){
		vec3 a,b;
		mai_pair(vec3(139.,173.,85.),vec3(87.,106.,61.),vec3(43.,84.,42.),mix(.82,1.085,UV.y),a,b);
		EMISSION=mix(EMISSION,b,grass_zone);
		ALBEDO=mix(ALBEDO,a,grass_zone);
	}
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += vec3(ATTENUATION)*(world_density<0. || grass_zone>.5?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));
	}
	else SPECULAR_LIGHT += lamp_day*LIGHT_COLOR*ATTENUATION*max(dot(NORMAL,LIGHT),0.)/PI;
}
