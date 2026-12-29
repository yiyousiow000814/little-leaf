shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D elevation : filter_linear, repeat_disable;
uniform vec4 extent;
#include "res://kit/thunder/water.gdshaderinc"
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
uniform int count;
uniform bool inland;
uniform sampler2D huts : filter_linear, repeat_disable;
uniform float bay=0.;
uniform vec3 lamps[16];
uniform vec3 hues[16];
uniform bool beacon_trails = false;
varying vec3 place;
void vertex(){
 place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
 vec2 p=place.xz;
 vec2 uv=(p-extent.xy+.5)/(extent.zw+1.);
 float bed=texture(elevation,uv).r;
 float edge=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
 float depth=mix(14.,max(0.,place.y-bed),smoothstep(.0,.007,edge));
 float fresh=inland?smoothstep(.05,1.3,place.y):0.;
 // Blend across the estuary, including the part where river and sea meshes overlap.
 float estuary=1.-smoothstep(35.,54.,abs(p.x-5882.));
 float delta=estuary*smoothstep(10952.,10995.,p.y)*(1.-smoothstep(11054.,11095.,p.y));
 float channel=smoothstep(10982.,11069.,p.y+2.*sin(.21*p.x));
 fresh=mix(fresh,1.-channel,delta);
 depth=mix(depth,1.8+channel*3.,delta*smoothstep(.075,.55,depth));
 float t=TIME;
 vec3 eye=normalize(CAMERA_POSITION_WORLD-place);
 float horizon=pow(1.-abs(eye.y),4.);
 vec2 q=vec2(p.x*.94-p.y*.34,p.y*.94+p.x*.34);
 float rollers=texture(grain,(q+vec2(.35,-.59)*t)/630.).r;
 float lilt=texture(grain,(q*vec2(.57,3.)+vec2(.3,1.08)*t)/129.).r;
 float sparkle=texture(grain,(q*vec2(.73,5.1)+vec2(-.57,1.46)*t)/62.).r;
 float ridge=.62*lilt+.38*sparkle;
 vec3 sea=mix(vec3(.12,.66,.705),vec3(.045,.325,.625),smoothstep(.2,5.6,depth+rollers));
 sea=mix(vec3(.57,.85,.746),sea,smoothstep(.0,1.35,depth));
 sea*=.906+.15*rollers+.08*smoothstep(.45,.5,lilt);
 sea=mix(sea,vec3(.235,.586,.589)+.025*smoothstep(.38,.61,ridge),fresh*.87);
 sea=mix(sea,vec3(.39,.723,.89),horizon*.75);
 sea=mix(sea,vec3(.51,.366,.511),dusk*.65);
 sea=mix(vec3(.085,.144,.178)+sea*vec3(.09,.113,.16)+vec3(.024,.054,.086)*(lilt-.4),sea,daylight);
 float run=depth+.084*sin(t*1.37+p.x*.21+p.y*.47)+.11*(lilt-.5);
 float foam=(1.-smoothstep(.04,.16,run))*.87+.54*(1.-smoothstep(.012,.054,abs(run-.28)))*smoothstep(.34,.68,lilt);
 float streak=smoothstep(.618,.777,ridge)*(.24+.45*rollers)*(1.-.66*fresh);
 float ds=distance(place,CAMERA_POSITION_WORLD);
 vec3 light=vec3(1.,.733,.391);
 vec3 reflected=vec3(0.);
 vec2 axis=normalize(eye.xz+vec2(.0001));
 for(int i=0;i<count;i++){
    if(beacon_trails)light=hues[i];
    vec2 delta=p-lamps[i].xz;
    float trail=dot(delta,axis);
    float lateral=abs(dot(delta,vec2(-axis.y,axis.x))+(.5-lilt)*.97);
    float w=.29+max(trail,0.)*.055;
    if(beacon_trails)w+=.67+.74*sparkle;
    float fall=(1.-smoothstep(0.,w+.31,lateral))*(1.-smoothstep(0.,29.,trail))*smoothstep(-1.8,.5,trail);
    float fleck=.104+smoothstep(.389,.69,ridge)*1.18;
    if(beacon_trails){
       fall*=1.-smoothstep(4.,19.,length(delta));
       reflected+=pow(light,vec3(1.7))*(1.-daylight)*fall*fleck*.44;
    }else sea+=light*(1.-daylight)*fall*fleck;
 }
 float glint=pow(max(0.,dot(reflect(-eye,vec3(0.,1.,0.)),sun_dir)),11.);
 sea+=vec3(1.,.83,.51)*glint*smoothstep(.47,.77,ridge)*daylight;
 sea=mix(sea,vec3(.86,.994,1.)*(.52+.55*daylight),clamp((1.-fresh)*foam+streak*(1.-smoothstep(60.,520.,ds)),0.,1.));
 sea=mix(sea,vec3(.21,.39,.50)*(.33+.67*daylight),rain*.49);
 storm_water(sea,p,ds,t,horizon,ridge,lilt,rain,daylight);
 ALPHA=mix(.35,1.,smoothstep(.02,4.1,depth)+.0);
 ALPHA=mix(ALPHA,1.,clamp(horizon+foam+streak,0.,1.));
 ALBEDO=pow(max(sea,vec3(.003)),vec3(1.98))+reflected;
 if(bay>0.){
    vec2 offset=vec2(.007*(rollers-.45),.017*(lilt-.51)+.004*(ridge-.4));
    vec4 pier=texture(huts,vec2(SCREEN_UV.x,1.-SCREEN_UV.y)+offset);
    float shore=bay*(1.-smoothstep(100.,324.,ds));
    vec3 quiet=mix(vec3(.03,.067,.14),vec3(.207,.481,.683),daylight);
    quiet=mix(quiet,vec3(.53,.285,.322),.7*dusk);
    ALBEDO=mix(ALBEDO,quiet,.48*shore);
    ALBEDO=mix(ALBEDO,pier.rgb*.77+quiet*.126,clamp(pier.a*shore*(.719-.27*rain-.09*sparkle),0.,.96));
    ALPHA=max(ALPHA,shore*.91);
 }
}
