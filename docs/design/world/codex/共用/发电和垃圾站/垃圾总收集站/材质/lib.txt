#include "res://town/relative.gdshaderinc"
uniform vec3 sky_c=vec3(.60,.66,.86);
uniform vec3 ground_c=vec3(.72,.64,.59);
uniform float fill=.76;
vec3 shade_light(vec3 wn){return mix(ground_c,sky_c,smoothstep(.0,.85,.5+.5*wn.y))*fill;}
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.3+vn(p*4.3+7.)*.2;}
