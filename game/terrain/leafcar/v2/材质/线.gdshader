shader_type spatial;
render_mode unshaded,cull_front,ambient_light_disabled;
#include "res://town/relative.gdshaderinc"
#define OL(c) (OUTPUT_IS_SRGB?lin_hex(c):(c))
#include "颜色.gdshaderinc"   // 全游戏共用的换算（PR 740 共用/颜色和光线）

uniform float w=.00042;varying vec3 c;uniform vec3 pal[8]:source_color;
void vertex(){vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;float ds=distance(p,CAMERA_POSITION_WORLD);c=COLOR.rgb;if(UV2.x>.5)c=(OUTPUT_IS_SRGB?hex_lin(pal[int(UV2.x+.5)-1]):pal[int(UV2.x+.5)-1]);VERTEX+=NORMAL*clamp(w*ds,.0005,.012);POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
void fragment(){ALBEDO=OL(c*vec3(.26,.225,.225)+vec3(.010,.008,.009));}
