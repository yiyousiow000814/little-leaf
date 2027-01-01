shader_type spatial;
render_mode cull_disabled;
uniform bool station_survey = false;
varying vec3 world_pos;

#include "res://terrain/tunnels/light.gdshaderinc"
void vertex() {
    world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float grain(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

void fragment() {
    EMISSION=vec3(0.);
    vec3 tint = COLOR.rgb;
    if (tint.r > tint.b * 1.17) {
        vec2 world = world_pos.xz + world_pos.y * vec2(.83, .71);
        vec2 cell = world * mat2(vec2(11.3, 6.7), vec2(-5.2, 12.5));
        float visibility = 1.0 - smoothstep(.42, 1.4, length(fwidth(cell)));
        vec2 irregular = cell + vec2(sin(cell.y*1.8)*.22, cos(cell.x*1.7)*.19);
        tint *= 1.0 + (grain(floor(irregular))-.5)*.22*visibility;
        ROUGHNESS = .89;
    } else {
        ROUGHNESS = .41;
        METALLIC = .28;
        if (station_survey) {
            float join = 1. - COLOR.a;
            METALLIC *= 1. - join;
            ROUGHNESS = mix(.41, .62, join);
            EMISSION = tint * vec3(.19,.19,.21) * join;
        }
    }
    ALBEDO = tint;
    if (!FRONT_FACING) { NORMAL = -NORMAL; }
	float covered=illuminate(CAMERA_POSITION_WORLD,world_pos,tint*.62,ALBEDO,EMISSION);
	METALLIC*=1.-covered;
}
