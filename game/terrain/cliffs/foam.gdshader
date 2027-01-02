shader_type spatial;
render_mode cull_disabled,depth_draw_never,blend_mix,unshaded,fog_disabled;
#include "res://terrain/worldlight.gdshaderinc"
varying vec2 plane;
varying float altitude;
void vertex(){
    plane=VERTEX.xz;
    altitude=VERTEX.y;
    VERTEX.y+=.013*sin(dot(plane,vec2(.61,.9))+TIME*1.71);
}
void fragment(){
    float n=sin(plane.x*.88+plane.y*.83+TIME*.34)+sin(plane.y*2.28+TIME*.71);
    float band=COLOR.r;
    float reach=.52+.1*sin(TIME*1.9+n*.37)+.063*n;
    float wave=band-reach;
    float wisp=.5+.28*sin(plane.y*4.35+TIME*1.06+n)+.21*sin(plane.x*7.55+TIME*1.6+n);
    float contour=1.-smoothstep(.01,.057,abs(wave+.03*wisp));
    float broken=smoothstep(.26,.69,wisp+.21*sin(n*2.+band*31.));
    float wash=1.-smoothstep(.19,reach+.16,band);
    vec3 surf=mix(vec3(.37,.71,.75),vec3(.86,.99,.95),clamp(contour+broken,0.,1.));
    ALPHA=COLOR.b*clamp(contour*(.14+.63*broken)+wash*(.34+.5*broken),0.,.87);
    if(COLOR.g<.5) {
        float progress=dot(plane+vec2(10.,14.),vec2(.74,.673));
        float run=progress+35.8-altitude;
        float t=TIME*(3.+smoothstep(0.,13.,run)*8.);
        float x=band+.016*sin(band*11.+run*.45-TIME*.72);
        float folds=.23*sin(21.*x+1.5*sin(x*19.+run*.22-TIME))+.14*sin(x*79.+run*.32-.19*t)+.11*sin(167.*x+.2*run-.12*t);
        float froth=smoothstep(.45,.83,.48+folds+.16*sin(run*1.1-t+11.*x)+.17*sin(run*2.7-t*2.35-13.*x));
        float rim=smoothstep(.24,.51,abs(x-.5));
        float base=1.-smoothstep(.0,3.4,altitude);
        float lip=1.-smoothstep(.4,2.2,abs(progress-4.4));
        float mixin=clamp(.27+folds*.65+.33*froth+.3*base+.2*lip+.14*rim,0.,1.);
        surf=mix(vec3(.21,.58,.61),vec3(.95,1.,1.),mixin);
        ALPHA=clamp((1.-smoothstep(.41,.5,abs(x-.5)))*(.84+.14*froth-.26*rim),0.,1.);
        ALPHA*=smoothstep(-6.8,-5.1,progress)*(1.-smoothstep(10.6,15.3+1.3*n,progress));
    }
    ALBEDO=world_air(OUTPUT_IS_SRGB?surf:pow(surf,vec3(2.2)),length(VERTEX));
}
