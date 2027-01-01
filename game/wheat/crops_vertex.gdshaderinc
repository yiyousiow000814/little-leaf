uniform int section = 0;
uniform bool world_field = false;
uniform float fade_scale = 1.;
uniform float rain = 0.0;
uniform float thunder_bend = 0.;
varying vec3 pigment;
varying float ripple;

void vertex() {
#ifdef MAI_STALKS
	patch_tone=sin(VERTEX.x*.46+VERTEX.z*.29)*cos(VERTEX.z*.38-VERTEX.x*.12);
#endif
	vec3 eye = MAIN_CAM_INV_VIEW_MATRIX[3].xyz;
	float dist = length(CAMERA_POSITION_WORLD - VERTEX) / fade_scale;
	float flex = UV.x;
	vec2 bend = breeze_plant(VERTEX, eye, section == 1 ? 1. : 2.);
	float amplitude = section == 1 ? flex : (section == 4 ? .10 : .25)*clamp(flex/.19,0.,1.);
	vec2 shift = amplitude * bend;
	if (thunder_bend>0. && section!=1 && length(leaf_breeze.xy)>.001) {
		// Sustained rain lays the grain over between crests, never the roots.
		float reach=section==4?.26:.60;
		float fade_m=1.-smoothstep(57.6,80.,distance(VERTEX,eye));
		vec2 held=normalize(leaf_breeze.xy)*(.81*fade_m)+.19*bend;
		shift=mix(shift,reach*held*clamp(flex/.19,0.,1.),thunder_bend);
	}
	if (section == 2) {
		if(world_field) VERTEX.y -= smoothstep(110.,134.,dist)*1.6;
		VERTEX.y -= (1.0 - smoothstep(46.0, 59.0, dist)) * 1.27;
	} else if (section == 3) {
		VERTEX.y -= smoothstep(52.0, 61.0, dist) * 1.42;
	} else if (section == 4) {
		VERTEX.y -= smoothstep(29.0, 47.0, dist) * 0.72;
	}
	VERTEX.xz += shift;
	VERTEX.y -= flex*(dot(bend,bend)*.11 + rain*.23);
	ripple = 1. + .13 * length(bend) - .09*rain;
	vec3 tone=COLOR.rgb;
	if(section==1 && flex>.001)tone=thaw_foliage(tone,MODEL_MATRIX[3].xyz,normalize(NORMAL).y,UV.y-.5);
	pigment = OUTPUT_IS_SRGB ? tone : pow((tone+0.055)/1.055,vec3(2.4));
}
