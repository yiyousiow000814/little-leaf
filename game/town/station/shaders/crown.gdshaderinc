#include "res://kit/breeze.gdshaderinc"

// Three old street trees share 8.4 m stem meshes and independently rotated
// 25 x 50 percent leaf atlas sprites. Bend both meshes about the same trunk.
vec3 station_crown(vec3 local, mat4 model, vec3 eye, bool spray) {
	vec3 foot = model[3].xyz;
	float high = smoothstep(.0, 8.4, local.y);
	float fine = smoothstep(.14, 1.93, length(local.xz)) * smoothstep(.6,2.3,local.y);
	float storm = smoothstep(1., 2., length(leaf_breeze.xy));
	vec2 stem = breeze_plant(foot, eye, 0.);
	vec2 shift = stem * (.05 * storm * high * high + .10 * fine);
	if (spray && leaf_breeze.w > .5) {
		// Shorter waves ripple out to the sprays. Avoid deforming bark UVs.
		vec3 rest = (model * vec4(local,1.)).xyz;
		vec2 tip = breeze_plant(rest,eye,2.);
		shift += .1 * tip * (.4 + .6 * max(fine, high));
	}
	// The canopy above the shop eaves catches more air than low street branches.
	shift *= mix(.68, 1., smoothstep(1.9, 5.1, local.y));
	return local + breeze_local(shift, model);
}
