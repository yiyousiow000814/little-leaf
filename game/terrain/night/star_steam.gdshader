shader_type spatial;
render_mode unshaded,blend_mix,cull_disabled,depth_draw_never,shadows_disabled;
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
uniform float evening;
void vertex() {
	vec3 offset=VERTEX;
	offset.x+=sin(TIME*.88+MODEL_MATRIX[3].x*.025+offset.y)*.15;
	vec3 centre=(VIEW_MATRIX*MODEL_MATRIX)[3].xyz;
	POSITION=PROJECTION_MATRIX*vec4(centre+offset,1.);
}
void fragment() {
	float wind=texture(grain,UV*.03+vec2(TIME*.003,TIME*.005)).r-.5;
	float cloud=texture(grain,UV*.015+vec2(wind*.01,TIME*.003)).r;
	float h=1.-UV.y;
	float thin=1.-smoothstep(.08,.52,length((UV-.5)*vec2(1.38,1.))+.24*wind);
	ALBEDO=mix(vec3(.83),vec3(.86,.57,.38),evening);
	ALPHA=thin*cloud*.32*smoothstep(1.6,5.,length(VERTEX))*smoothstep(0.,.18,h)*(1.-smoothstep(.65,1.,h));
}
