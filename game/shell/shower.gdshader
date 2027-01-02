shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform float seconds;
uniform float rain;
varying float alpha;
void vertex(){
 vec3 seed=MODEL_MATRIX[3].xyz;
 float length_m=.068+.105*INSTANCE_CUSTOM.x;
 vec3 v=vec3(1.46,-10.4, .49)*seconds*(.83+.29*INSTANCE_CUSTOM.z);
 vec3 drop=mod(seed+v-CAMERA_POSITION_WORLD+12.,24.)-12.;
 vec3 axis=normalize(cross(normalize(v),INV_VIEW_MATRIX[2].xyz));
 vec3 p=CAMERA_POSITION_WORLD+drop+axis*VERTEX.x*.012+normalize(v)*VERTEX.y*length_m;
 POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(p,1.);
 alpha=rain*(1.-smoothstep(8.,12.,length(drop)))*smoothstep(.48,1.55,length(drop))*(.16+.28*INSTANCE_CUSTOM.y);
}
void fragment(){
 ALBEDO=vec3(.77,.87,1.);
 ALPHA=alpha*(1.-abs(2.*UV.y-1.))*(1.-abs(2.*UV.x-1.));
}
