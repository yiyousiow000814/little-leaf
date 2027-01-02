#include "res://town/relative.gdshaderinc"
// 阴影里的光：天从上面照下来偏蓝，晒着太阳的路面从下面反上来偏暖
uniform vec3 sky_c=vec3(.60,.66,.86);
uniform vec3 ground_c=vec3(.72,.64,.59);
uniform float fill=.76;
// 这个时刻的天光、地面反光是下午两点的几倍，street.gd 照场景里的太阳和环境光算；evening 0 白天 1 天黑
uniform vec3 day_sky=vec3(1.);
uniform vec3 day_ground=vec3(1.);
uniform float evening=0.;
vec3 shade_light(vec3 wn){
 float up=.5+.5*wn.y;
 return mix(ground_c*day_ground,sky_c*day_sky,smoothstep(.0,.85,up))*fill;
}
