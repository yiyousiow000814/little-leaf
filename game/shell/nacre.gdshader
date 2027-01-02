shader_type spatial;
#ifdef LIGHT_PATCH
render_mode cull_disabled, unshaded, blend_add, depth_draw_never, shadows_disabled;
#else
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#endif

uniform int finish = 0;
uniform bool church = false;
uniform float night : hint_range(0.0, 1.0) = 0.0;
uniform float phase = 0.0;
uniform float shell_peak = 0.96;
uniform vec3 foot = vec3(0.0);
uniform vec3 side = vec3(1.0,0.0,0.0);
uniform vec3 outside = vec3(0.0,0.0,1.0);
uniform vec2 span = vec2(5.0,3.4);
uniform float reach = 4.0;
varying vec3 p;

void vertex() {
	vec3 delta = VERTEX - foot;
	p = vec3(dot(delta,side),delta.y,dot(delta,outside));
}

// All palettes and vertex dyes are authored in display RGB.
vec3 dye(vec3 c) {
	return pow(max(c, vec3(0.0)), vec3(2.2));
}

vec2 flecks(vec2 q) {
	vec3 a = fract(q.xyx * vec3(0.1031,0.11369,0.13787));
	a += dot(a, a.yzx + 19.19);
	return fract((a.xx + a.yz) * a.zy);
}

float wash(vec2 q) {
	vec2 ip = floor(q);
	vec2 t = fract(q);
	t = t*t*(3.0-2.0*t);
	return mix(mix(flecks(ip).x,flecks(ip+vec2(1,0)).x,t.x),
			mix(flecks(ip+vec2(0,1)).x,flecks(ip+vec2(1,1)).x,t.x),t.y);
}

vec3 amber(float r) {
	if (r<0.12) return vec3(0.95,0.35,0.36);
	if (r<0.23) return vec3(0.98,0.52,0.64);
	if (r<0.45) return vec3(1.0,0.58,0.33);
	if (r<0.62) return vec3(1.0,0.71,0.32);
	if (r<0.84) return vec3(1.0,0.84,0.49);
	if (r<0.94) return vec3(1.0,0.92,0.72);
	return vec3(1.0,0.71,0.76);
}

vec3 ocean(float r) {
	if (r<0.24) return vec3(0.19,0.34,0.72);
	if (r<0.49) return vec3(0.24,0.47,0.88);
	if (r<0.71) return vec3(0.36,0.67,0.97);
	if (r<0.86) return vec3(0.54,0.84,0.94);
	if (r<0.94) return vec3(0.57,0.45,0.86);
	return vec3(0.34,0.76,0.70);
}

// A cell gets a single colour keyed to its centre. Choose the colour family
// on much larger scales, following scalloped rings rather than white noise.
vec3 shard_colour(vec2 center, vec2 r, bool vault) {
	float a = atan(center.y, center.x + 0.0001);
	float radius = length(center);
	if (vault) {
		float ray = cos(12.0*a + 0.12*sin(2.0*radius));
		float arch = cos(2.5*radius - 1.25*ray);
		float heat = 0.6*ray + 0.35*arch + 0.22*(r.y-0.5);
		if(radius<1.02) return mix(vec3(1.0,0.78,0.38),vec3(1.0,0.97,0.81),r.x);
		if(radius<1.57) return amber(0.16+0.51*r.x);
		if(heat>0.36 || arch>0.95) return amber(0.10+0.79*r.x);
		if(heat>0.25 && radius>4.2) return amber(0.18*r.x);
		return ocean(clamp(0.72*r.x + 0.29*arch + 0.08,0.,1.));
	}
	float wave = cos(a*(6.0+floor(4.9*phase)) + phase*6.28);
	float edge = sin(11.6*radius - 0.86*wave + phase*4.4);
	float hot = church ? 0.24 : 0.77;
	hot += 0.22*edge + 0.13*wave + (phase-0.5)*0.24;
	if (!church) hot += 0.16 - 0.29*radius;
	if(r.y>=hot) return ocean(r.x);
	// Each window favours one shade of blush, honey or tangerine.
	float lot = fract(r.x+phase);
	float accent = fract(phase*5.0);
	float tint = fract(lot*9.0);
	if(!church && tint<0.38) {
		if(accent<0.32) return amber(0.125+0.24*tint);
		if(accent<0.65) return amber(0.60+0.77*tint);
		return amber(0.235+0.74*tint);
	}
	return amber(lot);
}

// Warped Voronoi with the two nearest sites retained. Their bisector gives
// a thin metal seam independent of the varying size of individual shells.
vec3 mosaic(vec2 xy, float softness, bool vault) {
	vec2 unit = vault ? vec2(0.41,0.39) : vec2(clamp(span.x/15.6,0.17,0.43));
	vec2 origin = vault ? vec2(0.0) : vec2(0.0,span.y*0.23);
	vec2 skew = (xy-origin)/unit;
	skew += 0.17*sin(skew.yx*0.94 + 5.0*phase) + 0.25*sin(skew.yx*0.42);
	vec2 shift = vec2(23.21,67.85)*phase;
	vec2 q = skew + shift;
	vec2 tile = floor(q);
	vec2 a=vec2(5.0), b=vec2(5.0);
	float da=50.0, db=51.0;
	for(int i=-1; i<=1; i++){
		for(int j=-1; j<=1; j++){
			vec2 k = tile+vec2(float(i),float(j));
			vec2 d = k + 0.084 + 0.832*flecks(k) - q;
			float dd = dot(d,d);
			if(dd<da) {
				b=a; db=da;
				a=d; da=dd;
			} else if(dd<db) {
				b=d; db=dd;
			}
		}
	}
	vec2 site = q+a;
	vec2 r = flecks(floor(site)+13.18);
	vec2 center = (site-shift)*unit;
	if(!vault) center /= span*vec2(0.54,0.83);
	vec3 c = shard_colour(center,r,vault);
	float gap = (db-da)/max(0.06,2.0*length(b-a));
	float footprint = max(0.002,length(fwidth(skew)));
	float blur = 0.35*footprint + softness;
	float lead = 0.026 + 0.012*r.y;
	float fill = smoothstep(lead-blur,lead+blur,gap);
	float tiny = smoothstep(0.14,0.72,footprint);
	float ripple = length(a*vec2(0.93,1.18)+1.53*(r-0.5));
	float ripple_gain = 0.021*cos(33.0*ripple+9.0*r.x) + 0.026*sin(12.0*ripple);
	c *= 0.93 + 0.12*r.x + (1.0-tiny)*ripple_gain;
	c += 0.07*exp(-abs(gap-0.071)*39.0)*(1.0-tiny);
	vec3 line = vec3(0.17,0.14,0.17);
	vec3 piece = mix(line,c,mix(fill,0.91,tiny));
	vec3 distant = church ? vec3(0.48,0.58,0.79) : vec3(0.89,0.68,0.48);
	return mix(piece,distant,smoothstep(0.45,1.32,footprint));
}

#ifdef LIGHT_PATCH
void fragment() {
	float daylight = finish==3 ? 1.0-night : night;
	if(daylight<0.001) discard;
	float t = p.z*(finish==3 ? -1.0 : 1.0)/reach;
	vec2 uv = vec2(p.x/(0.79+0.52*t),t*span.y);
	float edge = abs(uv.x)/span.x;
	float limit = 1.0-smoothstep(0.32,0.50,edge);
	float fade = smoothstep(0.0,0.077,t)*(1.0-smoothstep(0.48,0.99,t));
	// The door interrupts the lower middle of the projected window.
	float door = length(vec2(uv.x,max(0.0,uv.y-1.54)));
	float aperture = mix(0.18,1.0,smoothstep(0.42,0.79,door));
	vec3 piece = mosaic(uv,0.085+0.17*t,false);
	ALBEDO = dye(piece)*(finish==3 ? 0.21 : 0.33);
	ALPHA = fade*limit*daylight*aperture;
}
#else

vec3 relief(vec3 n, vec3 pt, float h) {
	vec3 dx = dFdx(pt);
	vec3 dy = dFdy(pt);
	vec3 x = cross(dy,n);
	vec3 y = cross(n,dx);
	float det = dot(dx,x);
	return normalize(n-sign(det)*(dFdx(h)*x+dFdy(h)*y)/max(0.000001,abs(det)));
}

void fragment() {
	vec3 n = FRONT_FACING ? NORMAL : -NORMAL;
	NORMAL = n;
	float facing = abs(dot(n,VIEW));
	float range = length(VERTEX);
	float close = 1.0-smoothstep(15.0,46.0,range);
	vec2 st = vec2(p.x+0.67*p.z, p.y+0.12*p.z) + vec2(18.4,6.2)*phase;
	if(finish==0) {
		// Calcite laminae settle across the ribs in slender, wavering bands.
		float grain = wash(st*1.57);
		float flow = st.y + 0.084*grain + 0.052*sin(st.x*1.61+st.y*0.7);
		float lines = wash(vec2(st.x*1.36,flow*34.));
		float pores = wash(st*86.0);
		float seam = wash(vec2(st.x*4.1,flow*8.4));
		float old = smoothstep(0.61,0.87,grain*0.65+seam*0.35);
		// Small chalky infills cut across the old growth lines.
		float patch_field = 0.78*grain + 0.17*seam + 0.05*lines;
		float inlay = smoothstep(0.768,0.805,patch_field);
		float join = 1.0-smoothstep(0.,0.018,abs(patch_field-0.775));
		float fold = sin(flow*46.0+4.0*seam);
		float tone = 0.99+0.065*(grain-0.47)-0.035*old;
		tone += close*(0.071*(lines-0.50)+0.032*(pores-0.5)+0.011*fold);
		vec3 c = COLOR.rgb*vec3(1.,0.995,0.983)*tone;
		c *= mix(vec3(1.),vec3(0.98,0.946,0.894),old);
		c = mix(c,COLOR.rgb*vec3(1.01,1.015,1.022),inlay) * (1.-0.057*join*close);
		ALBEDO = dye(c);
		ROUGHNESS = 0.62+0.16*old;
		SPECULAR = 0.31;
		NORMAL = relief(n,VERTEX,close*(0.0017*lines+0.00047*pores+0.00056*fold));
		if(church && night>0.001) {
			float valley = max(max(COLOR.r,COLOR.g),COLOR.b) / max(0.05,shell_peak);
			float leak = 1.0-smoothstep(0.72,0.85,valley);
			vec3 gleam = mosaic(vec2(st.x*1.58,st.y*1.13),0.21,false);
			EMISSION = dye(gleam)*night*leak*leak*(0.16+0.54*seam);
		}
	} else if(finish==2) {
		vec3 piece = dye(mosaic(p.xy,0.0,false));
		float from_front = step(0.0,dot((MODEL_MATRIX*vec4(outside,0.)).xyz,
				(INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz));
		float light = mix(0.65,0.29,from_front);
		ALBEDO = piece*(1.0-night)*0.37;
		EMISSION = piece*mix(light,0.86,night);
		ROUGHNESS = 0.31;
		SPECULAR = 0.36;
	} else if(church && (finish==1 || finish==5)) {
		// Azimuthal projection wraps the rosette continuously from the
		// keystone to the spring of the arch without a vertical texture seam.
		vec2 v = p.xz*2.0/span;
		float r = max(0.0001,length(v));
		vec2 disk = v/r * (6.73*atan(r,max(0.0001,p.y/7.8)));
		vec3 jewel = dye(mosaic(finish==5 ? p.xz*0.87 : disk,finish==5 ? 0.16 : 0.0,true));
		if(finish==5) {
			ALBEDO = dye(COLOR.rgb)*0.57;
			EMISSION = jewel*mix(0.29,0.095,smoothstep(0.0,0.88,r));
			ROUGHNESS = 0.45;
		} else {
			ALBEDO = jewel*0.17;
			EMISSION = jewel*mix(0.44,0.55,night);
			ROUGHNESS = 0.33;
		}
	} else {
		// Pale pink, mint and blue shift with view direction, not time.
		float layer = wash(st*0.92) + 0.25*wash(st*4.6);
		float film = 6.3*facing + 5.8*layer + 0.51*st.y;
		vec3 pearl = vec3(0.926,0.895,0.87) + vec3(0.043,0.051,0.057)*cos(film+vec3(0.,2.05,4.18));
		vec3 base = dye(mix(pearl, COLOR.rgb, 0.17));
		ALBEDO = base*0.88;
		ROUGHNESS = 0.265;
		SPECULAR = 0.46;
		float wall = smoothstep(0.02,0.58,-p.z/reach);
		vec2 scattered = vec2(p.x*0.79+0.25*p.z,p.y*0.87-0.21*p.z);
		vec3 light = dye(mosaic(scattered,0.155,false))*wall;
		EMISSION = base*0.12 + light*mix(0.118,0.035,night);
	}
}
#endif
