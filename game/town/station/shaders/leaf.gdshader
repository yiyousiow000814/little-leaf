shader_type spatial;
#include "res://town/station/shaders/crown.gdshaderinc"
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://town/station/shaders/light.gdshaderinc"
uniform sampler2D tex:filter_linear_mipmap_anisotropic;
varying vec3 wn;
void vertex(){
 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
 VERTEX=station_crown(VERTEX,MODEL_MATRIX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,true);
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 vec4 t=texture(tex,UV);if(t.a<.5)discard;
 float ao=COLOR.a;vec3 n=normalize(wn);
 float k=clamp(COLOR.r*COLOR.r*.45+ao*.38+(t.g-.5)*.42+(COLOR.g*COLOR.g-.5)*.16+n.y*.14,0.,1.);
 vec3 c=mix(mix(vec3(.034,.088,.055),vec3(.125,.240,.070),smoothstep(0.,.42,k)),mix(vec3(.125,.240,.070),vec3(.40,.49,.16),smoothstep(.42,1.,k)),step(.42,k));
 c=mix(c,vec3(.13,.085,.06),step(.75,t.b));
 c*=.62+.72*t.r;
 ALBEDO=c*.62;
 EMISSION=c*(shade_light(n)*mix(.42,1.15,ao)+vec3(.10,.13,.03)*day_ground*ao);
 NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz);ROUGHNESS=1.;
 town_finish(c,ao,ALBEDO,EMISSION);
}
void light(){ // 向光的亮，背光的叶子透一点黄绿
 float n=dot(NORMAL,LIGHT);float l=.55*smoothstep(-.3,.2,n)+.45*smoothstep(.2,.8,n);
 float back=pow(max(0.,-dot(VIEW,LIGHT)),2.)*.7+.18*smoothstep(0.,.7,-n);
 float lamp=LIGHT_IS_DIRECTIONAL?1.:.30; // 路灯离得近，叶子不能比灯还亮
 DIFFUSE_LIGHT+=lamp*(l+back*vec3(1.3,1.15,.45))*mix(.10,1.,ATTENUATION)*LIGHT_COLOR/PI;
}
