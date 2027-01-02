#include "res://town/relative.gdshaderinc"

uniform float evening = -1080.0;
uniform float manual_lit = -1.0;
varying float lit;

float brightness(vec4 state, vec3 pos, vec3 eye) {
    float tick = evening - (state.r - .5) * 12.;
    float value = manual_lit < 0. ? smoothstep(-1074.,594.,tick) : manual_lit;
    return value * state.g * (1. - smoothstep(142.,150.,distance(pos,eye)));
}
