// Surface of plain painted walls and streets, shared by every place.
// The vertex paint stays the colour. Two tiling layers from the station
// finish bank give plaster its trowel marks and asphalt its stones.
// r,g = slope, b = hollows, a = tone. life: -1 off (low quality), 0 tone only, 1 relief too.
uniform sampler2DArray life_maps : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int life = -1;

// p: metres in the world, n: world normal, paint: linear colour.
void surface_life(vec3 p, vec3 n, float far, inout vec3 paint, inout vec3 bent) {
	float fade = 1. - smoothstep(45., 110., far);
	if (life < 0 || fade <= 0.) return;
	bool ground = n.y > .86;
	bool side = abs(n.x) > abs(n.z);
	vec2 at = ground ? p.xz : (abs(n.y) > .7 ? p.xz : (side ? p.zy : p.xy));
	float peak = max(paint.r, max(paint.g, paint.b));
	float low = min(paint.r, min(paint.g, paint.b));
	// Asphalt is a dull grey. Painted lines, sand and lawns are not.
	float dull = 1. - smoothstep(.16, .34, (peak - low) / max(peak, .01));
	float grey = ground ? dull * smoothstep(.03, .07, peak) * (1. - smoothstep(.60, .74, peak)) : 0.;
	vec2 turn = mat2(vec2(.838, .546), vec2(-.546, .838)) * at;
	float broad = texture(life_maps, vec3(turn / 23.7, 0.)).a - .5;
	float middle = texture(life_maps, vec3(at.yx / 7.3 + .37, 0.)).a - .5;
	vec4 fine = texture(life_maps, vec3(at / (grey > .5 ? 2.9 : 2.6), grey > .5 ? 5. : 0.));
	float tone = broad * .20 + middle * .13;
	tone += (fine.a - .5) * .16;
	tone += min(0., fine.b - .5) * .05;
	// Stones of the wearing course, only near enough to be seen as stones.
	// The layer also holds clouds. Its own blur is taken away again.
	vec3 chip = vec3(turn / 1.1, 5.);
	float grit = texture(life_maps, chip).b - texture(life_maps, chip, 2.5).b;
	tone += grit * .75 * grey * (1. - smoothstep(5., 24., far));
	paint *= 1. + tone * fade;
	// Asphalt sits clearly below the pale pavement beside it.
	paint *= mix(vec3(1.), vec3(.64, .66, .70), grey * dull);
	// Weathered bitumen drifts a little between warm and cool.
	paint *= mix(vec3(1.), vec3(1. + broad * .10, 1., 1. - broad * .10), fade);
	if (life > 0) {
		float relief = mix(.22, .55, grey) * (1. - smoothstep(9., 26., far));
		vec2 slope = (fine.rg - .5) * relief;
		if (abs(n.y) > .7) bent -= vec3(slope.x, 0., slope.y);
		else if (side) bent -= vec3(0., slope.y, slope.x);
		else bent -= vec3(slope.x, slope.y, 0.);
	}
}
