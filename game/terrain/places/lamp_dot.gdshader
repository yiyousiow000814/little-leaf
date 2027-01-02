shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;
uniform float evening = -1080.0;
uniform float horizon = 1450.0;
varying float gain;
varying vec3 tint;

void vertex() {
	tint = vec3(1., INSTANCE_CUSTOM.ba);
	vec3 centre = MODELVIEW_MATRIX[3].xyz;
	float d = length(centre);
	float turn = evening - (INSTANCE_CUSTOM.r - .5) * 12.;
	gain = smoothstep(-1074., 594., turn) * INSTANCE_CUSTOM.g * smoothstep(142.,150.,d);
	gain *= 1. - smoothstep(horizon * .42, horizon, d);
	// A speck at least one pixel across, restrained by aerial haze.
	vec2 corner = VERTEX.xy * max(1.38, 6. * abs(centre.z) / (VIEWPORT_SIZE.y * PROJECTION_MATRIX[1][1]));
	centre -= centre * (.31 / max(d,1.));
	POSITION = PROJECTION_MATRIX * vec4(centre + vec3(corner,0.),1.);
	if (gain <= 0.) POSITION = vec4(0.,0.,2.,1.);
}
void fragment() {
	vec2 offset = UV * 2. - 1.;
	float r = dot(offset,offset);
	ALBEDO = tint;
	ALPHA = gain * (.83 * exp(-r*8.) + .17 * exp(-r*3.));
}
