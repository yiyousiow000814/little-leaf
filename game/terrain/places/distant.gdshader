shader_type spatial;
render_mode cull_disabled, specular_disabled;

// At this scale the vertex paint is the original area's average tone.
// Break up long unlit elevations without a second geometric facade.
varying vec3 position;
varying vec3 facing;

void vertex() {
	position = VERTEX;
	facing = NORMAL;
}

void fragment() {
	// The atlas stores the same sRGB paint as the near shell.
	vec3 paint = COLOR.rgb;
	if (!OUTPUT_IS_SRGB) {
		paint = mix(paint / 12.92, pow((paint + .055) / 1.055, vec3(2.4)), step(vec3(.04045), paint));
	}
	float depth = distance(position, CAMERA_POSITION_WORLD);
	float side = 1.0 - smoothstep(.14, .47, abs(facing.y));
	vec2 along = normalize(vec2(facing.z, -facing.x) + vec2(.00001));
	vec2 uv = vec2(dot(position.xz, along) / 3.23, position.y / 3.19);
	vec2 edge = min(fwidth(uv), vec2(.24));
	vec2 pane = 1.0 - smoothstep(vec2(.185,.216) - edge,
		vec2(.185,.216) + edge, abs(fract(uv) - .5));
	float windows = side * pane.x * pane.y * (1.0 - smoothstep(410., 810., depth));
	paint = mix(paint, paint * vec3(.31, .37, .47), windows);
	// The environment already supplies the atmospheric scattering.
	ALBEDO = paint * vec3(.565, .565, .575);
	ROUGHNESS = .92;
}
