shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform int finish;
uniform float glow;
uniform float ember = 0.;
varying vec3 pos;
varying vec3 norm;
void vertex(){
 pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
}
void fragment(){
 vec3 n=normalize(norm);
 vec2 uv=pos.xz;
 if(abs(n.y)<.97)uv=vec2(dot(normalize(vec2(n.z,-n.x)+.00001),pos.xz),pos.y+dot(n.xz,pos.xz)*.5);
 float near=1.-smoothstep(15.,52.,distance(pos,CAMERA_POSITION_WORLD));
 vec3 c=COLOR.rgb;
 float wash=texture(grain,uv/330.).r;
 float brush=texture(grain,uv*vec2(1.,2.9)/63.).r;
 c*=.98+.056*smoothstep(.4,.63,wash)+.025*(brush-.5);
 if(finish==0){
    c*=.974+.032*smoothstep(.42,.58,texture(grain,uv/19.).r);
 }
 if(finish==1){
    vec2 st=uv/vec2(.58,.262);
    st.x+=floor(st.y)*.5;
    vec2 d=abs(fract(st)-.5);
    c*=1.+near*(.106*(texture(grain,floor(st)*.04).r-.5)-.132*smoothstep(.432,.492,max(d.x,d.y)));
 }
 if(finish==2){
    c*=1.+near*.073*(texture(grain,uv*vec2(6.,67.)/139.).r-.5);
 }
 if(finish==3){
    float pane=smoothstep(.56,.63,fract((uv.y+.29*uv.x)*.51));
    c=mix(c,vec3(.64,.866,.96),.15+.17*pane);
 }
 if(finish==3||finish==4){
    c=mix(c,vec3(1.,.788,.498),min(1.,glow));
    EMISSION=mix(vec3(1.,.543,.209),vec3(1.,.077,.012),ember)*glow;
 }
 float rim=1.-abs(dot(VIEW,NORMAL));
 c*=1.-.065*smoothstep(.77,.97,rim);
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.08));
 ROUGHNESS=1.;
}
void light(){
 float sun=dot(NORMAL,LIGHT);
 float lit=smoothstep(-.095,.082,sun);
 float slope=(.52+.48*max(0.,sun))*lit;
 vec3 shade=mix(vec3(.31,.373,.56),vec3(1.,1.,1.),lit);
 DIFFUSE_LIGHT+=ALBEDO*LIGHT_COLOR*ATTENUATION*shade*(.095+.88*slope)/PI;
}
