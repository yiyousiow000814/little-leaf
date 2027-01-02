shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
#include "res://kit/breeze.gdshaderinc"
// Clusters of leaves of clipped hedges, tubs and climbers (MultiMesh). tex: RG how each leaf faces, B its light among its neighbours, A shape.
// COLOR: tone, warmth, cell. INSTANCE_CUSTOM: outward direction in the world, light by depth.
uniform sampler2D tex:filter_linear_mipmap_anisotropic,repeat_disable;
varying flat vec3 out_;
varying flat vec3 side_;
varying flat vec3 grow_;
varying flat vec4 mark;
void vertex(){
 out_=INSTANCE_CUSTOM.xyz;side_=normalize(MODEL_MATRIX[0].xyz);grow_=normalize(MODEL_MATRIX[1].xyz);mark=vec4(COLOR.rgb,INSTANCE_CUSTOM.w);
 float cell=floor(COLOR.b*8.+.5);float tip=1.-UV.y;
 UV=(vec2(mod(cell,4.),floor(cell*.25))+clamp(UV,.004,.996))/vec2(4.,2.);
 vec2 wind=breeze_plant((MODEL_MATRIX*vec4(VERTEX,1.)).xyz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
 VERTEX+=breeze_local(wind*.05*tip*tip,MODEL_MATRIX);
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 vec2 sz=vec2(textureSize(tex,0));float lod=.5*log2(max(max(dot(dFdx(UV)*sz,dFdx(UV)*sz),dot(dFdy(UV)*sz,dFdy(UV)*sz)),1.));
 vec4 t=texture(tex,UV);if(t.a*(1.+lod*.22)<.5)discard;   // keep the leaves as full from afar as they are close by
 vec2 f=(t.rg-.5)*2.;vec3 n=normalize(out_+(side_*f.x+grow_*f.y)*.62);
 float deep=mark.w,k=clamp(deep*.50+(t.b-.62)*1.05+(mark.r-.5)*.10+n.y*.10,0.,1.);
 vec3 c=mix(vec3(.016,.050,.034),vec3(.058,.145,.044),smoothstep(0.,.50,k));c=mix(c,vec3(.150,.285,.060),smoothstep(.50,.95,k));
 c*=mix(vec3(.96,1.,1.05),vec3(1.09,1.,.88),mark.g);
 ALBEDO=c*.56;EMISSION=c*shade_light(n)*mix(.34,1.08,deep*mix(.55,1.,t.b));
 town_finish(c,deep,ALBEDO,EMISSION);
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;AO=1.;
}
void light(){
 float n=dot(NORMAL,LIGHT),l=.5*smoothstep(-.25,.25,n)+.5*smoothstep(.15,.75,n);
 DIFFUSE_LIGHT+=(LIGHT_IS_DIRECTIONAL?1.:.30)*mix(.25,1.,mark.w)*(l+.14*smoothstep(0.,.7,-n)*vec3(1.2,1.1,.5))*mix(.06,1.,ATTENUATION)*LIGHT_COLOR/PI;
}
