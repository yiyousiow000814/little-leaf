// 树叶上色，第 2 版（2027-01-01）。整个地图的树都用这一份（A11）。用在 look/leaf.gdshader 的 fragment()：
//   #include "res://house_11082/materials/anime_color.gdshaderinc"   // 先有它
//   vec3 e,b; vec3 a=leaf_color(色号,t.r,wn.y,ao,e,b);
//   EMISSION=e; ALBEDO=lamp_albedo(a); sun_over=over(b,a);
// light() 里太阳那一支：DIFFUSE_LIGHT+=sun_over*sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,1.);
// tone 是色号（sRGB 0..1），不要先做 pow(c,2.2)，也不要再乘天光、lift、directional_gain 或别的亮度。
// grain：叶子贴图的深浅 0..1。up：叶子朝上多少 -1..1。ao：树冠外面 1，里面和底下 0。
uniform vec3 leaf_shade=vec3(.55,.57,.62);   // 没晒到还剩多少光。叶子薄，会透光，所以比墙亮
uniform vec3 leaf_top=vec3(1.10,1.06,.97);   // 树冠顶上，偏暖
uniform vec3 leaf_low=vec3(.84,.88,.92);     // 树冠底下，偏冷
uniform float leaf_inside=.72;               // 树冠里面还剩多少，深浅靠它
vec3 leaf_color(vec3 tone,float grain,float up,float ao,out vec3 emission,out vec3 sunlit){
	float u=smoothstep(.12,.92,.5+.5*up);
	vec3 a=hex_lin(tone)*(.90+.20*grain)*mix(leaf_low,leaf_top,u)*mix(leaf_inside,1.,smoothstep(.2,.8,ao));
	vec3 d=a*leaf_shade*mix(.92,1.06,u)*day_sky;
	vec3 s=before_tonemap(d),l=before_tonemap(max(a*lit_k*sun_k,d));
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);l=lin_hex(l);
#endif
	sunlit=max(l-s,vec3(0.));emission=s;
	return a;
}
// 远处的树林（terrain/groves.gdshader 那种 unshaded 的）：c 是想在屏幕上看到的颜色（sRGB），用它代替最后的 pow(...,2.2)
vec3 far_leaf(vec3 c){
	vec3 s=before_tonemap(hex_lin(c)*day_sky);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	s=lin_hex(s);
#endif
	return s;
}
