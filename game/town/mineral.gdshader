shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
uniform bool still;
uniform int count;
uniform vec3 lamps[8];
uniform sampler2D elevation: filter_linear, repeat_disable;
uniform vec4 extent;
varying vec3 place;
void vertex(){
    place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
    vec2 p=place.xz;
    vec2 current=still ? vec2(.009,-.007) : vec2(.084,-.023);
    float a=texture(grain,p*.013+current*TIME*.17).r;
    float b=texture(grain,p*vec2(.006,.023)+current*TIME*.43+a*.016).r;
    float surface=smoothstep(.26,.78,a*.62+.38*b);
    vec3 eye=normalize(CAMERA_POSITION_WORLD-place);
    float glint=pow(1.-abs(eye.y),3.);
    float flare=pow(max(dot(reflect(-eye,vec3(0.,1.,0.)),sun_dir),0.),12.);
    vec3 deep=still ? vec3(.171,.601,.525) : vec3(.094,.421,.476);
    vec3 base=mix(deep,vec3(.55,.85,.79),surface*(still?.64:.46));
    float shine=smoothstep(.633,.69,b)*smoothstep(.41,.63,a);
    base+=vec3(.52,.67,.65)*(glint*.38+shine*.27);
    if(!still){
        float depth=place.y-texture(elevation,(p-extent.xy+.5)/(extent.zw+1.)).r;
        vec3 pale=vec3(.54,.825,.76);
        base=mix(pale,base,smoothstep(.02,.68,depth+.05*a));
        base+=vec3(.17,.17,.15)*(1.-smoothstep(.012,.052,abs(depth-.09-.05*b)));
    }
    vec3 sky=mix(vec3(.088,.148,.211),vec3(1.,.985,.944),daylight);
    vec3 light=vec3(0.);
    if(!still && daylight<.84){
        vec3 ray=reflect(-eye,vec3(0.,1.,0.));
        for(int i=0;i<count;i++){
            vec3 diff=lamps[i]-place;
            float l=length(diff);
            float streak=dot(ray,normalize(diff));
            float gleam=smoothstep(.982,.999,streak+.006*(a-.5));
            light+=vec3(1.,.54,.17)*gleam*(.12+shine)*max(0.,1.-l/33.);
        }
    }
    ALBEDO=base*sky+light*(1.-daylight)+vec3(1.,.57,.28)*dusk*(.24*glint+flare*(.1+shine))* (1.-rain);
}
