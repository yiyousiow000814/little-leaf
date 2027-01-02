shader_type spatial;
render_mode unshaded,blend_add,depth_draw_never,shadows_disabled,cull_disabled;
// 路灯头四周一圈淡淡的光晕，永远对着镜头；白天没有
uniform float on=0.;
uniform vec3 glow:source_color=vec3(1.,.82,.52);
void vertex(){MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);}
void fragment(){float r=length(UV-.5)*2.;float g=pow(clamp(1.-r,0.,1.),2.6)*.42+pow(clamp(1.-r*3.2,0.,1.),2.)*.35;ALBEDO=glow*g*on;}
