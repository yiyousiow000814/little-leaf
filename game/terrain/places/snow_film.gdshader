shader_type spatial;
// Loose snow along the streets of 雪山村庄. COLOR.a = how deep inside the snow
// (.5 at the swept edge), COLOR.r = stones below: setts 0, slabs .5, pavement 1.
// COLOR.g 0 = plain paving without joints, COLOR.b fades into the snow outside (snow_rim.py).
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
varying vec2 p;
#include "res://town/relative.gdshaderinc"

void vertex() {
	p = VERTEX.xz - vec2(11480.,3000.);
	POSITION = relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

void fragment() {
	float wash = texture(grain,p/17.).r;
	float icy = texture(grain,p/4.3).r;
	float dust = texture(grain,p/1.1).r;
	// The same stones as wetsetts.gdshader and snow_lane.gdshader.
	vec2 q = mat2(vec2(.974,-.2266),vec2(.2266,.974))*p;
	bool setts = COLOR.r < .25;
	q *= setts ? vec2(4.1,6.2) : (COLOR.r < .75 ? vec2(3.12,4.86) : vec2(1.8,2.65));
	vec2 pixel = fwidth(q);
	float close = (1.-smoothstep(.13,.65,max(pixel.x,pixel.y)))*step(.5,COLOR.g);
	q.x += .5*mod(floor(q.y),2.);
	vec2 cut = abs(fract(q)-.5);
	float joint = smoothstep(setts ? .37 : .41,.49,max(cut.x,cut.y))*close;
	float stone = fract(sin(dot(floor(q),vec2(12.98,78.2)))*43758.5);
	// Snow stays longest in the joints and on the lower stones.
	float depth = COLOR.a+(wash-.5)*.5+(icy-.5)*.42+(dust-.5)*.2;
	bool plain = COLOR.g < .5;
	if (plain) depth += (wash-.5)*.75+(texture(grain,p/41.).r-.5)*.5;
	float open = depth-.5+(stone-.5)*.13*close;
	float cover = smoothstep(-.02,.24,open);
	cover = max(cover,joint*smoothstep(-.42,-.05,open)*.8);
	cover *= smoothstep(0.,.1,COLOR.a);
	float thick = smoothstep(.1,.5,open);
	vec3 tint = mix(vec3(.80,.845,.90),vec3(.918,.945,.98),thick);
	tint *= .95+.13*(icy-.5)+.06*(dust-.5);
	ALBEDO = pow(tint,vec3(2.13))*.43;
	if (plain) {
		ALBEDO *= vec3(.87,.91,.95);
		cover *= smoothstep(0.,.9,COLOR.b+(icy-.5)*.5);
	}
	ALPHA = cover;
	ROUGHNESS = mix(.72,.92,thick);
	SPECULAR = .23;
}
