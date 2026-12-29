shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform int mode;
varying vec2 p;
#include "res://town/relative.gdshaderinc"

void vertex() {
	p = VERTEX.xz - vec2(11480.,3000.);
	POSITION = relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

void fragment() {
	float wash = texture(grain,p/46.).r;
	float icy = texture(grain,p/9.).r;
	float dust = texture(grain,p/3.).r;
	float drift = wash*.6+icy*.3+dust*.1;
	vec3 tint = COLOR.rgb;
	if (mode == 3) {
		// The two blue-grey pigments already follow tyre and boot impressions.
		// Frost catches on the track at intervals. Don't outline a parking box.
		float pressed = 1.-smoothstep(.67,.84,tint.r);
		float scuff = smoothstep(.42,.66,drift);
		tint = mix(tint,vec3(.87,.922,.98),pressed*(.065+.32*scuff));
		tint *= .94+.15*(drift-.5)+.045*(dust-.5);
		tint *= mix(vec3(.91,.967,1.),vec3(1.),smoothstep(.19,.71,wash));
		ROUGHNESS = .91-.19*pressed;
	} else {
		// Larger cut slabs for foot traffic, finer rough setts in the alleys.
		vec2 q = mat2(vec2(.974,-.2266),vec2(.2266,.974))*p;
		q *= mode == 1 ? vec2(3.12,4.86) : vec2(1.8,2.65);
		vec2 pixel = fwidth(q);
		float res = max(pixel.x,pixel.y);
		float close = 1.-smoothstep(.13,.65,res);
		q.x += .5*mod(floor(q.y),2.);
		vec2 inside = abs(fract(q)-.5);
		float edge = max(inside.x,inside.y)+.026*min(inside.x,inside.y);
		float blur = clamp(res*.49,.012,.14);
		float joint = smoothstep(.459-blur,.486+blur,edge)*close;
		float tone = fract(sin(dot(floor(q),vec2(11.21,67.421)))*3214.52);
		tint *= vec3(.93,.97,1.)*(.92+.18*(tone-.5)*close+.19*(drift-.5)-.23*joint);
		tint = mix(tint,vec3(.81,.85,.91),smoothstep(.57,.76,drift)*.43);
		// #740 Snow Eaves Lane, chalet 4630. The car uses the existing curb
		// recess. Grade the snow into the lane itself, never a floating quad.
		vec2 rel = p-vec2(2.,-95.5);
		if (mode==1 && dot(rel,rel)<63.) {
			vec2 at = mat2(vec2(.79182,.61075),vec2(.61075,-.79182))*rel;
			float bend = smoothstep(1.7,6.3,-at.x);
			float run = at.y+1.62*bend;
			float ice = smoothstep(-2.16,-.72,at.y+(wash-.5)*1.5);
			ice *= 1.-smoothstep(2.4,4.8,abs(at.x)+(icy-.5)*1.8);
			float frame = 1.-smoothstep(2.8,6.1,abs(at.x));
			float trace = 1.-smoothstep(.045,.147,abs(abs(run)-.91)+.042*(icy-.5));
			trace *= smoothstep(-6.7,-3.27,at.x)*(1.-smoothstep(1.55,1.98,at.x));
			vec3 film = mix(vec3(.715,.78,.83),vec3(.86,.87,.89),drift);
			tint = mix(tint,film,ice*(.62+.36*wash));
			tint = mix(tint,vec3(.485,.545,.595),trace*(.67+.23*icy)*frame);
		}
		ROUGHNESS = .73+.11*joint;
	}
	ALBEDO = pow(max(tint,vec3(.001)),vec3(2.13))*(mode==3?.43:.52);
	SPECULAR = .23;
}
