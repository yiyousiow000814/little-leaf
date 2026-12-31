shader_type spatial;
// Palm fan of beaten copper: every fold has its own row of holes, small at the hand, large at the rim.
render_mode cull_disabled;
#include "res://terrain/petals/dusk.gdshaderinc"
 uniform float n = 11.; uniform sampler2D fibre : filter_linear_mipmap, repeat_enable;
varying vec3 o; varying vec2 fan;
void vertex(){
    lit = brightness(INSTANCE_CUSTOM,MODEL_MATRIX[3].xyz,CAMERA_POSITION_WORLD);
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
     o = VERTEX; fan = COLOR.gb; }
float leafhole(vec2 p, vec2 s){ p /= s; return length(vec2(p.x*(1.+.35*p.y),p.y))-1.; }
void fragment(){
	float k = fan.x*n*2.; float x = fract(k)-.5; float v = fan.y; float row = v*8.5+.5*mod(floor(k),2.); float r = floor(row); vec2 p = vec2(x,fract(row)-.5);
	float hole = leafhole(p,vec2(.20+.05*sin(r*1.7),.34)); // slim leaves
	hole = min(hole,leafhole(vec2(abs(x)-.36,fract(row+.5)-.5),vec2(.055,.10)));
	if(v<.10||v>.955) hole = 1.;
	float w = fwidth(hole); float open = 1.-smoothstep(-w,w,hole);
	vec3 nn = normalize(NORMAL); float up = clamp((INV_VIEW_MATRIX*vec4(nn,0.)).y*.5+.55,0.,1.); float f = pow(1.-abs(dot(nn,VIEW)),2.5);
	float beat = texture(fibre,o.yz*3.7+o.x).r; float pat = smoothstep(.52,.72,texture(fibre,o.yz*1.3+.3).r);
	vec3 c = mix(vec3(.26,.10,.055),vec3(.62,.28,.13),up)*(.7+.6*beat); c = mix(c,vec3(.10,.27,.24),pat*.35);
	float g = COLOR.r*lit; float lip = smoothstep(.45,.0,hole);
	ALBEDO = c; ROUGHNESS = .5; METALLIC = .0; SPECULAR = .5;
	EMISSION = c*vec3(1.,.66,.32)*g*(2.6+1.2*beat)+vec3(1.,.55,.18)*lip*g*.75+vec3(.45,.45,.75)*f*.12;
	ALPHA = 1.-open; ALPHA_SCISSOR_THRESHOLD = .5;
}
