shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "res://town/relative.gdshaderinc"
#include "res://town/surface_life.gdshaderinc"
#include "res://look/palette.gdshaderinc"

uniform bool calibrated;
varying vec3 place;

void vertex(){
    place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
    POSITION=relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
    vec3 n=mat3(INV_VIEW_MATRIX)*(dot(NORMAL,VIEW)<0.?-NORMAL:NORMAL);
    vec3 bent=n;
    vec3 base=COLOR.rgb;
    // Source masonry, landing and five treads at this address. The
    // foundation has a continuous top at 64.2 m even on the hill.
    if (distance(base,vec3(179.,169.,148.)/255.)<.004) {
        vec2 offset=place.xz-vec2(7287.26,8528.13);
        vec2 plan=vec2(dot(offset,vec2(-.6247,.7808)),dot(offset,vec2(.7808,.6247)));
        vec2 cell=vec2(abs(dot(n.xz,vec2(.7808,.6247)))>.7?plan.x:plan.y,64.2-place.y);
        vec2 size=vec2(.34,.20);
        cell.x+=.17*mod(floor(cell.y/size.y),2.);
        vec2 gap=abs(fract(cell/size+.5)-.5)*size;
        vec2 aa=max(fwidth(cell),vec2(.001));
        vec2 face=smoothstep(vec2(.005)-aa,vec2(.005)+aa,gap);
        float tone=fract(dot(floor(cell/size),vec2(.635,.318)));
        base=mix(vec3(181.,170.,146.),vec3(203.,189.,156.)*(.965+.07*tone),face.x*face.y)/255.;
    } else if (distance(base,vec3(188.,176.,151.)/255.)<.004 || distance(base,vec3(220.,210.,184.)/255.)<.004) {
        base=vec3(216.,204.,176.)/255.;
    }
    vec3 pigment=hex_lin(base);
    surface_life(place,n,length(VERTEX),pigment,bent);
    NORMAL=normalize(mat3(VIEW_MATRIX)*bent);
    ALBEDO=out_lin(pigment);
    ROUGHNESS=.89;
}
void light(){
    float gain=calibrated && LIGHT_IS_DIRECTIONAL ? two_tone(NORMAL,LIGHT) : max(0.,dot(NORMAL,LIGHT));
    DIFFUSE_LIGHT+=gain*ATTENUATION*LIGHT_COLOR/PI;
}
