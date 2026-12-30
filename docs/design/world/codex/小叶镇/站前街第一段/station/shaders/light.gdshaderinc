#include "res://town/relative.gdshaderinc"
// 阴影里的光：天从上面照下来偏蓝，晒着太阳的路面从下面反上来偏暖
uniform vec3 sky_c=vec3(.60,.66,.86);
uniform vec3 ground_c=vec3(.72,.64,.59);
uniform float fill=.76;
vec3 shade_light(vec3 wn){
 float up=.5+.5*wn.y;
 return mix(ground_c,sky_c,smoothstep(.0,.85,up))*fill;
}
