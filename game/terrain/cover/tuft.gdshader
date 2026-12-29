shader_type spatial;
render_mode cull_disabled, fog_disabled, ambient_light_disabled, specular_disabled;
#include "res://terrain/worldlight.gdshaderinc"
#include "res://terrain/snowline.gdshaderinc"
uniform float reach = 60.;
varying vec3 leaf_color;
varying float depth_m;

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	depth_m = distance(root,CAMERA_POSITION_WORLD);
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
	VERTEX *= keep;
	// Gusts travel across adjacent plants. Leave stems fixed at the root.
	float breeze = sin(TIME*1.7+root.x*.31+root.z*.23)+.5*sin(TIME*3.1+root.x*.9);
	vec2 axis = MODEL_MATRIX[0].xz;
	vec2 dir = axis * inversesqrt(max(dot(axis,axis),.00001));
	VERTEX.xz += vec2(dir.x,-dir.y)*breeze*.055*UV.y*UV.y*VERTEX.y;
	vec3 low = COLOR.rgb*vec3(.66,.78,.70);
	vec3 high = min(COLOR.rgb*vec3(1.13,1.10,1.0),vec3(1.));
	vec3 tint = UV.x>.5 ? INSTANCE_CUSTOM.rgb : mix(low,high,smoothstep(0.,1.,UV.y));
	if (UV.x>1.5) tint=vec3(.99,.72,.22);
	tint = mix(tint,vec3(.76,.84,.79),frost*(.41+.43*UV.y));
	leaf_color = OUTPUT_IS_SRGB ? tint : mix(tint/12.92,pow((tint+.055)/1.055,vec3(2.4)),step(vec3(.04045),tint));
}

void fragment() {
	vec3 c = world_air(leaf_color,depth_m);
	EMISSION = c*.38;
	ALBEDO = c*.62;
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) {
		DIFFUSE_LIGHT += vec3(ATTENUATION)*(world_density<0.?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));
	}
}
