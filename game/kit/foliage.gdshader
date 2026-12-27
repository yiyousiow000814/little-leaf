shader_type spatial;
render_mode cull_disabled, world_vertex_coords, diffuse_lambert_wrap, specular_disabled;

// UV.x is the maximum displacement in metres. Use the same world-space gust
// across instance boundaries, including rotated bundles on neighbouring rows.
uniform float wind : hint_range(0.0, 2.0) = 1.0;
varying vec3 pigment;
varying vec3 rest;

float stipple(vec2 p) {
	vec2 cell = floor(p);
	vec2 q = fract(p) - 0.5;
	vec3 a = fract(cell.xyx * vec3(0.113, 0.137, 0.079));
	a += dot(a, a.zyx + 13.79);
	float tint = fract((a.x + a.y) * a.z);
	q.y += q.x * (tint - 0.5);
	float leaf = abs(q.y * 1.4) + q.x * q.x * 1.34;
	return (1.0 - smoothstep(0.25, 0.48, leaf)) * (tint - 0.44);
}

void vertex() {
	rest = VERTEX;
	float phase = dot(VERTEX.xz, vec2(0.86, 0.51)) - TIME * 1.62;
	float gust = 0.69 + 0.31 * sin(0.23 * VERTEX.z - TIME * 0.74 + 0.11 * VERTEX.x);
	float swell = 0.31 + gust * (sin(phase) + 0.36 * sin(2.18 * phase + VERTEX.z * 0.42));
	float flutter = sin(VERTEX.y * 3.2 + VERTEX.z * 2.5 - TIME * 3.58);
	float sway = UV.x * wind;
	VERTEX.xz += sway * vec2(0.75 * swell + 0.13 * flutter, 0.42 * swell - 0.23 * flutter);
	VERTEX.y -= 0.112 * sway * swell * swell;
	pigment = OUTPUT_IS_SRGB ? COLOR.rgb : pow((COLOR.rgb + 0.055) / 1.055, vec3(2.4));
}

void fragment() {
	// Thin petals and leaves have artist-set, upward-biased normals on both sides.
	if (!FRONT_FACING) NORMAL = -NORMAL;
	vec3 color = pigment;
	// Keep dappled spots attached to the crown as it sways. Lower branches
	// and the trunk use a stretched grain. Skip both on thin field blades.
	if (UV.y < 0.75) {
		vec2 p = vec2(rest.x + 0.63 * rest.z, rest.y - 0.58 * rest.z);
		float detail = 1.0 - smoothstep(16.0, 38.0, length(VERTEX));
		if (UV.y > 0.25) {
			color *= 1.0 + detail * (0.32 * stipple(p * 4.2) + 0.21 * stipple(p.yx * 7.1));
		} else {
			color *= 1.0 + detail * 0.18 * stipple(p * vec2(27.0, 1.7));
		}
	}
	ALBEDO = color * 0.91;
	EMISSION = pigment * (0.045 + UV.y * 0.074);
	ROUGHNESS = 0.92;
}
