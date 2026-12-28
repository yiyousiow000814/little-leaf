shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D elevation : filter_linear, repeat_disable;
uniform vec4 extent;
#include "res://kit/thunder/wet.gdshaderinc"
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
uniform int count;
uniform bool inland;
uniform bool canal = false;
uniform vec3 lamps[16];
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
 if(canal){
    // Follow the local bank, with quiet pools in shade and streaks in open water.
    float shallows=1.-smoothstep(.05,1.1,depth+.24*(rollers-.5));
    vec2 across=vec2(-eye.z,eye.x);
    vec2 sample_uv=uv+(.8+rollers)*across/extent.zw;
    float bank=smoothstep(-.4,.3,max(texture(elevation,sample_uv).r,
        texture(elevation,2.*uv-sample_uv).r)-place.y);
    sea=mix(vec3(.197,.423,.465),vec3(.472,.647,.562),shallows);
    sea=mix(sea,vec3(.529,.677,.775),.12+.49*horizon+.18*smoothstep(.39,.65,rollers));
    sea*=1.-.23*bank;
    sea+=.051*(lilt-.45)+vec3(.164,.193,.171)*smoothstep(.56,.712,ridge);
 }
 sea=mix(sea,vec3(.51,.366,.511),dusk*.65);
 sea=mix(vec3(.085,.144,.178)+sea*vec3(.09,.113,.16)+vec3(.024,.054,.086)*(lilt-.4),sea,daylight);
 float run=depth+.084*sin(t*1.37+p.x*.21+p.y*.47)+.11*(lilt-.5);
 float foam=(1.-smoothstep(.04,.16,run))*.87+.54*(1.-smoothstep(.012,.054,abs(run-.28)))*smoothstep(.34,.68,lilt);
 float streak=smoothstep(.618,.777,ridge)*(.24+.45*rollers)*(1.-.66*fresh);
 float ds=distance(place,CAMERA_POSITION_WORLD);
 vec3 light=vec3(1.,.733,.391);
 vec2 axis=normalize(eye.xz+vec2(.0001));
 for(int i=0;i<count;i++){
    vec2 delta=p-lamps[i].xz;
    float trail=dot(delta,axis);
    float lateral=abs(dot(delta,vec2(-axis.y,axis.x))+(.5-lilt)*.97);
    float w=.29+max(trail,0.)*.055;
    float fall=(1.-smoothstep(0.,w+.31,lateral))*(1.-smoothstep(0.,29.,trail))*smoothstep(-1.8,.5,trail);
    sea+=light*(1.-daylight)*fall*(.104+smoothstep(.389,.69,ridge)*1.18);
 }
 float glint=pow(max(0.,dot(reflect(-eye,vec3(0.,1.,0.)),sun_dir)),11.);
 sea+=vec3(1.,.83,.51)*glint*smoothstep(.47,.77,ridge)*daylight;
 sea=mix(sea,vec3(.86,.994,1.)*(.52+.55*daylight),clamp((1.-fresh)*foam+streak*(1.-smoothstep(60.,520.,ds)),0.,1.));
 sea=mix(sea,vec3(.21,.39,.50)*(.33+.67*daylight),rain*.49);
 if(storm_amount>0.){
    float shade=storm_amount*smoothstep(60.,120.,storm_time)*(1.-smoothstep(340.,450.,storm_time));
    vec3 reflection=mix(vec3(.115,.163,.259),vec3(.365,.424,.566),horizon*.51+.52*ridge);
    reflection+=vec3(.06,.08,.09)*smoothstep(.53,.68,lilt);
    sea=mix(sea,reflection*mix(.43,1.,daylight),.9*shade);
    if(ds<60. && rain>0.){
       vec2 cell=p/.44;
       float rnd=fract(sin(dot(floor(cell),vec2(57.2,41.8)))*4231.32);
       float age=fract(t*1.72+rnd);
       float r=length(fract(cell)-.5);
       float ring=1.-smoothstep(.02,.062,abs(r-age*.154));
       sea+=ring*.14*rain*(1.-age)*(1.-smoothstep(22.,60.,ds));
    }
 }
 ALBEDO=pow(max(sea,vec3(.003)),vec3(1.98));
}
