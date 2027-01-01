shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/places/mai_sun.gdshaderinc"
uniform int kind=0; // village paving, rail bed, ties
varying vec3 site;
void vertex(){site=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
float grit(vec2 p){
    vec3 q=fract(vec3(p.xyx)*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
void fragment(){
    if(!FRONT_FACING) NORMAL=-NORMAL;
    vec3 n=mat3(INV_VIEW_MATRIX)*NORMAL;
    if(kind==0 && n.y<-.6){ NORMAL=-NORMAL; n=-n; }
    vec3 raw=COLOR.rgb*255.;
    vec2 cellPos=site.xz+site.y*vec2(.83,.71);
    float detail=1.+(grit(floor(cellPos*39.))-.5)*.055*(1.-smoothstep(.018,.1,length(fwidth(cellPos))));
    vec3 lit=raw, shade=raw*vec3(.62,.61,.69), moon=raw*vec3(.36,.44,.62);
    if(kind==2){
        lit=vec3(187.,152.,118.); shade=vec3(117.,93.,86.); moon=vec3(67.,63.,71.);
        detail*=clamp(.87+COLOR.r*.72,.92,1.09);
    }else if(kind==1){
        if(COLOR.r>COLOR.b*1.17){
            lit=vec3(187.,174.,153.); shade=vec3(117.,107.,110.); moon=vec3(65.,71.,88.);
            detail*=.96+.12*COLOR.r+(grit(floor(cellPos*15.))-.5)*.18*(1.-smoothstep(.04,.23,length(fwidth(cellPos))));
        }else if(n.y>.85 && COLOR.r>.35){
            lit=vec3(232.,230.,223.); shade=vec3(145.,141.,161.); moon=vec3(117.,130.,153.);
        }else{
            lit=vec3(176.,166.,160.); shade=vec3(110.,102.,116.); moon=vec3(68.,72.,92.);
        }
    }else if(distance(raw,vec3(170.,148.,118.))<2.){
        lit=vec3(215.,197.,158.); shade=vec3(135.,121.,115.); moon=vec3(87.,96.,116.);
    }else if(distance(raw,vec3(147.,148.,141.))<2.){
        lit=vec3(172.,162.,147.); shade=vec3(107.,99.,106.); moon=vec3(65.,75.,100.);
    }else if(distance(raw,vec3(226.,207.,172.))<2.){
        lit=vec3(209.,193.,160.); shade=vec3(131.,118.,116.); moon=vec3(85.,96.,114.);
    }else if(distance(raw,vec3(212.,186.,147.))<2. || distance(raw,vec3(200.,179.,147.))<2. || distance(raw,vec3(191.,174.,146.))<2.){
        lit=vec3(188.,172.,139.); shade=vec3(118.,105.,101.); moon=vec3(74.,80.,97.);
    }else if(distance(raw,vec3(196.,138.,106.))<2.){
        lit=vec3(191.,156.,109.); shade=vec3(120.,95.,79.); moon=vec3(68.,69.,84.);
    }
    mai_pair(lit,shade,moon,detail,ALBEDO,EMISSION);
    ROUGHNESS=.88;
}
void light(){
    if(LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT+=vec3(two_tone(NORMAL,LIGHT)*ATTENUATION);
    else DIFFUSE_LIGHT+=max(0.,dot(NORMAL,LIGHT))*ATTENUATION*LIGHT_COLOR/PI;
}
