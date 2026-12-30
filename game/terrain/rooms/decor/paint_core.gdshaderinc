// The plan specifies paint mixing in display space. The GLB's COLOR_0
// is already linear, and the pattern images are masks, not sRGB albedos.
uniform vec3 c0;
uniform vec3 c1;
uniform vec3 c2;
uniform vec3 c3;
uniform int mode;
uniform bool sewn=false;
uniform int handwork=0;
uniform sampler2D art : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D weights : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float shine = 0.0;
uniform float metal = 0.0;
uniform float rough = 0.9;

varying vec3 dye;

vec3 linearize(vec3 c) {
	c=clamp(c,vec3(0.),vec3(1.));
	return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
}

#include "res://town/relative.gdshaderinc"

void vertex() {
	if(mode==4 && !sewn) UV.y=-VERTEX.y;
	dye=UV.x<.5 ? COLOR.rgb : linearize((UV.x<1.5?c1:(UV.x<2.5?c2:c3))*UV.y);
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}

// Finish under the supplied artwork. World dimensions come from the
// wall's own metres, independent of the house anchor and camera angle.
float dab(vec2 p) {
	vec2 cell=floor(p);
	vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
	vec4 h=fract(sin(dot(cell,vec2(23.38,73.41))+vec4(0.,23.38,73.41,96.79))*271.3);
	return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);
}

#ifdef TRANSLUCENT_JAR
uniform float opacity;
#endif

void fragment() {
#ifdef TRANSLUCENT_JAR
	ALPHA=opacity;
#endif
	vec3 color=dye;
	float alpha=1.;
	if (mode==1 || mode==2) {
		vec4 image=texture(art,UV);
		alpha*=image.a;
		vec3 ink=image.rgb;
		if(mode==2) {
			vec3 w=texture(weights,UV).rgb;
			ink=texture(base,UV).rgb+1.275*(c1*w.r+c2*w.g+c3*w.b);
		}
		color=linearize(ink);
	}
	if(mode==3) {
		vec3 w=texture(art,vec2(UV.x,clamp(UV.y,.002,.998))).rgb;
		color=linearize(c0*(1.-w.r-w.g-w.b)+c1*w.r+c2*w.g+c3*w.b);
		if(handwork!=0) {
			vec2 p=vec2(UV.x*3.,(1.-UV.y)*2.9);
			float near=1.-smoothstep(2.25,6.0,length(VERTEX));
			// The stipple is confined to the bare field, away from painted
			// motifs. 10–20 cm across, 4% between light and dark.
			float field=1.-smoothstep(.05,.76,w.x+w.y+w.z);
			float sponge=.68*dab(p*6.8)+.32*dab(p.yx*9.7);
			float trowel=dab(p*vec2(1.66,2.91)+vec2(.1*sin(p.y*8.),0.));
			color*=1.+near*field*(.04*(sponge-.5)+.013*(trowel-.5));
			if(handwork==2 && p.y<.88) {
				float fibres=dab(p*vec2(96.,2.2)+vec2(1.7*trowel,0.))-.5;
				color*=1.+.043*fibres*near*(1.-smoothstep(.005,.013,fwidth(p.x)));
			}
		}
	}
	if(mode==4) {
		color=linearize(UV.y<.8?c1:c2);
		if(sewn) {
			float hem=min(min(UV.x,1.-UV.x),min(abs(UV.y-.025),1.-UV.y));
			float seam=abs(UV.y-.8);
			float weave=sin(196.*UV.x)*sin(420.*UV.y)*(1.-smoothstep(.004,.009,length(fwidth(UV))));
			color*=.88+.12*smoothstep(0.,.012,min(abs(hem),seam))+.035*weave;
		}
	}
	if(mode==5) {
		float edge=min(min(UV.x,UV.y),min(c0.x-UV.x,c0.y-UV.y));
		int kind=int(c0.z);
		vec3 stripe=c1;
		if(kind==1) {
			float r=length((UV/c0.xy-.5)*2.);
			if (r>1.) discard;
			float n=mod(floor(r*25.),5.);
			stripe=n==2.?c2:(n==4.?c3:c1);
			stripe*=1.-.1*smoothstep(.8,1.,fract(r*50.));
		}
		if(kind==2) stripe=abs(edge-.1)<.018?c3:c1;
		if(kind==3) stripe=mod(floor(UV.x*7./c0.x),2.)==1.?c2:c1;
		if(kind==4) {
			if (edge<.045 && (UV.y<.045 || UV.y>c0.y-.045) && fract(UV.x*38.)<.4) discard;
			vec2 dist=abs(fract(UV*5.)-.5);
			stripe=min(dist.x,dist.y)<.045?c2:(edge<.07?c3:c1);
		}
		color=linearize(stripe);
	}
	if(!FRONT_FACING) NORMAL=-NORMAL;
	if(alpha<.5) discard;
	ALBEDO=OUTPUT_IS_SRGB?pow(color,vec3(1./2.2)):color;
	ROUGHNESS=rough;
	METALLIC=metal;
	EMISSION=color*shine;
}

// Soften the inverse-square hotspot on paper shades. Retain a small
// cool reflection on polished metal without bleaching the mirror discs.
void light() {
	float diffuse=max(0.,dot(NORMAL,LIGHT));
	float ramp=.22*smoothstep(.03,.27,diffuse)+.78*diffuse;
	vec3 lit=min(ATTENUATION*LIGHT_COLOR/PI,vec3(1.12));
	DIFFUSE_LIGHT+=lit*ramp;
	float gloss=pow(max(0.,dot(NORMAL,normalize(LIGHT+VIEW))),mix(68.,6.,rough));
	SPECULAR_LIGHT+=lit*gloss*(metal*.36+.04)*(1.-rough);
}
