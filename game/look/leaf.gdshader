shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled,specular_disabled,ambient_light_disabled,skip_vertex_transform;
#include "res://terrain/snowline.gdshaderinc"
#include "res://house_11082/materials/anime_color.gdshaderinc"
#define MAI_PALETTE_DEFINED
#include "res://terrain/places/mai_sun.gdshaderinc"
#include "res://look/autumn.gdshaderinc"
varying vec3 leaf_pigment;
varying float surveyed;
vec3 ramp(vec3 a,vec3 b,vec3 c,vec3 d,float f){
 return mix(mix(mix(a,b,min(f,1.)),c,clamp(f-1.,0.,1.)),d,max(f-2.,0.))/255.;
}
varying float tree_zone;
uniform sampler2D leaf:filter_linear_mipmap;
uniform vec3 amb:source_color=vec3(.4,.5,.8);
uniform float amb_e=.6;
uniform float evening=0.; // after dark leaves lose colour and sink into the blue
uniform float directional_gain=1.;
uniform float lift=1.; // pale petals glow a little in the shade
varying vec3 wn;varying vec4 tint;varying float ao;varying float rear_fill;
void vertex(){
 // CUSTOM0.xy = card corner in metres of mesh space, w = spin
 vec3 c=(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;
 float s=length(MODEL_MATRIX[0].xyz);
 vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 vec2 stem=MODEL_MATRIX[3].xz;
 float chart=mai_zone(wp.xz);
 tree_zone=chart*step(COLOR.r,COLOR.g);
 float band=CUSTOM0.z;
 bool bank=distance(wp.xz,vec2(25018.,7215.))<175.;
 surveyed=(bank || (chart>.5 && band>0. && band<9.)) && lift<1.1 ? 1. : 0.;
 leaf_pigment=COLOR.rgb;
 if(band>=1. && band<5.)
    leaf_pigment=ramp(vec3(184,53,42),vec3(200,69,43),vec3(214,90,48),vec3(224,118,60),band-1.);
 else if(band>=9. && bank)
    leaf_pigment=ramp(vec3(74,95,58),vec3(99,123,75),vec3(121,141,80),vec3(150,169,97),band-9.);
 rear_fill=1.-smoothstep(.1,.3,min(distance(stem,vec2(7490.2,8516.)),distance(stem,vec2(7428.4,8545.))));
 vec2 bend=breeze_plant(wp,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
 c+=mat3(VIEW_MATRIX)*vec3(bend.x,0.,bend.y)*.20;
 float sw=CUSTOM0.w+.14*dot(bend,vec2(.75,.66));
 vec2 k=mat2(vec2(cos(sw),sin(sw)),vec2(-sin(sw),cos(sw)))*CUSTOM0.xy;
 c.xy+=k*s;
 VERTEX=c;
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 vec3 leaf_tone=thaw_foliage(COLOR.rgb,MODEL_MATRIX[3].xyz,wn.y,sin(CUSTOM0.w));
 tint=vec4(pow(leaf_tone,vec3(2.2)),COLOR.a);ao=COLOR.a;
 NORMAL=normalize((VIEW_MATRIX*vec4(wn,0.)).xyz);
}
void fragment(){
 vec4 t=texture(leaf,UV);
 if(t.a<.42)discard;
 NORMAL=normalize((VIEW_MATRIX*vec4(normalize(wn),0.)).xyz);
 ALBEDO=tint.rgb*(.72+.36*t.r);
 ALBEDO=mix(ALBEDO,dot(ALBEDO,vec3(.25,.6,.15))*vec3(.50,.66,.80),.50*evening)*(1.-.42*evening);
 AO=1.;
 float up=.5+.5*wn.y;
 EMISSION=ALBEDO*amb*amb_e*lift*mix(.42,1.05,up)*mix(.45,1.,ao);
 if(rear_fill>.5){
    if(OUTPUT_IS_SRGB)ALBEDO=pow(ALBEDO,vec3(1./2.2));
    EMISSION+=max(ALBEDO,vec3(.19,.28,.085))*(1.-evening)*mix(.49,.72,up);
 }
 if(surveyed>.5){
    vec3 e,a;
    leaf_color(leaf_pigment,t.r,wn.y,ao,e,a);
    EMISSION=e;
    ALBEDO=a;
 }else if(tree_zone>0.){
    vec3 a,b;
    mai_pair(vec3(119.,154.,75.),vec3(74.,94.,55.),vec3(43.,76.,45.),(.84+.32*t.r)*mix(.88,1.04,up),a,b);
    ALBEDO=mix(ALBEDO,a,tree_zone);
    EMISSION=mix(EMISSION,b,tree_zone);
 }
 ROUGHNESS=1.;
}
void light(){
 float n=dot(NORMAL,LIGHT);
 float l=.55*smoothstep(-.25,.15,n)+.45*smoothstep(.25,.75,n);
 // The rear gardens at 11040 and 11043 are backlit. Keep transmitted skylight
 // on the underside of the crown, using the same day/night light as its tips.
 if(LIGHT_IS_DIRECTIONAL && rear_fill>.5)l=max(l,.35*max(-n,.32));
 float back=pow(max(0.,-dot(VIEW,LIGHT)),3.)*.55;
 if(!LIGHT_IS_DIRECTIONAL){l*=.30;back*=.15;}
 else{l*=directional_gain;back*=directional_gain;}
 if(surveyed>.5 && LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,1.);
 else if(tree_zone>.5 && LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(two_tone(NORMAL,LIGHT)*ATTENUATION);
 else DIFFUSE_LIGHT+=(l+back*ALBEDO*vec3(1.2,1.,.5)*1.3)*mix(.30,1.,ATTENUATION)*mix(.5,1.,ao)*LIGHT_COLOR/PI;
}
