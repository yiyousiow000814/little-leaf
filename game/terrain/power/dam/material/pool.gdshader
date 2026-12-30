shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform float t=0.;varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){
 // COLOR.r 离落水处多近
 vec2 p=wp.xz;vec2 q=p+vec2(fb(p*.35+t*.2),fb(p*.35+9.-t*.2))*2.6;float a=fb(q*vec2(.9,.55)-vec2(0.,t*.8)),b=fb(q*2.3+vec2(0.,-t)),cell=abs(fb(q*.85-vec2(0.,t*.5))*2.-1.);
 float near=COLOR.r;float foam=smoothstep(.70-.50*near*near,.86-.45*near*near,a*.6+b*.4);
 float lace=(1.-smoothstep(.015,.085,cell))*smoothstep(.05,.55,near)*.85;foam=clamp(max(foam*smoothstep(.0,.35,near),lace),0.,1.);
 vec3 v=normalize(CAMERA_POSITION_WORLD-wp);float f=pow(1.-clamp(v.y,0.,1.),3.);
 vec3 c=mix(vec3(.145,.50,.56),vec3(.34,.72,.71),a);c=mix(c,vec3(.72,.88,.94),f*.6);c+=vec3(.12,.15,.15)*smoothstep(.62,.8,b)*.6;c=mix(c,vec3(.94,.99,1.),foam);
 c=mix(pow(c,vec3(1.75)),c,foam*.9);ALBEDO=c*.32;EMISSION=c*(fill/.76)*vec3(.68,.73,.78)*.72;NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);
}
void light(){DIFFUSE_LIGHT+=(.35+.65*max(dot(NORMAL,LIGHT),0.))*ATTENUATION*LIGHT_COLOR/PI;}
