shader_type spatial;
render_mode diffuse_lambert_wrap, cull_disabled;

// Metres in a world-space frame tangent to the face. No UVs or shared atlas required.
uniform int surface : hint_enum("Stone", "Limewash", "Clay", "Reed", "Oak") = 0;
uniform bool modeled = false;
uniform vec4 tint : source_color = vec4(1.0);
varying vec3 world;
varying vec3 face;
varying vec3 local;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	face = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	local = VERTEX;
}

float seed(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973));
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float wash(vec2 p) {
	vec2 i = floor(p);
	vec2 u = fract(p);
	u = u * u * (3.0 - 2.0 * u);
	return mix(mix(seed(i), seed(i + vec2(1,0)), u.x),
		mix(seed(i + vec2(0,1)), seed(i + 1.0), u.x), u.y);
}

// Low-slope relief from derivatives in view space, so rotated walls need no tangents.
vec3 relief(vec3 p, vec3 n, float height) {
	vec3 a = dFdx(p);
	vec3 b = dFdy(p);
	vec3 u = cross(b, n);
	vec3 v = cross(n, a);
	float det = dot(a, u);
	vec3 slope = (u * dFdx(height) + v * dFdy(height)) / max(abs(det), 1.e-10);
	return normalize(n - sign(det) * slope * inversesqrt(1.0 + 1.6 * dot(slope,slope)));
}

void fragment() {
	vec3 normal = normalize(face);
	vec3 right = vec3(1.,0.,0.);
	if (length(normal.xz) > .001) {
		right = normalize(vec3(normal.z,0.,-normal.x));
	}
	vec2 p = vec2(dot(world,right),dot(world,cross(normal,right)));
	// Relief follows the modeled courses even when the entire roof is rotated.
	if (modeled) {
		p = vec2(local.x, local.y * .55 - abs(local.z) * .835);
	}
	float sample_size = max(length(dFdx(p)), length(dFdy(p)));
	float fine = 1.0 - smoothstep(.006, .035, sample_size);
	float middle = 1.0 - smoothstep(.035, .18, sample_size);
	float cloud = wash(p * 1.37) * .69 + wash(p * 4.08) * .31;
	float brush = wash(p * 9.2 + 2.73);
	float grain = wash(p * 46.7);
	float dust = wash(p * 138.);
	vec3 c = vec3(1.);
	float h = 0.;
	float rough = .91;
	// Mineral deposits and sheltered runoff vary continuously over joined wall panels.
	// There is no assumed ground height or bounding box for the building.
	float bloom = 0.;
	float rinse = 0.;
	if (surface < 2) {
		float wet = wash(p * vec2(1.7,.71) + .18 * brush + vec2(6.7,1.2));
		float path = wash(p * vec2(16.,1.6) + vec2(.56*cloud,.21*grain));
		rinse = smoothstep(.46,.83,wet) * smoothstep(.34,.77,path) * (1. - abs(normal.y));
		float powder = .51*cloud + .25*brush + .16*grain + .08*dust;
		bloom = smoothstep(.612,.745,powder) * middle;
	}
	if (surface == 0) {
		// Hand-dressed blocks with wandering bed joints and unequal widths.
		vec2 q = p + vec2(.023 * (brush - .5), .032 * (cloud - .5));
		q += .011 * vec2(grain - .5, brush - .5);
		q.y += .029 * sin(q.y * 5.32);
		float row = floor(q.y / .325);
		float span = mix(.395, .643, seed(vec2(row, 9.)));
		vec2 cell = vec2(q.x / span + seed(vec2(row, 5.)) * 4., q.y / .325);
		// Shift adjoining vertical joints together, leaving varied block lengths.
		cell.x += .142*sin(2.763*cell.x+row*4.11) + .016*sin(cell.y*5.3+row);
		vec2 id = floor(cell);
		vec2 uv = fract(cell) - .5;
		float tone = seed(id);
		float radius = mix(.039, .108, seed(id + 23.1));
		vec2 corner = abs(uv) * vec2(span,.325) - .5 * vec2(span,.325) + radius;
		float edge = radius - length(max(corner, vec2(0.))) - min(max(corner.x,corner.y),0.);
		float pock = smoothstep(.697,.912,grain+.16*(dust-.5)) * fine;
		edge -= pock*.011;
		float joint = smoothstep(.006, .016 + .3 * sample_size, edge);
		float bevel = smoothstep(.006, .041, edge);
		vec3 stone = mix(vec3(.41,.297,.204),vec3(.764,.639,.448),tone);
		stone = mix(stone,vec3(.536,.46,.362),.42 * seed(id + 14.8));
		stone *= .89 + .16 * cloud + .072 * brush;
		stone *= 1.0 + middle * (.098 * (1. - bevel) - .064 * uv.y);
		vec3 lime = vec3(.39,.30,.213) * (.89 + .23 * grain);
		c = mix(lime,stone,mix(.89,joint,middle));
		c *= 1. + fine * (.145 * (grain - .5) - .18 * smoothstep(.75,.93,dust));
		float shell = smoothstep(.827,.952,dust+.08*brush) * fine;
		c = mix(c,vec3(.898,.779,.567),.278*bloom+.135*shell);
		c *= 1. - .062*rinse - .089*pock;
		h = .012 * bevel + .0037 * brush + .0012 * grain * fine - .0016*pock;
	} else if (surface == 1) {
		// Chalk, warm sand and short curved trowel marks.
		vec2 q = vec2(.87 * p.x + .49 * p.y, .87 * p.y - .49 * p.x);
		float strokes = wash(q * vec2(7.,21.) + cloud * 2.);
		float skim = wash(vec2(q.x-q.y,q.x+q.y) * vec2(2.5,6.5)+.24*brush);
		// Raised edges left by a thin second coat over sandy plaster.
		float patch = .41*skim + .32*cloud + .14*brush + .09*grain + .04*dust;
		float exposed = smoothstep(.681,.713,patch) * middle;
		float chalk = smoothstep(.652,.687,patch) * (1. - exposed) * middle;
		float pores = smoothstep(.74,.91,dust) * fine;
		c = mix(vec3(.773,.614,.417),vec3(.996,.872,.669),.23 + .66 * cloud);
		c = mix(c,vec3(.988,.916,.748),.44*bloom+.58*chalk);
		c = mix(c,vec3(.767,.574,.355)*(.94+.11*grain),.74*exposed);
		c *= 1. + middle * (.068 * (strokes - .5) + .083 * (brush - .5) + .134*(skim-.5));
		c *= 1. - vec3(.046,.067,.086)*rinse;
		c *= 1. + fine * (.048 * (grain - .5) - .078 * pores);
		h = .0031 * strokes + .0022 * brush + .0011 * (grain - pores) * fine;
		h += .0012*chalk - .0027*exposed + .0016*skim;
	} else if (surface == 2) {
		c = vec3(.564,.136,.066);
		if (!modeled) {
			vec2 cell = p / vec2(.272,.323);
			cell.y += .036 * wash(vec2(cell.x,cell.y*.38));
			vec2 uv = fract(cell);
			float arc = .5 - .5 * cos(6.2831853 * uv.x);
			float foot = uv.y + .099 * arc;
			float rim = smoothstep(.015,.075,fract(foot));
			float kiln = seed(vec2(floor(cell.x),floor(cell.y + .099 * arc)));
			c = mix(vec3(.399,.077,.049),vec3(.708,.209,.083),kiln);
			c *= 1. + middle * (.31 * (arc - .5) - .29 * (1. - rim) - .21 * fract(foot));
			h = arc * .038 + .017 * (rim - fract(foot));
		}
		c *= .92 + .145 * cloud + .077 * (brush - .5) + .066 * fine * (grain - .5);
		float firing = smoothstep(.61,.857,brush*.52 + cloud*.31 + grain*.17);
		c *= 1. + vec3(.133,.217,.263)*firing*middle;
		c = mix(c,vec3(.802,.422,.226),.13*smoothstep(.881,.979,dust+.043*brush)*fine);
		h += .0009 * grain * fine;
		rough = .763;
	} else if (surface == 3) {
		// Mostly continuous straw fibres, with only soft hints of courses.
		float u = p.x + .017 * wash(p*vec2(4.,2.7)) + .008 * sin(p.y*9.+p.x*5.);
		float bundle = wash(vec2(u * 19., p.y * 2.1));
		float straw = wash(vec2(u * 121., p.y * 5.6));
		float strand = wash(vec2(u * 237., p.y * 7.9));
		c = mix(vec3(.365,.201,.069),vec3(.734,.493,.202),.31 + .39 * cloud);
		c *= 1. + middle * .344 * (bundle - .5) + fine * (.44 * (straw - .5) + .181 * (strand - .5));
		float sunfade = smoothstep(.51,.83,.48 * bundle + .34 * brush + .18 * straw);
		c = mix(c,vec3(.818,.607,.312),.31*sunfade*middle);
		if (!modeled) {
			float band = fract(p.y * 3.1 + .22 * cloud + .092 * bundle);
			c *= 1. - middle * .101 * exp(-7. * band);
		}
		h = .0051 * bundle + .0016 * straw * fine;
	} else {
		float rings = wash(vec2(p.x * 2.6, p.y * 52. + cloud * 3.));
		c = vec3(.305,.134,.066) * (.9 + .21 * cloud + .172 * (rings - .5) * fine);
		h = .0007 * rings * fine;
	}
	if (modeled) {
		c *= COLOR.rgb;
	}
	vec3 n = FRONT_FACING ? NORMAL : -NORMAL;
	NORMAL = relief(VERTEX,n,h * middle);
	// Pigments above are linear. The compatibility renderer lights sRGB values.
	ALBEDO = (OUTPUT_IS_SRGB ? .76 * pow(max(c, vec3(0.)), vec3(.45455)) : c) * tint.rgb;
	ROUGHNESS = rough;
	SPECULAR = .23;
}
