shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
varying vec3 site;

#include "res://terrain/tunnels/light.gdshaderinc"
void vertex() {
	site = VERTEX;
}

void fragment() {
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
	vec3 tint = pow(COLOR.rgb, vec3(2.2));
	float mineral = sin(site.y * 3.8 + sin(site.x * 1.8 + site.z * 0.6)) * 0.024;
	float face = smoothstep(0.15, 0.38, COLOR.g);
	float ashlar = abs(fract(site.y / 0.47 + 0.28) - 0.5);
	float seam = 1.0 - smoothstep(0.004, 0.022 + fwidth(site.y), ashlar);
	float visible = 1.0 - smoothstep(0.014, 0.18, fwidth(site.y));
	ALBEDO = tint * (1.0 + mineral - 0.15 * seam * visible * face);
	ROUGHNESS = 0.91;
	EMISSION = tint * (COLOR.a * 2.1 + 0.09);
	illuminate(CAMERA_POSITION_WORLD,site,vec3(.20,.182,.147)*(1.+mineral-.28*seam*visible*face),ALBEDO,EMISSION);
	if(COLOR.a>.9) EMISSION=lamp_color*2.1;
}
