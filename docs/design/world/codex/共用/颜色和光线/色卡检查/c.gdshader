shader_type spatial;
render_mode diffuse_lambert_wrap, specular_disabled;
uniform vec3 c : source_color;
uniform float toon=0.;
void fragment(){ALBEDO=c;ROUGHNESS=1.;SPECULAR=0.;}
