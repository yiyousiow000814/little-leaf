shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"

// Source paint, including the actual openings. No procedural facade grid.
varying vec3 paint;

void vertex() {
	paint = CUSTOM0.rgb;
	if (!OUTPUT_IS_SRGB) {
		paint = mix(paint / 12.92, pow((paint + .055) / 1.055, vec3(2.4)), step(vec3(.04045), paint));
	}
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

void fragment() {
	// The two-sided architecture contains mixed winding. Match the near shell.
	vec3 n = normalize(cross(dFdx(VERTEX), dFdy(VERTEX)));
	NORMAL = dot(n, VIEW) < 0. ? -n : n;
	ALBEDO = paint * vec3(.565, .565, .575);
	ROUGHNESS = .92;
}
