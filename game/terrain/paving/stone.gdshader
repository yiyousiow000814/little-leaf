shader_type spatial;
render_mode cull_disabled, specular_disabled;
varying vec2 yard;
#include "res://town/relative.gdshaderinc"

float speck(vec2 p) {
	vec3 a = fract(p.xyx * vec3(.1031,.11369,.13787));
	a += dot(a,a.yzx + 43.14);
	return fract((a.x+a.y)*a.z);
}

float wash(vec2 xy) {
	vec2 p=floor(xy);
	vec2 t=smoothstep(vec2(0.),vec2(1.),fract(xy));
	return mix(mix(speck(p),speck(p+vec2(1.,0.)),t.x),
		mix(speck(p+vec2(0.,1.)),speck(p+vec2(1.)),t.x),t.y);
}

void vertex() {
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
	yard=VERTEX.xz;
	NORMAL=vec3(0.,1.,0.);
}

void fragment() {
	int kind=int(round(UV.x));
	vec3 base=vec3(.755,.755,.716);
	float wear=wash(yard*.163)-.5;
	float grit=speck(floor(yard*17.))-.5;
	float near=1.-smoothstep(12.,68.,length(VERTEX));
	if (kind==0) base=vec3(.81,.77,.695);
	if (kind==1 || kind==2) base=vec3(.818,.769,.654);
	// Country asphalt continues over the bridge. Pale cement values
	// clipped in full sun and erased both road texture and paint.
	if (kind==3) base=vec3(.473,.494,.508);
	if (kind==5) base=vec3(.709,.715,.681);
	if (kind==6) base=vec3(.863,.818,.721);
	if (kind==7) base=vec3(.783,.617,.485);
	if (kind==8) base=vec3(.806,.693,.523);
	if (kind==9) base=vec3(.584,.506,.39);
	if (kind==10) base=vec3(.972,.961,.874);
	if (kind==11) base=vec3(.396,.414,.387);
	if (kind==12) base=vec3(.793,.58,.282);
	if (kind==13) base=vec3(.885,.693,.386);
	if (kind==14) base=vec3(.638,.592,.492);
	if (kind==16) base=vec3(.659,.608,.483)+grit*.117*near;
	if (kind==15) base=vec3(.202,.245,.255);
	if (kind==6 || kind==7 || kind==2) {
		vec2 tiles=mat2(vec2(.882,.471),vec2(-.471,.882))*yard;
		vec2 pitch=kind==6?vec2(.8,.4):vec2(.34,.17);
		vec2 grid=tiles/pitch;
		grid.x+=mod(floor(grid.y),2.)*.5;
		vec2 gap=(.5-abs(fract(grid)-.5))*pitch;
		vec2 blur=min(.036*vec2(1.),fwidth(tiles)*.46+.0001);
		vec2 joint=1.-smoothstep(vec2(.006)-blur,vec2(.006)+blur,gap);
		base*=1.+near*(.072*(speck(floor(grid))-.5)-.18*max(joint.x,joint.y));
	}
	float grain=1.-smoothstep(.014,.052,max(fwidth(yard.x),fwidth(yard.y)));
	base+=.061*wear+.062*grit*near*grain;
	vec3 n=normalize(cross(dFdy(VERTEX),dFdx(VERTEX)));
	NORMAL=n.y==0.?NORMAL:faceforward(n,-VIEW,n);
	ALBEDO=pow(max(base,vec3(.005)),vec3(2.12));
	ROUGHNESS=.93;
}
