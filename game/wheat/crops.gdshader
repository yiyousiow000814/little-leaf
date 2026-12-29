shader_type spatial;
render_mode world_vertex_coords, cull_disabled, diffuse_lambert_wrap, specular_disabled;
#include "res://terrain/snowline.gdshaderinc"

// Section 0 is wheat, 1 is foliage, 2 is the horizon, 3 mid-distance wheat, 4 meadow grass.
uniform int section = 0;
uniform float fade_scale = 1.;
uniform vec2 wind = vec2(0.85, 0.53);
uniform float rain = 0.0;
uniform float thunder_bend = 0.;
varying vec3 pigment;
varying float ripple;

void vertex() {
	vec2 pos = VERTEX.xz - vec2(7050.,8286.);
	float strength = min(1.9, length(wind));
	vec2 dir = wind / max(length(wind), 0.001);
	vec2 across = vec2(-dir.y,dir.x);
	float crosswind = dot(across,pos);
	float travel = dot(pos,dir);
	float phase = travel*0.79 + sin(crosswind*0.56 + TIME*0.67) - TIME*1.84;
	float gust = 0.70 + 0.30*sin(travel*0.18 + crosswind*0.29 - TIME*0.91);
	float wave = sin(phase) + 0.28*sin(1.76*phase + crosswind*0.44);
	float flutter = sin(crosswind*3.7 + VERTEX.y*2.5 - TIME*4.38);
	float push = strength*(0.38 + gust*wave);
	float flex = UV.x;
	if (thunder_bend>0. && section!=1) {
		float reach=section==4?.26:.60;
		float lean=reach*thunder_bend*(.89+.11*wave);
		VERTEX.xz+=dir*lean*clamp(flex/.19,0.,1.);
		push*=1.-.88*thunder_bend;
	}
	float dist = length(CAMERA_POSITION_WORLD - VERTEX) / fade_scale;
	if (section == 2) {
		VERTEX.y -= (1.0 - smoothstep(46.0, 59.0, dist)) * 1.27;
	} else if (section == 3) {
		VERTEX.y -= smoothstep(52.0, 61.0, dist) * 1.42;
	} else if (section == 4) {
		VERTEX.y -= smoothstep(29.0, 47.0, dist) * 0.72;
	}
	VERTEX.xz += flex * (dir*push + across*(0.13*flutter*strength + 0.12*push));
	VERTEX.y -= flex*(push*push*0.11 + rain*0.23);
	ripple = 1.0 + 0.071 * gust * wave * strength - 0.09*rain;
	vec3 tone=COLOR.rgb;
	if(section==1 && flex>.001)tone=thaw_foliage(tone,MODEL_MATRIX[3].xyz,normalize(NORMAL).y,UV.y-.5);
	pigment = OUTPUT_IS_SRGB ? tone : pow((tone+0.055)/1.055,vec3(2.4));
}

void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	float fleck = 1.0;
	if (section == 2) {
		// Serrated tips blend into individual stems as the viewer approaches.
		float strand = fract(sin(floor(UV.y*27.0)*71.31)*913.59);
		if (UV.x > 0.118 + 0.032*strand) discard;
		fleck = 0.87 + 0.24*strand;
	}
	float light = (section == 1 || section == 4) ? mix(1.0, ripple, min(1.0, UV.x*15.0)) : ripple;
	ALBEDO = pigment * light * fleck;
	ALBEDO *= 1.-.07*thunder_bend;
	if (section == 0 || section == 3) {
		// Occlusion at the bases of close-packed stems.
		ALBEDO *= mix(0.56, 1.0, smoothstep(0.01,0.12,UV.x));
	}
	ROUGHNESS = 0.96 - 0.27*rain;
}
