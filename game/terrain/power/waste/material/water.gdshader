shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#include "res://terrain/power/dam/material/shade.gdshaderinc"
uniform float t;
varying vec3 wp;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){vec2 p=wp.xz+vec2(.07,.03)*t;vec3 v=normalize(CAMERA_POSITION_WORLD-wp);float f=pow(1.-clamp(v.y,0.,1.),2.5);vec2 q=p+vec2(fb(p*.4),fb(p*.4+8.))*3.;
 float a=fb(q*.5),l=1.-smoothstep(.02,.07,abs(fb(q*.8)*2.-1.));vec3 c=COLOR.rgb*(.8+.5*a);c=mix(c,vec3(.55,.68,.78),f*.62);c+=vec3(.10,.10,.06)*l*.6;
 ALBEDO=c*.30;EMISSION=c*(.72*fill/.76);NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);}
void light(){DIFFUSE_LIGHT+=max(dot(NORMAL,LIGHT),0.)*ATTENUATION*LIGHT_COLOR/PI;}
