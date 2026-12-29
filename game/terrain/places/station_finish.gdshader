shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_disabled;
// Local variant of #740's finish sample, with post-cut edge distances.
uniform sampler2DArray maps : filter_linear_mipmap_anisotropic, repeat_enable;
uniform int finish;
uniform int detail;
uniform float bounce=.12;
varying vec3 along;
varying vec3 edge;
varying vec3 face;
varying vec3 point;
varying vec2 coords;
#include "res://town/relative.gdshaderinc"

void vertex() {
	point=VERTEX;
	face=NORMAL;
	along=CUSTOM1.rgb;
	edge=CUSTOM0.rgb;
	coords=UV;
	if(finish>=5){
		along=normalize(vec3(1.,0.,-.108));
		edge=vec3(9.);
		vec2 metres=point.xz-vec2(8940.,7100.);
		coords=vec2(dot(metres,along.xz),dot(metres,vec2(-along.z,along.x)));
	} else
	// Moving hardware uses coordinates relative to the pin, independent of yaw.
	if(dot(along,along)<.1) {
		along=vec3(0.,1.,0.);
		if(abs(face.y)>.8)along=vec3(1.,0.,0.);
		edge=vec3(9.);
		coords=vec2(dot(point,along),dot(point,cross(face,along)));
	}
	POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
}
void fragment() {
	vec3 n=normalize(face);
	vec3 u=normalize(along-n*dot(n,along)+.00001);
	vec3 v=cross(n,u);
	float extent=finish==2?1.6:(finish==3?3.:2.6);
	if(finish>=5)extent=finish==5?3.6:3.;
	float seed=UV2.x;
	vec2 st=coords+(finish==2?fract(seed*vec2(37.1,91.7)):vec2(0.));
	vec4 a=texture(maps,vec3(st/extent,float(finish>=5?finish-1:finish)));
	vec4 wash=texture(maps,vec3(st.yx/extent/6.3+.31,0.));
	float tint=finish==2?.41:(finish==0?.69:.89);
	float relief=finish==2?.62:(finish==0?.67:.82);
	float hollow=finish==2?.1:(finish==0?.04:.57);
	float value=1.+((a.a-.5)*.62+(wash.a-.5)*.34)*tint+min(0.,a.b-.5)*hollow;
	// Keep the supplied paint dominant. Lift the raised grain and gently
	// separate individual sawn boards in the shade below the fabric.
	if(finish==2)value+=.084*(fract(seed*7.31)-.5)+.10*(a.b-.5);
	float blend=1.;
	if(finish>=5){
		vec2 margin=abs(point.xz-vec2(8947.5,7102.5));
		blend=(1.-smoothstep(36.,39.,margin.x))*(1.-smoothstep(13.,19.,margin.y));
		value=mix(1.,value,blend*(finish==5?.92:.22));
		relief=blend*(finish==5?.65:.22);
	}
	vec3 bent=n;
	if(detail>0)bent-=((a.r-.5)*u+(a.g-.5)*v)*relief;
	float d=min(edge.x,min(edge.y,edge.z));
	if(detail>1&&finish<3) {
		float width=finish==0?.025:(finish==1?.03:.01);
		float fade=1.-smoothstep(.004,.023,max(length(dFdx(point)),length(dFdy(point))));
		float k=(1.-smoothstep(0.,width*(.91+wash.b*.18),d))*fade;
		vec3 px=dFdx(point),py=dFdy(point);
		vec3 r1=cross(py,n),r2=cross(n,px);
		float det=dot(px,r1);
		vec3 g=(r1*dFdx(d)+r2*dFdy(d))*sign(det)/max(abs(det),1e-9);
		float gl=length(g);
		if(gl>.0001&&gl<4.)bent-=g/gl*k*.69;
		value+=k*(finish==2?.16:.08);
	}
	NORMAL=normalize(mat3(VIEW_MATRIX)*MODEL_NORMAL_MATRIX*bent);
	vec3 pigment=pow(max(COLOR.rgb,vec3(0.)),vec3(2.2))*max(.15,value);
	if(finish==2 && detail>0){
		// Broad lacquer sheen across the turned bead. No subpixel glitter.
		float glancing=1.-clamp(abs(dot(NORMAL,VIEW)),0.,1.);
		pigment+=vec3(.047,.044,.038)*glancing*glancing*(.85+.3*a.a);
	}
	ALBEDO=pigment*vec3(.312,.307,.305);
	EMISSION=pigment*vec3(1.0,.87,.69)*bounce*1.55;
	if(finish>=5){
		// Narrow paving bevels can extrapolate outside the vertex colour range at MSAA edges.
		ALBEDO=pow(clamp(COLOR.rgb,vec3(0.),vec3(1.)),vec3(2.2))*vec3(.28,.28,.29)*value;
		EMISSION=vec3(0.);
	}
	ROUGHNESS=finish==2?.71:.91;
	if(OUTPUT_IS_SRGB)ALBEDO=pow(ALBEDO,vec3(.4545));
}
