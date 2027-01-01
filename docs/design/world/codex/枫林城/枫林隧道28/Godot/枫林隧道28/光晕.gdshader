shader_type spatial;
render_mode unshaded,blend_add,depth_draw_never,cull_disabled,fog_disabled,shadows_disabled;
uniform vec3 lamp_color=vec3(1.,.63,.25);uniform float lamp_power=2.;uniform vec3 lamp_floor;
void vertex(){MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);}
void fragment(){float r=length(UV-.5)*2.;float g=pow(max(1.-r,0.),2.6);ALBEDO=mix(lamp_color,vec3(1.,.85,.6),.35)*g*.20*lamp_power/2.;}
