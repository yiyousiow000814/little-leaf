shader_type spatial;
#include "res://terrain/petals/dusk.gdshaderinc"
// 小叶镇: 0 glass leaf, 1 drop of milk glass. By day the sun shapes both, by night they shine as before.
// leaf COLOR: r 1 upper face, 0 lower face; g across 0..1; b along 0..1.   drop COLOR.r: height 0..1
render_mode cull_disabled, specular_disabled;
uniform int kind = 0;  uniform float power = 1.;
uniform vec3 leaf_top : source_color = vec3(.416,.690,.251);   // #6AB040
uniform vec3 leaf_low : source_color = vec3(.549,.749,.353);   // #8CBF5A
uniform vec3 leaf_deep : source_color = vec3(.220,.470,.235);  // #38783C
uniform vec3 drop_day : source_color = vec3(.949,.902,.808);   // #F2E6CE
uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
varying vec3 soak; // what the sun gives when it stands behind the blade
vec3 bump(vec3 n, vec3 p, float h){
	vec3 a = dFdx(p), b = dFdy(p); vec3 r1 = cross(b,n), r2 = cross(n,a); float d = dot(a,r1);
	return abs(d)<1e-16 ? n : normalize(abs(d)*n-sign(d)*(dFdx(h)*r1+dFdy(h)*r2));
}
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment(){
	vec3 n = normalize(NORMAL); float f = 1.-clamp(abs(dot(n,VIEW)),0.,1.); vec3 c; vec3 day;
	if(kind==0){
		float x = abs(COLOR.g*2.-1.), v = COLOR.b; float g = exp(-pow(v/(.62*power*power),2.))*exp(-x*x*.8);
		float w = (v-x*.32)*8.; float e = abs(fract(w)-.5)*2.; float wide = fwidth(w)*2.;
		float vein = smoothstep(.0,.16+wide,1.-e)*(1.-smoothstep(.55,1.,x)); vein = 1.-vein;            // 1 on a side vein
		vein *= (1.-smoothstep(.35,1.1,wide))*(1.-smoothstep(.75,1.,x)); float grain = texture(fibre,vec2(COLOR.g*.6,v*.9)).r;
		// night (2 Jan 2027): the whole blade is lit from inside. Honey beside the lamp, gold green on the way, leaf green at the tip; never dark, never white.
		float far = clamp(v*.86+x*x*.16,0.,1.);
		c = mix(vec3(1.02,.66,.235),vec3(.80,.62,.155),smoothstep(.16,.46,far)); c = mix(c,vec3(.44,.52,.120),smoothstep(.40,.74,far)); c = mix(c,vec3(.235,.385,.105),smoothstep(.70,1.,far));
		c *= (.86+.28*grain)*(1.-.16*smoothstep(.62,1.,x))*mix(1.,.94,COLOR.r);
		c = mix(c,c*vec3(1.34,1.30,1.22)+vec3(.05,.045,.015),vein);                                     // light runs out along the veins
		c *= 1.-.10*pow(f,2.);
		// day: deeper toward the base and the edge, light veins standing a little proud
		day = mix(leaf_low,leaf_top,COLOR.r); day = mix(day,leaf_deep,.55*(1.-smoothstep(.0,.38,v))+.28*smoothstep(.55,1.,x)); day *= .88+.24*grain;
		day = mix(day,mix(day,vec3(.80,.88,.50),.55),vein);
		NORMAL = bump(n,VERTEX,vein*.0022); soak = vec3(.62,.80,.16);
	} else {
		float h = COLOR.r; 
		// night: milk glass, cream in the middle, honey round the rim and at the foot, so its round form stays readable
		c = mix(vec3(1.62,1.24,.74),vec3(1.22,.76,.32),smoothstep(.30,1.,f)); c = mix(vec3(1.16,.70,.28),c,smoothstep(.0,.45,h)); c *= mix(1.,.90,smoothstep(.65,1.,h));
		day = mix(vec3(1.,.80,.50),drop_day,smoothstep(.05,.62,h)+.0); day = mix(day,vec3(.80,.90,.98),pow(f,2.2)*.55); soak = vec3(.55,.46,.32);
	}
	ALBEDO = day*(1.-lit); EMISSION = c*lit;
	if(kind==1){ vec3 r = reflect(-VIEW,n); EMISSION += (1.-lit)*(vec3(.16,.13,.08)+vec3(.55)*smoothstep(.90,.96,dot(r,normalize(vec3(-.45,.65,.62))))); }
	ROUGHNESS = .6;
}
void light(){
	float k = dot(NORMAL,LIGHT); float a = smoothstep(-.12,.42,k);
	DIFFUSE_LIGHT += LIGHT_COLOR/PI*ATTENUATION*(vec3(a*.92)+soak*smoothstep(.0,.7,-k)*.75);
}
