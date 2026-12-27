shader_type spatial;
render_mode unshaded, cull_disabled;
// Use the approved studio pass at its authored angle. Blend to the
// mesh palette off-axis, where the original bake has no depth information.
uniform sampler2D front_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D dial_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform vec4 front_rect;
uniform vec4 dial_rect;
uniform float rest_height;
uniform bool body;
uniform bool skillet;
varying vec3 local_p;
varying float alignment;
void vertex() {
	local_p=VERTEX;
	alignment=smoothstep(0.965,1.0,dot(INV_VIEW_MATRIX[2].xyz,vec3(.61237244,.5,.61237244)));
}
void fragment() {
	vec3 p=local_p;
	vec2 a=vec2((p.x-p.z)*0.70710678,(p.x+p.z)*0.35355339-(p.y+rest_height)*0.8660254);
	vec4 tex=texture(front_tex,(a-front_rect.xy)/front_rect.zw);
	if(body && p.z>24.){
		vec4 dial=texture(dial_tex,(a-dial_rect.xy)/dial_rect.zw);
		tex=mix(tex,dial,dial.a);
	}
	float amount=skillet && length(p.xz)>17.8 ? 0.0 : tex.a;
	ALBEDO=mix(COLOR.rgb,tex.rgb,amount*alignment);
}
