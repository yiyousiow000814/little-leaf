shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform sampler2D masks : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 stock : source_color;
uniform float strength;
uniform vec3 ink : source_color;
uniform bool printed=false;
uniform float evening;
uniform vec2 cells;
uniform int first;
uniform int second;
#include "res://town/relative.gdshaderinc"

void vertex() {
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

void fragment() {
	vec2 tile=UV*cells;
	int mark=int(floor(tile.y))%2==0?first:second;
	vec2 local=(fract(tile)-.5)*1.32+.5;
	vec2 origin=vec2(float(mark%8),float(mark/8));
	float print_ink=textureGrad(masks,(origin+clamp(local,.01,.99))/8.,dFdx(tile)*.165,dFdy(tile)*.165).a;
	float coverage=step(max(abs(local.x-.5),abs(local.y-.5)),.49)*smoothstep(.34,.62,print_ink);
	vec2 edge=min(UV,1.-UV);
	float rolloff=.76+.33*smoothstep(.0,.17,min(edge.x,edge.y));
	vec3 lamp=stock*rolloff*mix(.52,strength,evening);
	ALBEDO=mix(lamp,printed ? ink*rolloff*mix(.52,strength,evening) : stock*vec3(.024,.012,.01),coverage);
}
