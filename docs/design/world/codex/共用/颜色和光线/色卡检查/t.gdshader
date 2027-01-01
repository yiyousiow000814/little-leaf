shader_type spatial;
render_mode specular_disabled;
uniform vec3 c : source_color;
uniform vec3 up_=vec3(0.,1.,0.);
varying float u;
void vertex(){u=NORMAL.y;}
void fragment(){ALBEDO=c;ROUGHNESS=1.;SPECULAR=0.;AO=1.;}
void light(){float s=smoothstep(.02,.14,dot(NORMAL,LIGHT))*ATTENUATION;DIFFUSE_LIGHT+=s*LIGHT_COLOR/PI;}
