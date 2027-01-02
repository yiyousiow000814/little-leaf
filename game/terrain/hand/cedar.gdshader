shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
#include "res://town/relative.gdshaderinc"
// st is measured in metres relative to the house anchor.
uniform int cut=0; // stacked logs, vertical boards, split shingles, interior logs
uniform sampler2DArray maps : filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 local;
varying vec3 normal;
void vertex(){
	local=vec3(UV.x,UV2.x,UV.y);
	normal=NORMAL;
	POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	vec3 n=normalize(normal);
	vec3 u=normalize(cross(vec3(0.,1.,0.),n));
	vec3 v=cross(n,u);
	vec2 st=vec2(dot(local,u),dot(local,v));
	vec2 footprint=max(vec2(.0001),.55*fwidth(st));
	vec2 pitch=vec2(.16,.22);
	if(cut==0){pitch=vec2(8.,.25);st.y-=.009;}
	if(cut==1)pitch=vec2(.19,8.);
	if(cut==3){
		pitch=vec2(8.,.25);
		st.y-=2.95*step(2.95,st.y);
	}
	vec2 q=st/pitch;
	if(cut==0||cut==3)q.x=.5;
	if(cut==1)q.y=.5;
	if(cut==2)q.x+=.5*mod(floor(q.y),2.);
	vec2 cell=floor(q);
	vec2 f=fract(q);
	vec2 distance_to_joint=min(f,1.-f)*pitch;
	vec2 fade=1.-smoothstep(vec2(.08),vec2(.36),footprint/pitch);
	float seam=cut==0?.015:.006;
	vec2 bevel=1.-smoothstep(vec2(seam)-footprint,vec2(seam)+footprint,distance_to_joint);
	bevel*=min(vec2(1.),vec2(seam)/footprint)*fade;
	float seed=fract(dot(cell,vec2(.75488,.56984)));
	vec2 grain=(cut==0||cut==3)?st:st.yx;
	vec2 coords=grain*vec2(.24,.67);
	vec4 wood=textureGrad(maps,vec3(coords+seed*vec2(.36,.74),0.),dFdx(coords),dFdy(coords));
	float value=1.+.32*(wood.a-.5)+.105*(seed-.5)*min(fade.x,fade.y);
	float joint=max(bevel.x,bevel.y);
	vec3 colour=pow(COLOR.rgb,vec3(2.2))*value;
	vec3 groove=cut==0?vec3(.107,.058,.033):colour*.46;
	ALBEDO=mix(colour,groove,joint)*vec3(.67,.64,.61);
	if(cut==3)ALBEDO=colour*(1.-.38*joint);
	vec2 slope=sign(f-.5)*bevel;
	if(cut==0||cut==3){
		// Modelled strips already separate the logs. Round their shoulders.
		slope.y+=(cut==3?.14:.59)*(2.*f.y-1.)*fade.y;
		ALBEDO*=1.-.105*pow(abs(2.*f.y-1.),3.)*fade.y;
	}
	vec3 bent=normalize(n+.36*(slope.x*u+slope.y*v));
	NORMAL=normalize(mat3(VIEW_MATRIX)*bent);
	if(dot(NORMAL,VIEW)<0.)NORMAL=-NORMAL;
	if(cut==3)EMISSION=ALBEDO*.13;
	ROUGHNESS=.86;
}
