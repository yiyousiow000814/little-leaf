shader_type spatial;
render_mode cull_disabled,unshaded,fog_disabled;
#include "res://terrain/worldlight.gdshaderinc"
varying vec3 face;
varying vec3 st;
float hash(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.103,.113,.1213));
    q+=dot(q,q.yzx+31.3);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 a=floor(p),b=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),
               mix(hash(a+vec2(0,1)),hash(a+vec2(1,1)),b.x),b.y);
}
void vertex(){st=VERTEX;face=NORMAL;}
void fragment(){
    vec2 m=vec2(dot(st.xz,vec2(.79,.61)),st.y);
    float low=noise(st.xz*.32+st.y*.064);
    float cloud=noise(m*vec2(.21,.20)+vec2(low,0.)*.63);
    float grain=noise(m*vec2(1.19,2.3)+st.z*.32);
    float seam=abs(fract(st.y*.236+.35*cloud+low*.45+.029*st.x+.026*grain)-.5);
    float fault=abs(fract(m.x*.18-.032*m.y+.16*cloud+.035*grain)-.5);
    float smudge=noise(m*.73+cloud+low*.36);
    float wet=1.-smoothstep(.21,1.82,st.y+.45*low);
    float cap=smoothstep(.60,.86,cloud)*smoothstep(17.,30.,st.y);
    vec3 color=COLOR.rgb*mix(.94,1.04,grain)*mix(.85,1.13,low);
    color*=mix(.94,1.,smoothstep(.003,.014+fwidth(seam),seam));
    color*=mix(.93,1.,smoothstep(.002,.015+fwidth(fault),fault));
    color=mix(color,COLOR.rgb*mix(.86,1.04,grain),.40+.37*abs(face.y));
    color*=mix(.84,1.09,smudge)*mix(.84,1.04,cloud);
    color=mix(color,color*vec3(.65,.80,.84),wet);
    color=mix(color,color*vec3(.88,1.04,.86),cap*.65);
    float sun=dot(normalize(face),lightdir);
    color*=mix(vec3(.71,.76,.84),vec3(1.13,1.1,1.),smoothstep(-.18,.88,sun));
    vec3 value=OUTPUT_IS_SRGB?color:pow(max(color,vec3(.01)),vec3(2.2));
    ALBEDO=world_air(value,length(VERTEX));
}
