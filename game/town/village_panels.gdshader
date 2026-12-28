shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform vec2 pitch;
uniform vec3 mortar;
uniform float joint;
varying vec3 p;
varying vec3 n;
void vertex() {
	p=VERTEX;
	n=NORMAL;
}
void fragment() {
	// Parallel cuts in the planes of the boards, stones or roof tiles.
	vec3 normal=normalize(n);
	vec3 tangent=abs(normal.y)>.995?vec3(1.,0.,0.):normalize(vec3(-normal.z,0.,normal.x));
	vec3 bitangent=cross(tangent,normal);
	vec2 uv=vec2(dot(tangent,p),dot(bitangent,p));
	vec2 tile=uv/pitch;
	vec2 radius=max(fwidth(uv),vec2(.0001));
	if(pitch.y<1.)tile.x+=mod(floor(tile.y),2.)*.5;
	vec2 margin=(.5-abs(fract(tile)-.5))*pitch;
	vec2 grout=1.-smoothstep(vec2(.5*joint)-radius*.54,vec2(.5*joint)+radius*.54,margin);
	grout*=1.-smoothstep(.04,.46,radius/pitch);
	float near=1.-smoothstep(16.,68.,length(VERTEX));
	float wash=texture(grain,uv/54.).r;
	float fleck=texture(grain,floor(tile)/36.).r;
	float grainline=texture(grain,uv*(pitch.y>1.?vec2(.46,.026):vec2(.048,.17))).r;
	vec3 c=COLOR.rgb*(.956+.085*wash+near*(.094*(fleck-.5)+.083*(grainline-.5)));
	c=mix(c,mortar,max(grout.x,grout.y));
	ALBEDO=pow(max(c,vec3(.001)),vec3(2.08));
	ROUGHNESS=.9;
}
void light() {
	float sun=dot(NORMAL,LIGHT);
	float lit=smoothstep(-.095,.082,sun);
	vec3 shade=mix(vec3(.31,.373,.56),vec3(1.),lit);
	DIFFUSE_LIGHT+=ALBEDO*LIGHT_COLOR*ATTENUATION*shade*(.095+.88*(.52+.48*max(0.,sun))*lit)/PI;
}
