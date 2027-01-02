shader_type spatial;
#include "res://terrain/reflection/clip.gdshaderinc"
#include "res://town/relative.gdshaderinc"
render_mode cull_disabled, diffuse_burley, specular_disabled;
// Painted boat: every material keeps its own way of taking light.
uniform sampler2D skin : hint_default_white, source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.);          // linear
uniform int kind = 0;                  // 0 paint, 1 wood, 2 cloth, 3 metal, 4 rubber, 5 glass, 6 light
uniform float glow = 0.;
varying vec3 lp; varying vec3 ln;
float h(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),
  mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1)),f.x),f.y),f.z);}
uniform vec3 wind = vec3(0.);          // metres of sway at the loosest point, from the shared wind of the scene
instance uniform float reef = 0.;
void vertex(){lp=VERTEX;ln=NORMAL;
 // Each sail node pivots at the tack. Retain the spars, rigging, flags
 // and hull silhouette, including on the reflected and distant instances.
 if(reef>0.) {
   float height=VERTEX.y;
   VERTEX.y=mix(height,.032*height+.046*sin(height*8.),reef);
   VERTEX.z=mix(VERTEX.z,VERTEX.z*.18+.07*sin(height*7.+VERTEX.x*.3),reef);
 }
 float ph=TIME*1.7+dot((MODEL_MATRIX*vec4(VERTEX,1.)).xz,vec2(.9,.6));
 VERTEX+=(inverse(mat3(MODEL_MATRIX))*wind)*(1.-reef)*UV2.x*(.65+.35*sin(ph)+.12*sin(ph*2.7+1.3));
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
 vec3 c=texture(skin,UV).rgb*tint*COLOR.rgb;
 if(water_cut(CAMERA_VISIBLE_LAYERS,(INV_VIEW_MATRIX*vec4(VERTEX,1.)).y))discard;   // under water does not mirror
 float near=1.-smoothstep(9.,28.,length(VERTEX));
 float a=n(lp*2.3)-.5, b=n(lp*vec3(9.,26.,26.))-.5;
 if(kind==0){c*=1.+.09*a+.05*b*near;}
 else if(kind==1){float g=n(lp*vec3(3.,60.,60.))-.5;c*=1.+.16*a+.20*g*near;}
 else if(kind==2){float w=sin(lp.x*900.)*sin(lp.y*900.+lp.z*900.);c*=1.+.12*a+.05*w*(1.-smoothstep(2.,6.,length(VERTEX)));}
 else if(kind==4){c=max(c,vec3(.018,.018,.024));}
 // low parts sit in the shade of the hull and the wet belt at the waterline is darker
 float up=normalize(ln).y;
 float wet=1.-smoothstep(.03,.10+.05*a,lp.y);c*=1.-.28*wet*(1.-abs(up));
 LIGHT_VERTEX=VERTEX+NORMAL*.06;          // keeps the hull from speckling itself with shadow
 // Compress the brightest painted values in the shared daylight rig.
 float white=min(c.r,min(c.g,c.b));
 c*=1.-.54*smoothstep(.28,.82,white);
 ALBEDO=c;ROUGHNESS=kind==3?.3:.9;METALLIC=0.;EMISSION=c*glow;
}
void light(){
 float l=dot(NORMAL,LIGHT);
 float t; vec3 edge=vec3(0.);
 if(kind==0||kind==3||kind==5){t=smoothstep(.17,.27,l)*(.90+.10*smoothstep(.58,.66,l));edge=vec3(.16,-.02,-.07)*smoothstep(.12,.18,l)*(1.-smoothstep(.25,.38,l));}
 else {t=smoothstep(-.02,.62,l);}
 float s=smoothstep(.0,.9,ATTENUATION);
 DIFFUSE_LIGHT+=LIGHT_COLOR*t*s*(1.+edge)*.52/PI;
 vec3 hv=normalize(VIEW+LIGHT);float nh=max(dot(NORMAL,hv),0.);
 if(kind==0)SPECULAR_LIGHT+=LIGHT_COLOR*s*smoothstep(.9965,.9975,nh)*.10;
 if(kind==1)SPECULAR_LIGHT+=LIGHT_COLOR*s*smoothstep(.93,1.,nh)*.018;
 if(kind==3)SPECULAR_LIGHT+=LIGHT_COLOR*s*smoothstep(.975,.985,nh)*.35;
}
