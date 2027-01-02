shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_disabled;
#include "res://town/relative.gdshaderinc"
#ifdef MAI_COLOUR
#include "res://look/palette.gdshaderinc"
#else
#include "res://terrain/places/mai_sun.gdshaderinc"
#endif
uniform sampler2DArray maps : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 pitch=vec2(1.);
uniform float joint=0.;
uniform vec4 grout : source_color;
uniform int course=0;
uniform bool eaves=false;
uniform bool tread=false;
uniform bool wheat_clay=false;
// Stable per-tile variation, independent of world position or camera motion.
float clay_seed(vec2 cell){
	vec3 h=fract(cell.xyx*vec3(.1031,.1030,.0973));
	h+=dot(h,h.yzx+33.33);
	return fract((h.x+h.y)*h.z);
}
uniform bool round_lip=false;
uniform bool painted=false;
uniform bool full_board=false;
#ifndef MAI_COLOUR
#define DD_SWITCH
#include "res://terrain/places/day.gdshaderinc"
#endif
varying vec3 p;
varying vec3 roof_w;
#include "res://terrain/places/roof_age.gdshaderinc"
varying vec3 face;
varying flat float bearing;
void vertex(){
	p=vec3(UV.x,UV2.x,UV.y);
	face=NORMAL;
	roof_w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	bearing=UV2.y;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	vec3 n=normalize(face);
	vec3 u=abs(n.y)>.998 ? vec3(cos(bearing),0.,sin(bearing)) : normalize(cross(vec3(0.,1.,0.),n));
	vec3 v=cross(n,u);
	vec2 st=vec2(dot(p,u),dot(p,v));
	if(eaves){
		// Choose a whole number of tiles at each course midpoint.
		float perimeter=p.z+bearing*(.5-fract(p.y/pitch.y))*pitch.y;
		st=vec2(p.x*max(1.,round(perimeter/pitch.x))*pitch.x,p.y);
	}
	vec2 q=st/pitch;
	// Count the outside course back from the sill so the leading joint wraps the riser.
	if(tread && abs(n.y)>.998)q.y=abs(q.y);
	vec2 aa=max(vec2(.0004),fwidth(st)*.56);
	if(eaves)aa.x=max(.0004,fwidth(p.x)*p.z*.56);
	if(course==1 || course==4)q.x+=.5*mod(floor(q.y),2.);
	if(full_board)q.x=.5;
	vec2 tile=floor(q);
	vec2 t=fract(q);
	vec2 d=(.5-abs(t-.5))*pitch;
	bool clay=wheat_clay && n.y>.5 && n.y<.99;
	float kiln=0.;
	if(clay){
		kiln=clay_seed(tile+vec2(37.,83.))-.5;
		// A subtly uneven lower edge on the 200 x 280 mm staggered tiles.
		d.y-=.008*kiln*(1.-t.y);
	}
	if(round_lip && t.y<.5){
		// Lower rounded corners on the original flat clay tiles only.
		float radius=.048;
		vec2 corner=max(vec2(radius)-d,vec2(0.));
		d.y=min(d.y,radius-length(corner));
	}
	if(course==3)d.y=12.;
	float seed=fract(dot(tile,vec2(.75488,.56984)));
	float wood=(course==2||course==0)?1.:0.;
	float rock=course==1?1.:0.;
	vec2 xy=st+wood*vec2(seed*37.1,seed*91.7);
	vec4 a=texture(maps,vec3(xy/3.,rock));
	vec4 far_tone=texture(maps,vec3(st.yx/18.9+.31,1.));
	float fade=1.-smoothstep(.045,.18,max(aa.x,aa.y));
	if(course>=4){
		// Suppress repeating edges before they become smaller than one pixel.
		vec2 fraction=aa/pitch;
		fade*=1.-smoothstep(.075,.39,max(fraction.x,fraction.y));
	}
	float piece=course==0?0.:.07;
	float lum=1.+((a.a-.5)*.62+(far_tone.a-.5)*.34)*(course>=3?.14:.53);
	lum*=1.+min(a.b-.5,0.)*.32;
	lum*=1.+piece*(fract(seed*7.31)-.5)*fade;
	if(course==5)lum=mix(1.,lum,.55);
	if(painted){
		float grain=sin(st.y*269.+seed*18.+sin(st.x*3.3+st.y*7.8)*1.83);
		lum=1.+.059*(seed-.5)*fade+.032*grain*exp(-aa.y*180.)+.086*(a.a-.5);
	}
	// Lift the deep reds of Wheat Hill's glazed clay in daylight, including
	// the matching ridge and fascia. Keep the owner's exported base colour.
#ifdef MAI_COLOUR
	vec3 col=hex_lin(COLOR.rgb)*lum;
#else
	vec3 col=pow(clamp(COLOR.rgb,vec3(0.),vec3(1.)),vec3(wheat_clay?1.56:2.2))*lum;
#endif
	if(clay){
		// Index the nearest nine tiles in an irregular cluster. The export
		// specifies counts, but does not locate individual replacements.
		float fresh=0.;
		if(bearing>.5 && max(abs(tile.x),abs(tile.y))<=1.){
			const int order[9]=int[9](8,2,5,4,1,7,9,3,6);
			fresh=step(float(order[int(tile.x)+1+3*(int(tile.y)+1)]),bearing);
		}
		float lap=1.-smoothstep(.0,.095,t.y);
		col*=1.+fade*(kiln*vec3(.20,.25,.28)+fresh*vec3(.26,.34,.37)-.14*lap);
	}
	vec3 bent=n-((a.r-.5)*u+(a.g-.5)*v)*(.08+.19*rock);
	if(course==5 || painted)bent=mix(n,bent,.25);
	if(course!=0){
		vec2 slab=smoothstep(.5*joint-aa,.5*joint+aa,d);
		float mask=(1.-slab.x*slab.y)*fade;
#ifdef MAI_COLOUR
		vec3 mortar=round_lip ? hex_lin(COLOR.rgb*.7) : (OUTPUT_IS_SRGB ? hex_lin(grout.rgb) : grout.rgb);
#else
		vec3 mortar=round_lip ? pow(max(COLOR.rgb,vec3(0.))*.7,vec3(2.2)) : grout.rgb;
#endif
		if(clay)mortar=mix(mortar,col*.56,.68);
		col=mix(col,mortar,mask*.91);
		vec2 bevel=sign(t-.5)*(1.-smoothstep(vec2(.0),vec2(joint*.7)+aa,d))*fade;
		bent+=(u*bevel.x+v*bevel.y)*(course==3?-.36:.31);
	}
	// 斜的面才是屋顶：墙砖是直的，石阶是平的，都不会进来
	if((course==4 || course==3) && n.y>.17 && n.y<.985){
#ifdef MAI_COLOUR
		vec3 base=hex_lin(COLOR.rgb);
#else
		vec3 base=pow(clamp(COLOR.rgb,vec3(0.),vec3(1.)),vec3(2.2));
#endif
		if(course==4){
			vec2 id;vec2 look=roof_tile(st,pitch,round_lip||clay?.27*pitch.x:.006,id);
			col=roof_age(base,roof_w,st,id,look.y)*look.x*(1.+(a.a-.5)*.10);
			bent=n-((a.r-.5)*u+(a.g-.5)*v)*.05;
		}else col=roof_age(col,roof_w,st,vec2(tile.x,0.),0.); // 铁皮、铜皮：只有一片一片的褪色
	}
	NORMAL=normalize(mat3(VIEW_MATRIX)*bent);
	if(dot(NORMAL,VIEW)<0.)NORMAL=-NORMAL;
	ROUGHNESS=course==3?.67:.87;
#ifdef MAI_COLOUR
	ALBEDO=out_lin(col);
#else
	ALBEDO=col*vec3(.34,.335,.33);
	if(OUTPUT_IS_SRGB)ALBEDO=pow(ALBEDO,vec3(.4545));
	if(leaf_town>0.){
		vec3 sun,shade;
		vec3 rgb=lin_hex(col);
		mai_pair(rgb*255.,rgb*vec3(167.,172.,201.),rgb*vec3(78.,95.,136.),1.,sun,shade);
		ALBEDO=mix(ALBEDO,sun,leaf_town*(1.-mai_cycle.y));
		EMISSION=shade*leaf_town;
	}
	DD_FINISH(col,n,1.,vec3(0.))
#endif
}
#ifdef MAI_LIGHT
void light(){
	float gain=LIGHT_IS_DIRECTIONAL ? two_tone(NORMAL,LIGHT) : max(0.,dot(NORMAL,LIGHT));
	DIFFUSE_LIGHT+=gain*ATTENUATION*LIGHT_COLOR/PI;
}
#endif
#if !defined(MAI_COLOUR) && !defined(MAI_LIGHT) && defined(DD_LIT)
void light(){DD_LIGHT(dd_burley(NORMAL,LIGHT,VIEW,ROUGHNESS)*ATTENUATION*LIGHT_COLOR/PI)}
#endif
