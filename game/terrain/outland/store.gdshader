shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 anchor;
uniform float radius;
varying vec3 local;
varying vec3 albedo;
varying flat int layer;

float pick(vec2 p) {
    vec3 v=fract(p.xyx*vec3(.1031,.103,.0973));
    v+=dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}
float noise2(vec2 p) {
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
    vec2 i=floor(p);
    return mix(mix(pick(i),pick(i+vec2(1.,0.)),f.x),
               mix(pick(i+vec2(0.,1.)),pick(i+1.),f.x),f.y)-.5;
}
#include "res://town/relative.gdshaderinc"

void vertex() {
    local=VERTEX-anchor;
    albedo=pow(COLOR.rgb,vec3(2.2));
    layer=int(round(COLOR.a*255.));
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
    vec2 ring=local.xz;
    float h=local.y;
    float arc=atan(ring.x,ring.y)/6.2831853+.5;
    float footprint=max(length(dFdx(local)),length(dFdy(local)));
    vec2 p=ring+vec2(.63,-1.2)*h;
    float grain=.5*(noise2(p*27.)+noise2((ring-h)*21.))*(1.-smoothstep(.012,.05,footprint));
    float wash=.5*(noise2(p*1.76)+noise2((ring-h)*2.04));
    vec3 c=albedo*(.94+.16*wash+.085*grain);
    ROUGHNESS=.89;
    if (layer==0 && h>3.239) {
        // Worn lime cap. Rain darkens the lip and follows the meridians
        // below the crown. Keep plaster continuous over the curved dome.
        float rise=h-3.24;
        float course=sin(rise*23.+2.9*wash+1.7*noise2(p*5.));
        float lip=1.-smoothstep(.045,.315,rise+.065*wash);
        float trace=noise2((ring/max(.001,length(ring)))*17.+wash*.37);
        c*=1.+.195*wash+.049*course*(1.-smoothstep(.046,.18,footprint));
        c*=mix(vec3(1.),vec3(.78,.65,.51),lip*(.66+trace));
        c*=1.+.18*trace*(1.-smoothstep(.21,1.6,rise));
    } else if (layer==3) {
        // Limewash, with a warm reflected light below the wood hoop.
        c*=mix(vec3(.57,.39,.26),vec3(1.),smoothstep(.14,.64,h+.086*wash));
        c*=.99-.26*smoothstep(2.75,3.18,h)-.11*(1.-smoothstep(.015,.145,abs(h-2.568)));
        c*=mix(vec3(.94,.84,.72),vec3(1.),smoothstep(.42,.56,h+.091*wash));
        EMISSION=c*vec3(.056,.041,.028);
    } else if (layer==1 || layer==2) {
        bool wood=layer==1;
        float repeat=round(6.2831853*radius/(wood?.23:.53));
        vec2 uv=vec2(arc*repeat,h/.244);
        if (!wood)uv.x+=.5*mod(floor(uv.y),2.);
        vec2 f=.5-abs(fract(uv)-.5);
        float gap=wood?f.x:min(f.x,f.y);
        float fade=1.-smoothstep(.052,.178,footprint);
        float bevel=smoothstep(.004,.025+footprint*1.6,gap);
        float tone=wood?pick(vec2(floor(uv.x),0.)):pick(floor(uv));
        c*=1.+fade*(.115*(tone-.5)-.21*(1.-bevel));
        if (wood) c*=1.+.139*noise2(ring*vec2(24.,32.)+h*.4)*fade;
        c*=1.-.16*(1.-smoothstep(0.,.68,h));
    } else if (layer==4) {
        c*=.9+.21*noise2(ring*1.9+vec2(1.,-.36)*h*57.)*(1.-smoothstep(.013,.051,footprint));
    } else if (layer==5) {
        float course=floor((h-3.24)*4.);
        float phase=arc*round(6.2831853*radius/.21)+course*.36;
        c*=1.+(.063*cos(phase*6.2831853)+.095*noise2(16.*ring))*(1.-smoothstep(.015,.11,footprint));
    }
    if(layer==2||layer==1) EMISSION=c*vec3(.014,.013,.012);
    ALBEDO=c*(layer==3?.67:.41);
}
