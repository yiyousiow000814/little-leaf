shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 hue : source_color = vec3(1.); uniform float power = 1.5;
varying float y; void vertex(){ y = VERTEX.y; }
void fragment(){ ALBEDO = hue*power*(.35+.65*smoothstep(.3,3.2,y)); }
