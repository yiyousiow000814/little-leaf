shader_type spatial;
render_mode diffuse_lambert_wrap;
uniform sampler2D dem : filter_nearest,repeat_disable;
uniform sampler2D lots : filter_linear_mipmap,repeat_disable;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform vec4 extent;
uniform bool sand;
varying vec2 p;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;
 vec2 q=(p-extent.xy+.5)/(extent.zw+1.);
 vec2 d=1./(extent.zw+1.);
 VERTEX.y=textureLod(dem,q,0.).r;
 NORMAL=normalize(vec3(textureLod(dem,q-vec2(d.x,0.),0.).r-textureLod(dem,q+vec2(d.x,0.),0.).r,2.,
 textureLod(dem,q-vec2(0.,d.y),0.).r-textureLod(dem,q+vec2(0.,d.y),0.).r));
}
void fragment(){
 vec3 c=texture(lots,(p-extent.xy)/extent.zw).rgb;
 float detail=texture(grain,p/728.).r+.52*texture(grain,p/95.).r+.31*texture(grain,p/19.).r;
 c*=.983+.219*(detail-.915);
 if(sand){
   float ripple=dot(p,vec2(.826,.57))+.31*sin(p.x*1.8+p.y*.7)+.26*detail;
   float tint=texture(grain,p/115.).r-.5;
   float close=1.-smoothstep(9.,38.,distance(p,CAMERA_POSITION_WORLD.xz));
   c*=1.+.078*tint+close*(.019*cos(13.74*ripple)+.076*(texture(grain,p/7.4).r-.5));
 }
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.13));
 ROUGHNESS=.91;
}
