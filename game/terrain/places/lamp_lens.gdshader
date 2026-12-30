shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"

uniform vec4 tint : source_color = vec4(.565,.565,.575,1.);
uniform vec3 warm : source_color = vec3(1.,.78,.45);
uniform float evening = -1080.0;
varying float gain;
varying vec3 paint;

void vertex() {
	// Use the same projection and sRGB convention as the metal frame.
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
	paint = COLOR.rgb;
	if (!OUTPUT_IS_SRGB) {
		paint = mix(COLOR.rgb / 12.92, pow((COLOR.rgb + .055) / 1.055, vec3(2.4)), step(vec3(.04045), COLOR.rgb));
	}
	float d = distance(MODEL_MATRIX[3].xyz, CAMERA_POSITION_WORLD);
	float turn = evening - (INSTANCE_CUSTOM.r - .5) * 12.;
	gain = smoothstep(-1074., 594., turn) * INSTANCE_CUSTOM.g * (1. - smoothstep(142.,150.,d));
}

void fragment() {
	ALBEDO = paint * tint.rgb;
	ROUGHNESS = .84;
	EMISSION = warm * gain * 1.24;
}
