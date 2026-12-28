shader_type spatial;
render_mode cull_disabled, specular_disabled;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform int finish;
uniform float glow;
uniform bool street_detail=false;
uniform float ember = 0.;
varying vec3 pos;
varying vec3 norm;
void vertex(){
 pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
 if(finish==11){
    float hem=1.-smoothstep(2.075,2.435,VERTEX.y);
    float billow=sin(TIME*1.37+dot(pos.xz,vec2(.81,.71)))+.32*sin(TIME*3.13+pos.x*4.);
    VERTEX.xz+=vec2(.014,.019)*hem*billow;
 }
 if(finish==5 || finish==6){
    float drift=sin(dot(pos.xz,vec2(.59,.48))+TIME*1.62+pos.y*.73);
    float ripple=sin(dot(pos.xz,vec2(-1.17,1.56))-TIME*2.42+pos.y*1.78);
    VERTEX.xz+=vec2(.035,.022)*(drift+.31*ripple);
    if(finish==5)VERTEX.y+=.014*drift+.007*ripple;
 }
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
 if(finish==5){
    float sheen=texture(grain,pos.xz*vec2(.02,.069)-vec2(0.,TIME*.034)).r;
    c=mix(c,vec3(.35,.52,.54),.16+.24*smoothstep(.4,.68,sheen));
 }
 if(finish==8){
    vec2 brick=uv/vec2(.31,.125);
    brick.x+=floor(brick.y)*.5;
    vec2 mortar=abs(fract(brick)-.5);
    float seam=smoothstep(.458,.49,max(mortar.x,mortar.y));
    float fade=1.-smoothstep(.3,.85,max(fwidth(brick.x),fwidth(brick.y)));
    c*=1.+.105*fade*(texture(grain,floor(brick)*.04).r-.5);
    c=mix(c,vec3(.86,.795,.738),fade*.47*seam);
 }
 if(finish==9){
    EMISSION=pow(c,vec3(1.85))*glow*1.34;
    c*=.83;
 }
 if(finish==10)c*=.97+.077*smoothstep(.28,.72,brush);
 if(finish==7 && abs(n.y)>.19 && abs(n.y)<.999){
    vec2 along=normalize(vec2(n.z,-n.x));
    vec2 t=vec2(dot(along,pos.xz)/.236,pos.y/.16);
    float fade=1.-smoothstep(.18,.58,max(fwidth(t.x),fwidth(t.y)));
    float lip=smoothstep(.76,.96,fract(t.y));
    c*=1.+near*fade*(.073*cos(t.x*6.283185)-.13*lip);
 }
 if(street_detail && near>.001){
    if(finish==2 || finish==11){
       vec2 timber=uv*vec2(3.3,.37);
       timber.x+=.023*sin(uv.y*8.6+timber.x);
       float fibre=texture(grain,timber*.19).r;
       c*=1.+near*.23*(fibre-.5);
    }
    if(finish==0 || finish==1 || finish==8){
       float blot=texture(grain,uv*.023).r;
       c*=1.+near*(.14*(blot-.5)+.064*(brush-.5));
    }
    if(finish==3 || finish==9){
       vec3 eye=normalize(CAMERA_POSITION_WORLD-pos);
       vec3 reflection=reflect(-eye,n);
       float band=smoothstep(-.32,.51,reflection.y+.11*(wash-.5));
       float streak=smoothstep(.84,.96,sin(dot(reflection,vec3(12.,14.,8.))));
       c=mix(c,vec3(.70,.84,.95),near*band*(.16+.12*streak));
    }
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
