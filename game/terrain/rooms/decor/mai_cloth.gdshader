shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://town/relative.gdshaderinc"
#include "res://kit/breeze.gdshaderinc"
uniform vec3 top_color:source_color;
uniform vec3 border_color:source_color;
uniform float gathered=1.;
uniform float vent=0.;
uniform bool inset=false;
void vertex(){
	vec3 p=VERTEX;
	p.x+=UV2.y*(1.-gathered);
	if(UV.x>=0.) {
		float free_edge=pow(UV2.x,1.6);
		p.z*=mix(.62,1.,gathered);
		NORMAL.x*=mix(.34,1.,gathered);
		NORMAL=normalize(NORMAL);
		if(vent>0.) {
			vec2 air=breeze_cloth(MODEL_MATRIX[3].xyz,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,.23);
			vec3 flow=breeze_local(air*min(.15,.073/max(.001,length(air))),MODEL_MATRIX);
			flow.z=clamp(flow.z,-.022,inset?.032:.073);
			if(inset)flow.x*=.45;
			p+=flow*(vent*free_edge);
		}
	}
	POSITION=relative_clip(p,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
void fragment(){
	if(!FRONT_FACING) NORMAL=-NORMAL;
	if(UV.x<0.) {
		ALBEDO=vec3(.48,.303,.132);ROUGHNESS=.45;METALLIC=.55;
	} else {
		vec3 dye=UV.y<.8?top_color:border_color;
		float seam=min(min(UV.x,1.-UV.x),min(abs(UV.y-.030),min(abs(UV.y-.8),abs(UV.y-.972))));
		float weave=sin(UV.x*150.)*sin(UV.y*417.)*(1.-smoothstep(.003,.009,length(fwidth(UV))));
		ALBEDO=dye*(.80+.2*smoothstep(.001,.013,seam)+.029*weave)*(.88+.12*smoothstep(.0,.17,UV.y));
		ROUGHNESS=.94;
	}
}
