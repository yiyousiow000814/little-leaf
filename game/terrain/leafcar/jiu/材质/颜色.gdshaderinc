// 全游戏共用。色号都是 sRGB 的 #RRGGBB，进着色器只换算一次。
// source_color 的 uniform 和贴图，引擎已经处理，直接写 ALBEDO，不要再调用这里。
vec3 hex_lin(vec3 c){return mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));}
vec3 lin_hex(vec3 c){c=max(c,vec3(0.));return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(vec3(.0031308),c));}
// 手上的数是 sRGB（普通 vec3、写死的色号、按 sRGB 存的顶点颜色）
vec3 out_hex(vec3 c){return OUTPUT_IS_SRGB?c:hex_lin(c);}
// 手上的数是线性的（GLB 的顶点颜色、先在线性里算过的颜色）
vec3 out_lin(vec3 c){return OUTPUT_IS_SRGB?lin_hex(c):c;}
// 两层影子的光：void light(){ DIFFUSE_LIGHT+=two_tone(NORMAL,LIGHT)*ATTENUATION*LIGHT_COLOR/PI; }
float two_tone(vec3 n,vec3 l){return smoothstep(.02,.14,dot(n,l));}
