shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"

// Outside glazing only. Preserve the tint from the survey and let the
// reflected horizon move with the eye, even without reflection probes.
uniform float daylight = 1.;
uniform vec3 horizon : source_color = vec3(.79,.86,.90);
uniform vec3 zenith : source_color = vec3(.34,.62,.78);

void vertex() {
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment() {
	vec3 ray=mat3(INV_VIEW_MATRIX)*reflect(-VIEW,NORMAL);
	float grazing=pow(1.-clamp(abs(dot(VIEW,NORMAL)),0.,1.),4.);
	vec3 air=mix(horizon,zenith,smoothstep(.02,.58,ray.y));
	vec3 pane=COLOR.rgb;
	float open_sky=smoothstep(-.10,.19,ray.y);
	vec3 reflection=mix(pane*vec3(.22,.29,.38),air,open_sky);
	ALBEDO=pane*mix(.72,.31,daylight);
	EMISSION=reflection*(.055+.38*daylight)*(.71+.6*grazing);
	ROUGHNESS=.24;
	ALPHA=mix(.64,.81,daylight)+.10*grazing;
}
