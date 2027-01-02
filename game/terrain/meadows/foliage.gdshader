shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled, world_vertex_coords;

uniform bool lines=false;
uniform bool crowns=false;
varying vec3 w;
varying vec3 ink;
varying float surface;
void vertex(){
    w=VERTEX;
    ink=COLOR.rgb;
    surface=lines ? round(COLOR.a*255.) : 0.;
    if(surface==1. || (crowns && COLOR.a>.1)){
        vec2 flutter=breeze_plant(w,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
        VERTEX.xz+=.12*flutter;
        VERTEX.y+=.097*sin(w.x*4.21+w.z*2.135)*cos(w.y*2.981+w.z*4.66);
        ink*=.99+.035*length(flutter);
    }
    if(surface==1.) {
        VERTEX.y+=.08*sin(w.x*2.13+w.z*3.14)+.061*sin(w.x*4.1-w.z*5.83);
    }
    if(crowns){
        ink*=.895+.17*INSTANCE_CUSTOM.g;
        if(COLOR.a>.91){
            float fruit=round(INSTANCE_CUSTOM.r*7.);
            if(fruit==1.)ink=vec3(.49,.28,.53);
            else if(fruit==3.)ink=vec3(.82,.81,.36);
            else if(fruit>3.)ink=vec3(.96,.64,.34);
        }
    }
}
void fragment(){
    vec3 normal=normalize(cross(dFdy(w),dFdx(w)));
    if(dot(normal,CAMERA_POSITION_WORLD-w)<0.)normal=-normal;
    vec3 paint=ink;
    vec3 grid=w*vec3(8.2,8.95,8.6);
    vec3 l=floor(grid);
    vec3 j=fract(sin(vec3(dot(l,vec3(.83,11.71,3.16)),dot(l,vec3(52.82,1.,9.31)),dot(l,vec3(12.7,5.44,21.6))))*154.9);
    vec3 leaf=fract(grid)-.32-.36*j;
    float detail=1.-smoothstep(.22,.42,length(leaf*vec3(1.,1.65,.74)));
    float tip=.4+.32*j.y+.28*j.x;
    if(surface==1. || (crowns && COLOR.a>.1 && COLOR.a<.91)){
        paint=mix(paint,vec3(.73,.84,.34),detail*tip*.54);
        paint*=.9+.16*tip;
    }
    if(surface==1.){
        normal=normalize(mix(normal,vec3(0.,1.,0.),.33));
        float leaves=sin(w.x*15.+w.y*9.)*sin(w.z*11.+w.x*7.);
        float bushes=sin(w.x*6.+w.z*4.72)*cos(w.y*3.-w.z*7.);
        paint*=.985+.069*leaves+.147*bushes;
        paint=mix(paint,vec3(.76,.83,.39),.43*smoothstep(.65,.83,leaves+.23*bushes));
    }
    if(surface==2.){
        float v=fract(w.y*4.);
        if(v<.042)paint*=.91;
    }
    if(crowns && COLOR.a>.1 && COLOR.a<.91){
        normal=normalize(mix(normal,vec3(0.,1.,0.),.38));
        vec3 u=w*vec3(9.,9.,7.);
        float leaves=sin(u.x+u.z*.31)*cos(u.y-u.z*.42)+.51*cos(u.y*.56+u.x*.32);
        float light=sin(2.47*u.x+u.y)*sin(1.74*u.z+.77*u.y);
        paint*=.91+.13*leaves+.077*light;
        paint=mix(paint,vec3(.77,.855,.43),.46*smoothstep(.85,1.3,.57*leaves+light));
    }
    NORMAL=normalize(mat3(VIEW_MATRIX)*normal);
    ALBEDO=pow(max(paint,vec3(.001)),vec3(2.18));
    ROUGHNESS=.903;
}
