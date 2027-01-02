shader_type spatial;
render_mode cull_disabled;

uniform sampler2D pbr : filter_nearest, repeat_disable;
uniform sampler2DArray prints : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 shop_light=vec4(0.);
uniform float pipe_extension = 0.0;
uniform bool station_boards = false;
uniform float pipe_height = 2.6;
varying flat int material_row;
varying vec4 panel;
varying vec3 local;
varying vec3 source_normal;

#include "res://town/relative.gdshaderinc"

void vertex() {
	material_row = int(UV2.x + 0.5);
	panel = CUSTOM0;
	local = VERTEX;
	source_normal = NORMAL;
	if (VERTEX.y > pipe_height - 0.001) {
		VERTEX.y += pipe_extension;
	}
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

float grain(vec2 p) {
	float offset = .044*sin(p.x*6.2+p.y*17.)+.023*sin(p.x*14.-p.y*31.);
	float bands = (p.y + .12*offset)*192.;
	float soft = 1.-smoothstep(.003,.019,fwidth(p.y));
	float fiber = .47*sin(bands)+.26*sin(2.7*bands+offset*32.)+.27*sin(4.6*bands-p.x*6.4);
	return soft*fiber+.35*sin(.36*bands+.4*sin(p.x*4.));
}

// Emissive glass in the 31 × 22 cm iron stove. Keep the frame dark
// and let the embers and tongues of flame share a soft, unlooped current.
vec3 hearth(vec2 p) {
	float t = TIME;
	float x = p.x+.031*sin(t*1.52+7.*p.y)+.024*sin(12.*p.y-2.23*t);
	float flame = .0;
	for (int i=0;i<5;i++) {
		float k = float(i);
		float h = .39+.15*sin(2.621*k+.7*t)+.09*sin(2.74*t+k*2.27)+.22*sin(k*.79);
		float c = .13+k*.181+.041*sin(2.8*k+1.8*t)*p.y;
		float shape = abs(x-c)/(.115*(1.-p.y*.74)) + p.y/h;
		flame = max(flame,1.-smoothstep(.52,1.18,shape));
	}
	float coal = .62+.21*sin(x*43.+2.3*t)+.17*sin(x*25.-t);
	float hot = max(flame,coal*(1.-smoothstep(.11,.29,p.y)));
	float edge = smoothstep(.022,.108,min(min(p.x,1.-p.x),min(p.y,1.-p.y)));
	return mix(vec3(.012,.008,.005),mix(vec3(.23,.035,.008),vec3(1.,.42,.056),hot)+vec3(.08,.35,.14)*hot*hot,edge);
}

// B65 proof: source_color texture sample uses the renderer colour space.
vec3 b65_emission_factor_srgb(vec3 c) {
    vec3 lo = c * 12.92;
    vec3 hi = 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055;
    return mix(lo, hi, step(vec3(0.0031308), c));
}
void fragment() {
	vec4 base = texelFetch(pbr, ivec2(0, material_row), 0);
	vec4 kind = texelFetch(pbr, ivec2(1, material_row), 0);
	vec4 glow = texelFetch(pbr, ivec2(2, material_row), 0);
	// GLB factors are linear on both backends. Compatibility samples the
	// print in display space whereas Forward+ converts source_color itself.
	vec4 print_color = texture(prints,vec3(UV,max(0.,kind.x)));
	bool board=station_boards && (material_row==31 || material_row==49 ||
		material_row==8201 || (material_row>=8306 && material_row<=8308) || material_row==5772);
	if (board) {
		// Last mip = mean dye. The face-local long axis supplies continuous grain below.
		print_color=textureLod(prints,vec3(UV,max(0.,kind.x)),12.);
	}
	vec3 b65_source_print = print_color.rgb;
	if (kind.x >= 0.) {
		if (OUTPUT_IS_SRGB) print_color.rgb = pow(print_color.rgb,vec3(2.2));
		base *= print_color;
	}
	vec3 tint = base.rgb;
	vec3 n = normalize(NORMAL);
	float rim = 0.;
	float wear = 0.;
	float shade = smoothstep(.0,.17,local.y);
	float fade = 1.-smoothstep(5.,15.,length(VERTEX));
	if (panel.z>0. && panel.w>0.) {
		vec2 p = panel.xy;
		vec2 size = panel.zw;
		vec2 side = min(p,size-p);
		float r = clamp(min(size.x,size.y)*.115,.0012,.008);
		vec2 turn = (1.-smoothstep(vec2(.0),vec2(r),side))*sign(p-.5*size);
		// Tangents align with the piece, even on a rotated chair or door.
		vec2 u = dFdx(p);
		vec2 v = dFdy(p);
		vec3 sx = dFdx(VERTEX);
		vec3 sy = dFdy(VERTEX);
		vec3 tx = sx*v.y-sy*u.y;
		vec3 ty = sy*u.x-sx*v.x;
		float det = u.x*v.y-v.x*u.y;
		if (abs(det)>1.e-12) {
			vec3 roll = (tx*turn.x+ty*turn.y)/det;
			n = normalize(n+.72*fade*roll);
		}
		rim = max(abs(turn.x),abs(turn.y))*fade;
		if (kind.x>=0. && kind.y<.2 && kind.z>.63) {
			vec2 axis = size.x>=size.y ? p : p.yx;
			float g = grain(axis+vec2(local.y*.06,UV.y*.025));
			tint *= 1.+g*(board?.175:.105)*fade;
			wear = g*.056;
		}
		tint = mix(tint,tint*.83+vec3(.135,.095,.051),.44*rim);
	} else if (panel.z<-.5) {
		// Colour develops unevenly across individual fruit. Never use the
		// camera or world position so the pattern travels with the crate.
		vec3 q = normalize(source_normal);
		float seed = panel.w;
		float mottling = .58*sin(15.*q.x+seed)*sin(q.y*19.+q.z*7.)+.42*sin(8.*q.z+seed);
		float top = smoothstep(.87,.999,q.y);
		tint *= vec3(1.+sin(seed)*.13,1.+cos(seed)*.105,1.)*(.9+.16*q.y+.093*mottling);
		if (panel.z< -1.5) {
			float lines = sin(atan(q.z,q.x)*10.+seed+q.y*1.7+.4*mottling);
			tint *= 1.-.31*smoothstep(.18,.78,lines);
		}
		tint = mix(tint,vec3(.145,.076,.022),top*.7);
	}
	tint *= mix(.76,1.,shade);
	tint *= mix(.90,1.,smoothstep(-.88,.34,source_normal.y));
	// Soften bright tops, preserve the source gloss and give unreflected
	// dark metals a small painted sky reflection.
	tint /= 1.+.28*tint;
	if (OUTPUT_IS_SRGB) {
		tint *= .84-.14*smoothstep(.35,.81,max(tint.r,max(tint.g,tint.b)));
	}
	float fresnel = pow(1.-clamp(dot(n,VIEW),0.,1.),2.);
	vec3 reflection = kind.y*(.12+.22*fresnel)*sqrt(tint)*vec3(.81,.91,1.);
	NORMAL = n;
	if (kind.w<.5 && glow.r>.6 && abs(panel.z-.31)<.002 && abs(panel.w-.22)<.002 && source_normal.z>.99) {
		glow.rgb = hearth(vec2(panel.x/panel.z,1.-panel.y/panel.w));
		tint = glow.rgb*.21;
	}
	ALBEDO = OUTPUT_IS_SRGB ? pow(tint,vec3(1./2.2)) : tint;
	ROUGHNESS = clamp(kind.z+wear-.07*rim,.08,1.);
	METALLIC = kind.y;
	vec3 b65_glow = glow.rgb;
	if (kind.w==1.0) {
		b65_glow = (OUTPUT_IS_SRGB ? b65_emission_factor_srgb(glow.rgb) : glow.rgb) * b65_source_print;
	}
	EMISSION = b65_glow*glow.a+(OUTPUT_IS_SRGB ? pow(reflection,vec3(1./2.2)) : reflection);
	// Warm indirect light falls away from the street and display lamps.
	// Use world position to keep the light still as the camera moves.
	if(shop_light.w>0.) {
		vec3 room=(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz-shop_light.xyz;
		float depth=abs(room.x);
		float fade=(1.-smoothstep(4.7,7.,depth))*shop_light.w;
		float bounce=(.34+.66*smoothstep(.04,1.8,room.y))*(1.-.55*smoothstep(2.3,5.5,depth));
		vec3 dye=ALBEDO;
		vec3 reflected=OUTPUT_IS_SRGB ? vec3(.77,.636,.48) : vec3(.78,.52,.32);
		vec3 lamp=OUTPUT_IS_SRGB ? vec3(1.,.788,.529) : vec3(1.,.584,.242);
		ALBEDO*=mix(vec3(1.),reflected,fade);
		EMISSION+=fade*dye*lamp*bounce*(OUTPUT_IS_SRGB?.43:.30);
	}
#ifdef TRANSLUCENT
	// Integrate the tiny highlight of curved glass over the pixel footprint.
	// Flat panes keep the original finish. Only broaden the reflection on
	// the curved surface, preserving the transmission and tint.
	vec3 dx = dFdx(n);
	vec3 dy = dFdy(n);
	float variance = min(.12,.42*(dot(dx,dx)+dot(dy,dy)));
	ROUGHNESS = pow(min(1.,pow(ROUGHNESS,4.)+variance),.25);
	ALPHA = base.a;
#endif
}
