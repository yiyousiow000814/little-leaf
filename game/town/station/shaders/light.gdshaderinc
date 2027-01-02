#include "res://town/relative.gdshaderinc"
#include "res://terrain/places/day.gdshaderinc"
global uniform float leaf_town;
global uniform vec4 mai_cycle;
// Station Street paint is linear. Scale the indirect and sun components
// separately so the new low-energy sun doesn't turn the street into dusk.
void town_finish(vec3 dye, float ao, inout vec3 base, inout vec3 glow){
#ifndef DD_OWN
 if(dd_look.x>0.){vec3 e,b;dd_anime(dye,mix(dd_shade_low,dd_shade_sky,.6)*mix(.72,1.,ao),e,b);base=mix(base,b,dd_look.x);glow=mix(glow,e,dd_look.x);}
#endif
 if(leaf_town>0.){
    vec3 rgb=1.055*pow(max(dye,vec3(0.)),vec3(1./2.4))-.055;
    vec3 day=clamp(rgb,vec3(0.),vec3(1.))*mix(.82,1.,clamp(ao,0.,1.));
    vec3 shade=day*vec3(.76,.78,.86);
    vec3 ambient=mix(shade,day*vec3(.34,.42,.59),mai_cycle.y);
    ambient=mix(ambient,max(ambient,clamp(glow,vec3(0.),vec3(1.))),mai_cycle.y);
    ambient*=mix(vec3(1.),vec3(1.,.88,.78),mai_cycle.z);
    vec3 sun=day*(1.-mai_cycle.y)*(1.-.78*mai_cycle.w);
    if(!OUTPUT_IS_SRGB){
        ambient=pow((ambient+.055)/1.055,vec3(2.4));
        sun=pow((sun+.055)/1.055,vec3(2.4));
    }
    // Keep the material's original local-light response at night.
    base=mix(base,sun*1.65,leaf_town*(1.-mai_cycle.y));
    glow=mix(glow,ambient,leaf_town);
 }
}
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
