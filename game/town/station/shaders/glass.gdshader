shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled,unshaded,blend_mix;
#include "res://town/station/shaders/light.gdshaderinc"
varying vec3 wp;varying vec3 wn;varying vec2 sz;varying float shop;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-MODEL_MATRIX[3].xyz;wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);sz=UV2;shop=COLOR.r;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*4375.8);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void fragment(){
 vec3 eye=CAMERA_POSITION_WORLD-MODEL_MATRIX[3].xyz;vec3 d=normalize(wp-eye);
 vec3 n=normalize(wn+vec3(vn(UV*5.)-.5,vn(UV*5.+9.)-.5,0.)*.012);   // 老玻璃有一点点不平
 vec3 r=reflect(d,n);float f=pow(1.-abs(dot(d,n)),3.);
 float az=atan(r.x,r.z);
 float el=r.y;
 vec3 sky=mix(vec3(.62,.80,.93),vec3(.16,.40,.76),smoothstep(.05,.75,el));
 float cl=smoothstep(.48,.72,vn(vec2(az*3.,el*5.))*.65+vn(vec2(az*8.,el*13.))*.35);
 sky=mix(sky,vec3(.90,.93,.97),cl*.5*smoothstep(.95,.2,el));
 float roof=.16+.10*vn(vec2(az*7.,2.))+.05*abs(fract(az*2.6)-.5);
 vec3 street=mix(vec3(.30,.25,.27),vec3(.46,.38,.35),vn(vec2(az*14.,el*9.)));
 vec3 c=mix(street,sky,smoothstep(roof-.03,roof+.03,el));
 ALBEDO=c*day_sky;
 vec2 e=min(UV,sz-UV);float rim=1.-smoothstep(.0,.03,min(e.x,e.y));
 ALPHA=clamp(mix(.10,.80,f)+.12*smoothstep(roof,roof+.4,el)-rim*.10,.0,1.);
 if(shop>.5)ALPHA=clamp(mix(.05,.75,f)+.05*smoothstep(roof,roof+.4,el),0.,1.);
}
