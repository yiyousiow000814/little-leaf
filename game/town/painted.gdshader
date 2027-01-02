shader_type spatial;
uniform bool graded=false;
render_mode cull_disabled, specular_disabled;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
#include "res://kit/thunder/wet.gdshaderinc"
uniform int finish;
uniform float glow;
uniform float bounce=0.;
uniform bool street_detail=false;
uniform bool rail_town=false;
uniform bool quay=false;
uniform float ember = 0.;
#include "res://wheat/frontage.gdshaderinc"
varying float height_above_sill;
varying float room_seed;
varying vec3 pos;
varying vec3 norm;
#include "res://kit/breeze.gdshaderinc"
void vertex(){
 height_above_sill=VERTEX.y;
 room_seed=fract(dot(mod(MODEL_MATRIX[3].xz,vec2(47.)),vec2(.374,.629)));
 pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
 if(finish==16){
    vec2 bend=breeze_plant(pos,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,2.);
    VERTEX+=breeze_local(.10*bend*clamp(VERTEX.y,0.,1.),MODEL_MATRIX);
 }
 if(finish==14){
    vec2 bend=breeze_plant(pos,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,1.);
    VERTEX+=breeze_local(.10*bend,MODEL_MATRIX);
 }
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
 if(finish==17){
    float straw=texture(grain,uv*vec2(.57,.056)).r;
    float clump=texture(grain,uv*vec2(.094,.039)).r;
    c*=.83+.23*clump+.107*straw+.18*near*(straw-.5);
    EMISSION=c*c*.041;
 }
 if(finish==13 || finish==14){
    float field=texture(grain,pos.xz/38.).r;
    c*=.88+.14*smoothstep(.28,.7,field)+.11*brush;
    c+=vec3(.08,.047,.009)*smoothstep(.52,.79,field);
    if(finish==14)EMISSION=c*c*.09;
 }
 if(finish==16){
    float tip=clamp(height_above_sill,0.,1.);
    c*=.97+.14*tip+.16*(wash-.5);
    EMISSION=c*c*.051;
 }
 if(finish==15){
    float warmth=.72+.18*room_seed+.10*cos(pos.y*1.56);
    c*=.96+.07*wash;
    EMISSION=vec3(1.,.615,.268)*warmth*glow;
    if(quay){
        float occupied=smoothstep(.11,.64,room_seed);
        c=mix(vec3(.42,.612,.69),c,.29+occupied*.33);
        EMISSION=vec3(1.,.505,.185)*warmth*glow*(.17+.67*occupied);
    }
 }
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
    c=shingle_colour(c,vec2(dot(along,pos.xz),height_above_sill),brush-.5);
 }
 if(street_detail && near>.001){
    if(finish==2 || finish==11){
       vec2 timber=uv*vec2(3.3,.37);
       timber.x+=.023*sin(uv.y*8.6+timber.x);
       float fibre=texture(grain,timber*.19).r;
       c*=1.+near*.23*(fibre-.5);
    }
    if(finish==0 || finish==1 || finish==8){
       c=mix(c,wall_wash(c,height_above_sill,wash-.5,brush-.5),near);
    }
 }
 if(finish==3 || finish==9){
    vec3 eye=normalize(CAMERA_POSITION_WORLD-pos);
    c=pane_colour(c,n,eye,vec2(uv.x,height_above_sill),wash-.5,glow);
 }
 // Paint a cooler interior and broken reflected skyline across the whole
 // building. Object-relative heights keep the storeys coherent on slopes.
 if(finish==12 || finish==3){
    float level=height_above_sill/(finish==12?3.62:2.94);
    float vertical=fract(level);
    float plane=uv.x*.32+room_seed*3.;
    float seed=fract(dot(mod(vec2(floor(plane),floor(level)),vec2(71.)),vec2(.283,.417))+room_seed);
    float skyline=.46+.056*sin(plane*4.31)+.035*sin(plane*8.2)+.082*(wash-.5);
    float glass=smoothstep(skyline-.145,skyline+.16,vertical);
    if(finish==12){
        glass=smoothstep(.16,.88,height_above_sill/17.+.09*sin(plane*.94));
    }
    float horizon=1.-smoothstep(.01,.046,abs(skyline-vertical));
    float reflection=sin(uv.x*1.98+pos.y*1.47);
    float glint=.085*smoothstep(.852,.93,reflection)+.08*smoothstep(.93,.98,reflection);
    vec3 pane=mix(c*vec3(.54,.66,.76),c*vec3(.95,1.045,1.04),glass);
    pane+=vec3(.83,.95,1.)*(glint+.065*horizon);
    float lamp=clamp(glow,0.,1.)*room_power(pos-MODEL_MATRIX[3].xyz);
    float warm=(finish==12?.67+.28*seed:.38+.56*room_seed)*(.82+.18*sin(vertical*3.14));
    if(finish==12){
        float depth=smoothstep(.0,.22,vertical)*(1.-smoothstep(.79,1.,vertical));
        warm*=.57+.32*depth+.19*smoothstep(.15,.84,seed);
        pane=mix(pane,c*.83,.28);
    }
    if(rail_town && finish==3){
        // Pale sky above eye level, honey-coloured bounce over the display shelf.
        float sill=1.-smoothstep(.19,.68,vertical);
        pane=mix(pane,vec3(.28,.44,.435),.21+.32*sill);
        pane+=vec3(.134,.068,.013)*sill+vec3(.074,.066,.034)*glass;
        warm*=.8+.18*seed;
    }
    float lit=lamp*warm;
    c=mix(pane,vec3(1.,.796,.541),lit);
    EMISSION=vec3(1.,.48,.16)*lit*lit;
 }
 if(finish==4){
    c=mix(c,vec3(1.,.788,.498),min(1.,glow));
    EMISSION=mix(vec3(1.,.543,.209),vec3(1.,.077,.012),ember)*glow;
 }
 float rim=1.-abs(dot(VIEW,NORMAL));
 c*=1.-.065*smoothstep(.77,.97,rim);
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.08));
 ROUGHNESS=1.;
 if(graded){
  if(finish==0||finish==1||finish==8){
   float up=smoothstep(0.,8.,height_above_sill);
   ALBEDO*=mix(vec3(.90,.88,1.0),vec3(1.05,1.02,.95),up);
   float blot=smoothstep(.44,.62,texture(grain,uv*vec2(1.,.55)/41.).r*.7+.3*texture(grain,uv/9.).r);
   ALBEDO*=mix(vec3(.90,.89,.95),vec3(1.05,1.04,1.0),blot);
   EMISSION+=ALBEDO*vec3(1.,.70,.42)*bounce*(1.-smoothstep(0.,5.5,height_above_sill));
  }
  if(finish==7)ALBEDO*=vec3(1.06,.96,.86);
  if(finish==5||finish==6)EMISSION+=ALBEDO*.42*bounce/.16;
 }
 if(storm_amount>0. || storm_wet>0.)storm_finish(pos,normalize(norm),normalize(CAMERA_POSITION_WORLD-pos),
    finish==13 || finish==14 || finish==16,texture(grain,pos.xz/54.).r,ALBEDO,ROUGHNESS);
}
void light(){
 float sun=dot(NORMAL,LIGHT);
 float lit=smoothstep(-.095,.082,sun);
 float slope=(.52+.48*max(0.,sun))*lit;
 vec3 shade=mix(vec3(.31,.373,.56),vec3(1.,1.,1.),lit);
 DIFFUSE_LIGHT+=ALBEDO*LIGHT_COLOR*ATTENUATION*shade*(.095+.88*slope)/PI;
}
