shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled,specular_disabled,ambient_light_disabled,skip_vertex_transform;
#include "res://terrain/snowline.gdshaderinc"
#include "res://house_11082/materials/anime_color.gdshaderinc"
#include "res://look/autumn.gdshaderinc"
// Snow birch, cloud trees, ancient crowns and spring blossom retain
// their existing seasonal lighting until their own palettes arrive.
varying float special;
uniform sampler2D leaf:filter_linear_mipmap;
uniform vec3 amb:source_color=vec3(.4,.5,.8);
uniform float amb_e=.6;
uniform float evening=0.; // after dark leaves lose colour and sink into the blue
uniform float directional_gain=1.;
uniform float lift=1.; // pale petals glow a little in the shade
varying vec3 wn;varying vec4 tint;varying float ao;
void vertex(){
 // CUSTOM0.xy = card corner in metres of mesh space, w = spin
 vec3 c=(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;
 float s=length(MODEL_MATRIX[0].xyz);
 vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 special=CUSTOM0.z;
 vec2 bend=breeze_plant(wp,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
 c+=mat3(VIEW_MATRIX)*vec3(bend.x,0.,bend.y)*.20;
 float sw=CUSTOM0.w+.14*dot(bend,vec2(.75,.66));
 vec2 k=mat2(vec2(cos(sw),sin(sw)),vec2(-sin(sw),cos(sw)))*CUSTOM0.xy;
 c.xy+=k*s;
 VERTEX=c;
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 vec3 leaf_tone=thaw_foliage(COLOR.rgb,MODEL_MATRIX[3].xyz,wn.y,sin(CUSTOM0.w));
 tint=vec4(special<0.?pow(leaf_tone,vec3(2.2)):COLOR.rgb,COLOR.a);ao=COLOR.a;
 NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
}
void fragment(){
 vec4 t=texture(leaf,UV);
 if(t.a<.42)discard;
 NORMAL=normalize((VIEW_MATRIX*vec4(normalize(wn),0.)).xyz);
 if(special<0.){
    ALBEDO=tint.rgb*(.72+.36*t.r);
    ALBEDO=mix(ALBEDO,dot(ALBEDO,vec3(.25,.6,.15))*vec3(.50,.66,.80),.50*evening)*(1.-.42*evening);
    AO=1.;
    float up=.5+.5*wn.y;
    EMISSION=ALBEDO*amb*amb_e*lift*mix(.42,1.05,up)*mix(.45,1.,ao);
    sun_over=vec3(0.);
 }else{
    vec3 e,b;
    vec3 a=leaf_color(tint.rgb,t.r,wn.y,ao,e,b);
    EMISSION=e;
    ALBEDO=lamp_albedo(a);
    sun_over=over(b,a);
 }
 ROUGHNESS=1.;
}
void light(){
 if(special>=0.){
    DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?sun_over:vec3(1.))*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,LIGHT_IS_DIRECTIONAL,1.);
 }else{
    float n=dot(NORMAL,LIGHT);
    float l=.55*smoothstep(-.25,.15,n)+.45*smoothstep(.25,.75,n);
    float back=pow(max(0.,-dot(VIEW,LIGHT)),3.)*.55;
    if(!LIGHT_IS_DIRECTIONAL){l*=.30;back*=.15;}
    else{l*=directional_gain;back*=directional_gain;}
    DIFFUSE_LIGHT+=(l+back*ALBEDO*vec3(1.2,1.,.5)*1.3)*mix(.30,1.,ATTENUATION)*mix(.5,1.,ao)*LIGHT_COLOR/PI;
 }
}
