shader_type spatial;
render_mode world_vertex_coords, cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "res://terrain/snowline.gdshaderinc"

// Same 6 m samples as the ground. Corrected road-cut pages are excluded by
// the survey, so the grass never needs to read the fine local displacement.
uniform sampler2D terrain : filter_linear, repeat_disable;
uniform vec2 grass_fade;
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
	if(all(lessThan(abs(foot.xz-vec2(10701.87,6877.8)),vec2(3.63,2.12))))detail=0.;
	VERTEX.y = grade + scale*local_height*detail - .09*(1.-detail);
	VERTEX.xz += .10*UV.x*detail*wave;
	pigment = pow(max(mix(COLOR.rgb,vec3(.77,.84,.8),frost*.78),vec3(.001)),vec3(2.2))*(1.+.08*length(wave)*UV.x);
}
void fragment(){
	NORMAL = normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);
	ALBEDO = pigment;
	ROUGHNESS = .91;
}
