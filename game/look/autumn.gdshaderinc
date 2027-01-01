// 树叶照隧道、房子同一份算法上色（B40、A11）。用在 look/leaf.gdshader 的 fragment()：
//   #include "res://house_11082/materials/anime_color.gdshaderinc"
//   leaf_color(COLOR.rgb 的原来色号, t.r, wn.y, ao, NEW_E, NEW_A);  EMISSION=NEW_E; ALBEDO=NEW_A;
// light() 里太阳那一支：DIFFUSE_LIGHT+=sun_part(NORMAL,LIGHT,ATTENUATION,LIGHT_COLOR,true,1.);
// tone 是色号（sRGB），不要先做 pow(c,2.2)，也不要再乘天光、lift 或别的亮度。
void leaf_color(vec3 tone,float grain,float up,float ao,out vec3 emission,out vec3 albedo){
	vec3 a=hex_lin(tone)*(.88+.24*grain)*mix(.90,1.06,.5+.5*up);
	vec3 sh=mix(shade_low,shade_sky,.5+.35*ao)*mix(.86,1.,ao);
	anime(a,sh,emission,albedo);
}
