shader_type spatial;
render_mode cull_disabled,unshaded;
// 只用来投影子：往里缩一点，薄的皮也投得出实心的影子，自己身上又不会有麻点
uniform float inset=.016;
void vertex(){VERTEX-=NORMAL*inset;if(UV.y>19.5)VERTEX=vec3(0.,.5,0.);}   // 里面那层皮贴着外皮，不投影子
void fragment(){ALBEDO=vec3(0.);}
