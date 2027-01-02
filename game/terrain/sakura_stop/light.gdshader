shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
uniform vec3 hue : source_color = vec3(1.);
uniform float power = 1.6; uniform float lit = 1.;
void fragment(){ ALBEDO = mix(vec3(.85),hue*power,lit); }
