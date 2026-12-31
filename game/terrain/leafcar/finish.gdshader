shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, cull_back;
#include "res://town/station/shaders/light.gdshaderinc"

// All positions, including the grain and wheel splash, are in the closed
// car's frame. Attached pieces retain their finish when hinged or spun.
// UV.x: enamel, moulded parts, upholstery, rubber, metal, lamp, wood,
// cloth, leather. UV.y: lamp group + 10 for cabin-facing surfaces.
uniform vec4 fleet_paint : source_color = vec4(0.0);
uniform vec4 lamps = vec4(0.0);
uniform vec2 blink = vec2(0.0);
uniform vec3 mud : source_color = vec3(.64,.59,.51);
uniform float mud_h = .30;
uniform float mud_a = .55;
uniform vec3 wheels = vec3(1.08,-1.05,.285);
uniform vec3 part_at = vec3(0.0);
uniform float is_wheel = 0.0;
// The fleet uses UV2 for rigid components, preserving one opaque draw per car.
// Leaf's articulated sample still uses separate child nodes.
#include "res://terrain/leafcar/shuttle.gdshaderinc"
uniform bool road_model = false;
uniform bool coachbuilt = false;
uniform vec3 axles[3];
uniform int axle_count = 0;
uniform vec3 steering_at;
uniform bool shuttle=false;
uniform vec2 gate_centres;
uniform int seat_count=0;
uniform vec2 seat_feet[20];
uniform float cabin_half_width;
uniform float cabin_half_length;
uniform vec2 wheel_pose = vec2(0.);
varying vec3 tyre_local;

vec3 roll_wheel(vec3 v, float spin, float steer) {
	float c=cos(spin), s=sin(spin);
	vec3 a=vec3(v.x, c*v.y-s*v.z, s*v.y+c*v.z);
	c=cos(steer); s=sin(steer);
	return vec3(c*a.x+s*a.z,a.y,-s*a.x+c*a.z);
}

varying vec3 cp;
varying vec3 local_n;
varying vec3 world_n;
varying vec3 to_eye;
varying flat vec2 id;
// A wheel arch or door return joins outside to inside across a single
// strip of triangles. Only the material and lamp indices are discrete.
varying float inside;
varying float side;
varying float shine;

float hash_leaf(vec2 p) {
	vec3 q=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
	q+=dot(q,q.yzx+19.19);
	return fract((q.x+q.y)*q.z);
}

float tooth(vec2 p) {
	vec2 f=fract(p), t=f*f*(3.-2.*f);
	vec2 i=floor(p);
	return mix(mix(hash_leaf(i),hash_leaf(i+vec2(1.,0.)),t.x),
	           mix(hash_leaf(i+vec2(0.,1.)),hash_leaf(i+1.),t.x),t.y);
}

float shoulder(float z) {
	return .789+.010*z+.006*z*z;
}

void vertex() {
	cp=VERTEX+part_at;
	local_n=NORMAL;
	id=vec2(UV.x,mod(UV.y,10.));
	inside=step(9.5,UV.y);
	side=0.;
	vec3 n=NORMAL;
	tyre_local=vec3(0.);
	if(road_model && UV2.x>3.5) {
		vec3 axis=coachbuilt?vec3(0.,.49688,.86782):normalize(vec3(0.,.15,.103));
		vec3 pivot=steering_at;
		vec3 d=VERTEX-pivot;
		float c=cos(wheel_pose.y*4.), s=sin(wheel_pose.y*4.);
		VERTEX=pivot+d*c+cross(axis,d)*s+axis*dot(axis,d)*(1.-c);
		n=n*c+cross(axis,n)*s+axis*dot(axis,n)*(1.-c);
	} else if(road_model && UV2.x<-.5) {
		VERTEX+=shuttle_slide(UV2);
	} else if(road_model && UV2.x>.5) {
		int joint=clamp(int(UV2.x+.5),1,3);
		vec3 hub=axles[joint-1];
		hub.x*=UV2.y;
		vec3 d=VERTEX-hub;
		tyre_local=d/max(.05,hub.y);
		float steer=joint==axle_count ? wheel_pose.y : 0.;
		VERTEX=hub+roll_wheel(d,wheel_pose.x,steer);
		n=roll_wheel(n,wheel_pose.x,steer);
	}
	if(!road_model && UV.x<.5 && inside<.5 && is_wheel<.5) {
		// A shallow, continuous rolled return. Preserve arches, window
		// recesses, bonnet and the stronger normals on the actual end caps.
		side=smoothstep(.60,.745,abs(cp.x))*smoothstep(.51,.92,n.x*sign(cp.x));
		side*=smoothstep(.31,.51,cp.y)*(1.-smoothstep(.93,1.075,cp.y));
		side*=1.-smoothstep(1.14,1.51,abs(cp.z));
		float dy=cp.y-shoulder(cp.z);
		float slope=-.14+.16*smoothstep(-.45,-.19,dy)+.42*smoothstep(-.045,.139,dy);
		float turn=.093*cp.z+.15*sign(cp.z)*smoothstep(.89,1.45,abs(cp.z));
		n=normalize(mix(n,normalize(vec3(sign(cp.x),slope,turn)),.79*side));
	}
	world_n=normalize(MODEL_NORMAL_MATRIX*n);
	to_eye=(CAMERA_POSITION_WORLD-MODEL_MATRIX[3].xyz)-mat3(MODEL_MATRIX)*VERTEX;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}

// Fine road film on sills. The rearward fan is tallest just behind each
// tyre. Its edge dissolves into the paint. No mud on window frames or rims.
float road_film(vec3 p,vec3 n,float ao,float pixel) {
	if(inside>=1. || mud_a<=0.)return 0.;
	if(is_wheel>.5) {
		float radial=length((p-part_at).yz)/max(.01,wheels.z);
		return .037*mud_a*smoothstep(.70,1.,radial)*(.55+.45*ao);
	}
	if(p.y>mud_h+.34)return 0.;
	vec2 behind=p.z+wheels.xy;
	vec2 band=(behind-.36)/vec2(.24,.25);
	float wake=max(exp(-band.x*band.x),exp(-band.y*band.y));
	wake*=smoothstep(.53,.75,abs(p.x));
	vec2 u=vec2(p.z+.61*abs(p.x),p.y-.14*p.z);
	float streak=tooth(u*vec2(6.,52.));
	float breakup=tooth(u*vec2(23.,108.));
	float height=mud_h+.133*wake+.049*(streak-.5);
	float film=1.-smoothstep(height-.135,height+.129,p.y);
	film*=.75+.36*(streak-.5)+(.5-breakup)*.28*(1.-smoothstep(.003,.012,pixel));
	return .167*(1.-inside)*mud_a*film*smoothstep(.21,.67,ao)*(1.-smoothstep(.25,.76,n.y));
}

// Local directional fibres are filtered before they approach pixel width.
float threads(float phase,float footprint) {
	return sin(phase)*(1.-smoothstep(1.25,3.1,footprint));
}

float switched(int bank,float x) {
	if(bank==1)return lamps.x;
	if(bank==2)return lamps.y;
	if(bank==4)return lamps.w;
	if(bank==3 || bank==5 || bank==6) {
		bool left=bank==5 || (bank==3 && x<0.);
		return max(lamps.z,left?blink.x:blink.y);
	}
	return 0.;
}

uniform vec2 fade_pair=vec2(1.,0.);
void fragment() {
	if(fade_pair.x<1.){
		float mask=fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));
		if((mask>=fade_pair.x)==(fade_pair.y<.5))discard;
	}

	vec3 n=normalize(world_n);
	vec3 eye=normalize(to_eye);
	vec3 base=COLOR.rgb;
	int kind=int(id.x+.5);
	// Match only the original sage enamel and its shaded returns.
	// White trim, lamps, glazing, wheel metal and upholstery stay untouched.
	if(kind==0 && fleet_paint.a>.5 && base.g>base.r*1.24 && base.g>base.b*1.08) {
		base=fleet_paint.rgb*clamp(base.g/.386,.28,1.45);
	}
	float ao=clamp(COLOR.a,0.,1.);
	float pixel=max(length(dFdx(cp)),length(dFdy(cp)));
	float rim=1.-clamp(dot(eye,n),0.,1.);
	float up=reflect(-eye,n).y;
	float corner=mix(.36,1.,smoothstep(.01,.79,ao));
	float external=(1.-inside)*smoothstep(.15,.79,ao);
	vec3 sky=day_sky*sky_c;
	vec3 earth=day_ground*ground_c;
	vec3 fill_light=shade_light(n);
	vec3 reflected=mix(earth,sky,smoothstep(-.32,.22,up));
	vec3 bounce=vec3(0.);
	float lightness=dot(base,vec3(.24,.66,.10));
	float direct=.54;
	float finish=1.;
	shine=0.;
	float dirt=0.;
	if(kind==0 || kind==1 || kind==3) {
		dirt=road_film(cp,local_n,ao,pixel);
		base=mix(base,mud*(.38+.56*lightness),dirt);
	}
	if(kind==0) {
		// Colour the sides by their height above the road, not by a
		// hard specular threshold. Keep a short, pale fold at the belt.
		float roll=cp.y-shoulder(cp.z);
		float spread=.009+pixel;
		float crest=smoothstep(-spread,.012+spread,roll)*(1.-smoothstep(.025,.083+pixel,roll));
		float under=smoothstep(-.14,-.035,roll)*(1.-smoothstep(-.035,.004,roll));
		float flap=side*(1.-smoothstep(1.03,1.31,cp.z));
		float side_lift=smoothstep(-.27,.088,roll);
		base=mix(vec3(lightness),base,1.13);
		base*=mix(vec3(1.),vec3(.86,.95,.924),external);
		base*=1.+flap*(.17*side_lift-.125*under-.087);
		corner=mix(corner,.88+.12*corner,.82*side);
		fill_light*=mix(vec3(.79,.90,1.03),vec3(1.08,1.075,.96),smoothstep(-.25,.68,n.y));
		float glancing=pow(rim,3.)*smoothstep(-.48,.31,n.y);
		float sheen=smoothstep(.02,.25,up)*(1.-smoothstep(.31,.86,up));
		bounce=reflected*external*(.009+.021*sheen+.045*glancing);
		bounce+=flap*crest*sky*vec3(.052,.058,.055);
		// Sky rolls away below the shoulder. The road gives back a
		// broad warm half-tone that fades at the undercut and arch.
		float lower=external*(1.-is_wheel)*(1.-smoothstep(.52,.80,cp.y));
		float return_edge=smoothstep(.30,.48,cp.y);
		base*=1.-lower*(.10+.27*(1.-return_edge));
		float lift=(1.-smoothstep(.45,.66,cp.y))*smoothstep(.27,.425,cp.y);
		bounce+=earth*vec3(.058,.035,.022)*lift*lower;
		direct=.403;
		finish=.54;
		shine=.075*external*(1.-dirt);
	} else if(kind==1) {
		// Satin trim. A softer edge than the pressed sheet metal.
		direct=.48;
		bounce=(.007+.017*rim*rim)*reflected*corner;
		finish=.84;
		shine=.025;
	} else if(kind==3) {
		// Rubber keeps a cool half-tone in the shade even below the arch.
		if(road_model && dot(tyre_local,tyre_local)>.001) {
			// Concentric sidewall bead and chevrons on the contact band.
			float radius=length(tyre_local.yz);
			float phase=atan(tyre_local.y,tyre_local.z)*48.+abs(tyre_local.x)*11.;
			float groove=smoothstep(.51,.8,cos(phase))*smoothstep(.90,.99,radius);
			float bevel=smoothstep(.002,.011,abs(radius-.79));
			base*=1.-(.26*groove+.18*(1.-bevel))*(1.-smoothstep(.003,.013,pixel));
		}
		base*=vec3(.88,.93,.99)*(1.+.22*is_wheel);
		bounce=(.006+.012*is_wheel+.014*rim*rim)*sky*corner;
		if(is_wheel>.5) {
			// The wall bows gently above the bead and rolls into
			// the shoulder. Both radii remain concentric as it turns.
			float r=length((cp-part_at).yz);
			float bead=smoothstep(.193,.213,r)*(1.-smoothstep(.22,.24,r));
			float wear=1.-smoothstep(.001,.004+pixel,abs(r-.245));
			float fade=1.-smoothstep(.001,.006,pixel);
			base*=.85+.20*bead+.25*wear*fade;
			bounce+=.013*sky*wear*fade;
		}
		direct=.50;
	} else if(kind==4 || (kind==5 && id.y<.5 && is_wheel>.5)) {
		// The bright bevel and the warm underside use the same sky and
		// street as the buildings. No mirror-white environment on chrome.
		float lip=smoothstep(-.16,-.035,up)*(1.-smoothstep(.02,.19,up));
		bounce=(.18+.29*lip+.12*rim)*reflected*(.19+base*.72)*corner;
		direct=.37;
		fill_light*=.82;
		finish=.37;
		shine=.24;
	} else if(kind==5) {
		int bank=int(id.y+.5);
		float on=clamp(switched(bank,cp.x),0.,1.);
		if(road_model && (bank==1 || bank==2)) {
			float signal=switched(3,cp.x);
			if(signal>0. && abs(cp.x)>.29) {
				base=mix(base,vec3(1.,.34,.025),signal);
				on=max(on,signal);
			}
		}
		if(shuttle && bank==4) {
			on=max(on,evening*.69);
			if(cp.y<.5) {
				// Amber while moving, mint only once the opening is walkable.
				base=mix(vec3(1.,.38,.065),vec3(.25,1.,.74),step(.9999,gate_open));
				on=max(on,smoothstep(.01,.18,gate_open));
			}
		}
		float cut=smoothstep(-.24,.03,up)*(1.-smoothstep(.035,.29,up));
		float lens=bank==0?.48:.27;
		fill_light*=lens;
		direct=.30;
		bounce=reflected*(.012+.055*cut+.062*rim*rim)*corner;
		bounce+=on*base*(bank==4?1.42:mix(2.65,.79,inside));
		finish=.44;
		shine=.078;
	} else {
		// Material 2 in the original car includes the dark varnished
		// wheel, tan bolsters and pale seat cloth. Kits can tag directly.
		bool timber=kind==6 || (kind==2 && base.r>.24 && base.g<.57*base.r && base.b<.52*base.g);
		bool leather=kind==8 || (kind==2 && !timber && base.r>.24 && base.g<.82*base.r);
		vec2 uv=vec2(cp.x+.73*cp.z,cp.y+.46*cp.z-.09*cp.x);
		if(timber) {
			float line=uv.y*382.+sin(21.*uv.x+7.*uv.y)*1.08+2.2*sin(uv.x*6.);
			float grain=.084*threads(line,382.*pixel)+.041*threads(2.3*line,880.*pixel);
			if(shuttle)grain*=.34;
			base*=1.+grain;
			bounce=reflected*(.012+.022*rim*rim)*corner;
			finish=.68;
			shine=.068;
		} else if(leather) {
			base*=1.+.079*(tooth(uv*264.)-.5)*(1.-smoothstep(.0015,.0045,pixel));
			bounce=reflected*(.058*pow(rim,2.6)+.009)*corner;
			finish=.79;
			shine=.046;
		} else {
			float grain=threads(1230.*uv.x,pixel*1230.)*threads(1620.*uv.y,pixel*1620.);
			base*=1.+.086*grain+.014*threads((uv.x+uv.y)*342.,pixel*432.);
			bounce=.07*rim*rim*base*sky*corner;
		}
		direct=.435;
		fill_light*=vec3(1.07,1.,.92);
	}
	if(shuttle) {
		// Share the same diffuse half-tones across the aisle and the body.
		// Keep instrument lights, indicator colours and the brake circuit intact.
		if(kind!=5) {
			base=mix(base,vec3(lightness),.10);
			fill_light+=sky*.042+earth*.038;
			shine*=.48;
			if(kind==4)bounce*=.64;
		}
		// Ground each seat without projecting a blob onto the step or the
		// street. The floor contact follows the measured pedestal positions.
		if(cp.y>.50 && cp.y<.529 && local_n.y>.8 && abs(cp.x)>.19 && abs(cp.x)<cabin_half_width) {
			float nearest=1.;
			for(int i=0;i<seat_count;i++) {
				vec2 d=cp.xz-seat_feet[i];
				nearest=min(nearest,dot(d,d));
			}
			float foot=1.-smoothstep(.012,.066,nearest);
			float shade=1.-smoothstep(.02,.32,nearest);
			base*=1.-.26*foot-.28*shade;
			bounce*=1.-.46*shade;
		}
		if(kind==7 || kind==6) {
			// Broad mottling remains legible beyond the fine grain of the
			// fabric. Anchor it to the coach so it stays still when moving.
			vec2 grain_uv=vec2(cp.x+.81*cp.z,cp.y+.41*cp.z);
			float nap=tooth(grain_uv*vec2(23.,30.))-.5;
			base*=1.+.066*nap*(1.-smoothstep(.009,.032,pixel));
			float fold=smoothstep(.96,1.18,cp.y)*(1.-smoothstep(1.38,1.61,cp.y));
			float seam=1.-smoothstep(.012,.085,abs(cp.y-1.046));
			if(kind==7) {
				base*=1.-.13*fold-.09*seam*(1.-abs(local_n.y));
				bounce+=.095*base*rim*sky;
			}
		}
	}
	if(shuttle && (evening>.001 || lamps.w>.001)) {
		// Keep the light pool inside the shell. The entry follows the
		// measured doorway on each model rather than an exterior point light.
		float aisle=1.-smoothstep(cabin_half_width-.125,cabin_half_width,abs(cp.x));
		float end=1.-smoothstep(cabin_half_length-.33,cabin_half_length-.118,abs(cp.z));
		float inward=smoothstep(.38,.65,cp.y)*(1.-smoothstep(2.53,2.6,cp.y));
		float wash=(.34+.49*max(local_n.y,0.))*max(evening,lamps.w);
		float pulse=.85+.15*cos(4.2*cp.z);
		bounce+=base*vec3(1.,.79,.52)*aisle*end*inward*wash*pulse;
		vec2 dz=abs(gate_centres-cp.z);
		float entry=(1.-smoothstep(.28,.88,min(dz.x,dz.y)))*smoothstep(.02,.88,gate_open);
		float tread=step(.15,cp.y)*(1.-smoothstep(.42,.65,cp.y))*max(local_n.y,0.);
		tread*=smoothstep(.12,.75,-cp.x/cabin_half_width);
		bounce+=(base+.055)*vec3(.99,.78,.48)*entry*tread*evening*1.37;
	}
	if(coachbuilt) {
		// Static contact shading from the Blender cab. Leave moving parts clear.
		corner=mix(.42,1.,smoothstep(.23,.96,ao));
		if(kind==0) {
			float shoulder_gloss=exp(-16.*abs(up-.18));
			bounce+=sky*(.018*shoulder_gloss+.035*rim*rim)*corner;
			finish=.39;
			shine=.14;
		} else if(kind==5 && id.y==1.) {
			// The lens reflects daylight even with the headlights off.
			bounce+=sky*(.13+.11*rim)*base;
		}
	}
	vec3 occluded=mix(vec3(.26,.245,.32),vec3(1.),corner);
	ALBEDO=base*direct*(.69+.31*corner);
	EMISSION=base*fill_light*occluded+bounce;
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	ROUGHNESS=finish;
}

void light() {
	float facing=dot(NORMAL,LIGHT);
	// Two connected planes in key light, soft wrap from local lamps.
	float ramp=smoothstep(.005,.37,facing);
	float broad=smoothstep(-.14,.84,facing);
	float pool=mix(ramp,broad,mix(.18,.74,ROUGHNESS));
	float edge=clamp(ATTENUATION,0.,1.);
	float visibility=LIGHT_IS_DIRECTIONAL ? mix(edge,smoothstep(.10,.89,edge),.58) : ATTENUATION;
	vec3 half_vector=LIGHT+VIEW;
	float half_cos=dot(NORMAL,half_vector)*inversesqrt(max(.0001,dot(half_vector,half_vector)));
	float spec=shine*(.62*smoothstep(.955,.995,half_cos)+.38*smoothstep(.994,.9998,half_cos));
	DIFFUSE_LIGHT+=pool*(.94+.14*broad+spec)*visibility*LIGHT_COLOR/PI;
}
