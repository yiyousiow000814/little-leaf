shader_type spatial;
// The warm shaft behind the slits: brightest in the middle, honey towards the ends.
render_mode cull_disabled, unshaded, shadows_disabled;
#include "res://terrain/petals/dusk.gdshaderinc"
 uniform sampler2D fibre : repeat_enable, filter_linear_mipmap; varying vec3 o; varying float q;
void vertex(){ lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD); POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX); o = VERTEX; q = COLOR.r; }
void fragment(){ float d = (q-.45)*2.9; float m = exp(-d*d); vec3 c = mix(vec3(.62,.20,.045),vec3(1.55,.92,.40),m)*(.9+.2*texture(fibre,o.xy*3.+o.z).r); ALBEDO = mix(vec3(.17,.11,.075)*(.6+.5*q),c,lit); }
