shader_type spatial;
render_mode cull_disabled, specular_disabled, depth_draw_always;
#include "res://town/relative.gdshaderinc"

uniform float daylight = 1.;
uniform vec3 horizon : source_color = vec3(.79,.86,.90);
uniform vec3 zenith : source_color = vec3(.34,.62,.78);
varying vec3 outward;
varying vec3 pos;

void vertex() {
	outward=mat3(MODEL_MATRIX)*NORMAL;
	pos=VERTEX;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	vec3 n=normalize(outward);
	vec3 eye=mat3(INV_VIEW_MATRIX)*VIEW;
	vec3 ray=reflect(-eye,n);
	float grazing=pow(max(0.,1.-abs(dot(eye,n))),4.);
	vec3 air=mix(horizon,zenith,smoothstep(.0,.48,ray.y));
	vec2 edge=min(UV,1.-UV);
	vec2 px=max(fwidth(UV),vec2(.003));
	vec2 recess=smoothstep(-px,vec2(.075)+px,edge);
	float lip=recess.x*recess.y*(1.-.28*smoothstep(.77,1.,UV.y));
	// Skylight ribbons displaced by the angle of reflection in the glass.
	vec3 tangent=abs(n.y)<.999?normalize(cross(vec3(0.,1.,0.),n)):vec3(1.,0.,0.);
	float x=dot(ray,tangent);
	float q=UV.x*.78+UV.y+x*.46-ray.y*.28+.31*sin(dot(pos,tangent)*.65+pos.y*.23);
	// Sunlit panes reflect broad clouds. Keep slender highlights secondary.
	float spread=1.-smoothstep(.17,.5,abs(q-.8));
	float width=max(fwidth(q),.009);
	float ribbon=1.-smoothstep(.10-width,.10+width,abs(q-.76));
	ribbon+=.76*(1.-smoothstep(.028-width,.028+width,abs(q-.96)));
	ribbon*=1.-smoothstep(.09,.32,width);
	float sky=smoothstep(-.1,.38,ray.y);
	vec3 room=COLOR.rgb*vec3(.4,.348,.382);
	vec3 reflection=mix(room,air,sky*.24+.085);
	ALBEDO=room*mix(.85,.29,daylight)*(.46+.54*lip);
	EMISSION=(reflection*(.27+.34*UV.y+.26*grazing+spread*.08)+ribbon*vec3(.069,.079,.087))*(.42+.58*lip)*daylight;
	ROUGHNESS=.24;
	ALPHA=mix(.67,.988,daylight)+.01*grazing;
}
