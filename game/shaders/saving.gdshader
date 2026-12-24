shader_type canvas_item;
render_mode unshaded;

uniform sampler2D scene : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D frame : filter_linear, repeat_disable;
uniform float veil;

void fragment() {
	vec2 view = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 offset = (SCREEN_UV - vec2(0.5, 0.45)) * view;
	float r = clamp(length(offset) / (max(view.x, view.y) * 0.71), 0.0, 1.0);
	vec4 shade = mix(vec4(0.094, 0.243, 0.224, 0.75), vec4(0.067, 0.2, 0.208, 0.81), min(r / 0.52, 1.0));
	shade = mix(shade, vec4(0.024, 0.098, 0.149, 0.9), max((r - 0.52) / 0.48, 0.0));
	vec3 bg = textureLod(scene, SCREEN_UV, 3.0 * veil).rgb;
	bg = mix(bg, shade.rgb, veil * shade.a);

	// Keep the miniature round on phones and desktops. Upper half is premultiplied
	// colour, lower half coverage. Sample inside each half even at its boundary.
	vec2 size = vec2(1120.0, 880.0) * min(view.x / 900.0, view.y / 880.0);
	vec2 uv = clamp((SCREEN_UV - 0.5) * view / size + 0.5, vec2(0.001), vec2(0.999));
	uv.y *= 0.5;
	float a = texture(frame, uv + vec2(0.0, 0.5)).r;
	vec3 light = min(texture(frame, uv).rgb, vec3(a));
	COLOR = vec4(bg * (1.0 - a) + light, 1.0);
}
