shader_type spatial;
render_mode cull_disabled,specular_disabled;
// Clear pane by day; after sunset about half of the rooms are lit, unequally.
uniform float evening=0.;
uniform float shop_clarity=0.;
#include "res://town/relative.gdshaderinc"
varying vec3 p;varying vec3 wn;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 wn=MODEL_NORMAL_MATRIX*NORMAL;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float h(vec3 q){return fract(sin(dot(q,vec3(12.98,78.23,37.72)))*4375.85);}
// Windows share an atlas. A hard room ID per fragment split panes at
// arbitrary map grid lines. Blend neighbouring lighting samples instead.
float room_light(vec3 cell){
 float k=h(mod(cell,97.)+.5);
 return step(.46,k)*mix(.45,1.,fract(k*7.3));
}
float row_light(vec3 q){
 vec3 i=floor(q);
 vec2 w=smoothstep(vec2(.18),vec2(.82),fract(q.xy));
 return mix(mix(room_light(i),room_light(i+vec3(1.,0.,0.)),w.x),
            mix(room_light(i+vec3(0.,1.,0.)),room_light(i+vec3(1.,1.,0.)),w.x),w.y);
}
void fragment(){
 vec3 n=normalize(wn);
 vec2 along=vec2(dot(vec2(n.z,-n.x),p.xz),p.y);
 // Displays already have lit interiors. A restrained reflection at night
 // keeps the front clear, with a warmer glow beyond the streaming radius.
 float level=0.;
 if(evening>0.){
    if(shop_clarity>0.){
       float range=distance(p.xz,CAMERA_POSITION_WORLD.xz);
       float height=(p.y-CAMERA_POSITION_WORLD.y)/max(range,.1);
       float bounce=mix(.13,.255,smoothstep(-.19,.09,height));
       level=mix(.065,bounce,smoothstep(3.55,6.12,range));
    }else{
       vec3 q=vec3(along/vec2(4.8,3.2),dot(n.xz,p.xz)*.25);
       level=mix(row_light(q),row_light(q+vec3(0.,0.,1.)),smoothstep(.18,.82,fract(q.z)));
    }
 }
 float on=smoothstep(0.,.65,level)*evening;

 vec3 r=reflect(-normalize(CAMERA_POSITION_WORLD-p),n);
 float band=smoothstep(.55,.95,sin(dot(r,vec3(3.4,5.1,2.4))*1.4+along.x*.9));
 ALBEDO=mix(vec3(.24,.48,.68),vec3(.75,.9,1.),band);
 ALBEDO=mix(ALBEDO,vec3(.5,.25,.08),on);
 EMISSION=vec3(1.,.36,.075)*evening*level*.95;
 // Shop panes keep the display legible behind the reflection.
 ALPHA=mix(mix(.30,.46,band)*(1.-shop_clarity),mix(.80,.48,shop_clarity),on);
 // Shop interiors stream at 7 m from their footprint in 60 cm steps.
 // Let the sky reflection take over before the display can disappear.
 if(shop_clarity>0.){
    float veil=smoothstep(3.55,6.12,distance(p.xz,CAMERA_POSITION_WORLD.xz));
    float high=smoothstep(-.26,.48,r.y);
    vec3 sky=mix(vec3(.089,.067,.06),vec3(.195,.182,.18),high);
    ALBEDO=mix(ALBEDO,sky+band*.014,veil*(1.-on));
    // Reflected skylight is not shadowed by the shop's own awning.
    EMISSION+=mix(vec3(.095,.089,.089),vec3(.205,.213,.245),high)*veil*(1.-evening);
    ALPHA=mix(ALPHA,1.,veil);
 }
 ROUGHNESS=.4;
}
