shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode world_vertex_coords, cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "res://terrain/snowline.gdshaderinc"

// Section 0 is wheat, 1 is foliage, 2 is the horizon, 3 mid-distance wheat, 4 meadow grass.
#include "res://wheat/crops_vertex.gdshaderinc"
void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	float fleck = 1.0;
	if (section == 2) {
		// Serrated tips blend into individual stems as the viewer approaches.
		float strand = fract(sin(floor(UV.y*27.0)*71.31)*913.59);
		if (UV.x > 0.118 + 0.032*strand) discard;
		fleck = 0.87 + 0.24*strand;
	}
	float light = (section == 1 || section == 4) ? mix(1.0, ripple, min(1.0, UV.x*15.0)) : ripple;
	ALBEDO = pigment * light * fleck;
	ALBEDO *= 1.-.07*thunder_bend;
	if (section == 0 || section == 3) {
		// Occlusion at the bases of close-packed stems.
		ALBEDO *= mix(0.56, 1.0, smoothstep(0.01,0.12,UV.x));
	}
	ROUGHNESS = 0.96 - 0.27*rain;
}
