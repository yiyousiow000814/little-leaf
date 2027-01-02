shader_type spatial;
// #740 b081c648 / glow2 for the two high/low street styles.
// Lit glass of the second group: 0 leaf, 1 lighthouse lens, 2 honeycomb, 3 milk-glass moon.
render_mode cull_disabled, unshaded, shadows_disabled;
#include "dusk.gdshaderinc"
uniform float power = 1.;
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
	vec3 n = normalize(NORMAL); float f = 1.-clamp(abs(dot(n,VIEW)),0.,1.); vec3 c;

		float x = abs(COLOR.g*2.-1.), v = COLOR.b; float g = exp(-pow(v/(.62*power*power),2.))*exp(-x*x*.8);
		float vein = abs(fract((v-x*.26)*8.)-.5)*2.; vein = smoothstep(.0,.16,1.-vein)*(1.-smoothstep(.5,1.,x)); // side veins run forward
		c = mix(vec3(.045,.15,.085),vec3(.26,.42,.16),smoothstep(.05,.45,g)); c = mix(c,vec3(.92,.76,.38),smoothstep(.42,.85,g)); c = mix(c,vec3(1.12,.98,.68),smoothstep(.82,1.,g));
		c *= .78+.40*texture(fibre,vec2(COLOR.g*.6,v*.9)).r; c = mix(c,c*vec3(.42,.50,.36),vein*.75); c += vec3(.35,.55,.75)*pow(f,3.)*.5;
	ALBEDO = mix(c*.35+vec3(.35),c*power,lit);
}
