shader_type spatial;
// The melt loop heats the driving surface. Mineral joints stay matte.
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
varying vec2 p;
#include "res://town/relative.gdshaderinc"
void vertex() {
	p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
	POSITION = relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	vec2 local=p-vec2(11480.,3000.);
	vec2 q=mat2(vec2(.974,-.2266),vec2(.2266,.974))*local*vec2(4.1,6.2);
	vec2 coverage=fwidth(q);
	float footprint=max(coverage.x,coverage.y);
	q.x+=.5*mod(floor(q.y),2.);
	vec2 cobble=floor(q);
	float close=1.-smoothstep(13.,50.,distance(p,CAMERA_POSITION_WORLD.xz));
	vec2 cut=abs(fract(q)-.5);
	float edge=max(cut.x,cut.y)+.015*min(cut.x,cut.y);
	// At grazing angles a whole paver falls within a single pixel.
	close*=1.-smoothstep(.095,.46,footprint);
	float blur=clamp(footprint*.45,.017,.115);
	float joint=smoothstep(.443-blur,.474+blur,edge)*close;
	float tone=fract(sin(dot(cobble,vec2(12.98,78.2)))*43758.5);
	float puddle=texture(grain,local/23.).r+.6*texture(grain,local/7.).r;
	float wet=smoothstep(.55,.96,puddle);
	vec3 a=COLOR.rgb*(.94+.19*(tone-.5)*close+.093*(puddle-.8));
	a*=1.-wet*.216;
	a*=1.-.30*joint-.043*(1.-close);
	ALBEDO=pow(max(a,vec3(.001)),vec3(2.13));
	ROUGHNESS=mix(.64,.386,wet)+.24*joint;
	SPECULAR=.33;
}
