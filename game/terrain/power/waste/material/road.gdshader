shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
uniform vec3 base=vec3(.235,.225,.215);uniform float dust=.5;uniform float joint=0.;
void fragment(){
 vec2 p=wp.xz;float px=length(fwidth(wp));float a=fb(p*.12),b=fb(p*.9),d=fb(p*7.),e=fb(p*32.);float fa=1.-smoothstep(.01,.08,px);
 vec3 c=base*(.86+.18*a+.14*b+.22*(e-.5)*fa+.12*(d-.5));
 if(joint>.5){vec2 q=vec2(p.x*.9553+p.y*.2955,-p.x*.2955+p.y*.9553)/4.;vec2 k=abs(fract(q)-.5)*4.;float l=smoothstep(1.985-px,1.995,max(k.x,k.y));c*=.94+.10*h1(floor(q));c*=1.-.38*l*(1.-smoothstep(.03,.2,px));}
 else{float t=abs(abs(UV.y)-2.1);float tr=1.-smoothstep(.25,1.,abs(t-.95));c*=1.-.10*tr*b*1.6;}
 c=mix(c,vec3(.56,.43,.27),smoothstep(.50,.95,fb(p*.35+3.)*.5+d*.2+a*.4)*dust*.7);c*=1.-.25*smoothstep(.66,.78,fb(p*.55+40.));
 ALBEDO=c*.31;EMISSION=c*shade_light(vec3(0.,1.,0.))*.70;NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);ROUGHNESS=1.;
}
void light(){DIFFUSE_LIGHT+=max(dot(NORMAL,LIGHT),0.)*ATTENUATION*LIGHT_COLOR/PI;}
