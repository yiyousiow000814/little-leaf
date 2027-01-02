shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
varying vec3 place;
void vertex(){
 place=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
 vec3 eye=normalize(CAMERA_POSITION_WORLD-place);
 vec2 p=place.xz;
 float small=texture(grain,p*vec2(.051,.29)+TIME*.009).r;
 vec3 ray=reflect(-eye,normalize(vec3(.016*(small-.5),1.,.012*(small-.5))));
 vec2 sky=ray.xz/max(.15,ray.y);
 float cloud=texture(grain,sky*.012+p*.00017+vec2(.003*TIME,0.)).r;
 vec3 tint=mix(vec3(.54,.786,.863),vec3(.95,.923,.797),.65*smoothstep(.31,.72,cloud));
 tint=mix(tint,vec3(.68,.806,.65),.56*ray.y);
 tint=mix(vec3(.154,.209,.35),tint,daylight);
 tint=mix(tint,vec3(1.,.574,.568)+vec3(.07,.17,.19)*cloud,dusk*.91);
 tint+=vec3(.86,.68,.43)*pow(max(0.,dot(ray,sun_dir)),49.)*daylight;
 tint*=.94+.142*small;
 ALBEDO=pow(mix(tint,vec3(.38,.55,.64),rain*.43),vec3(2.15));
}
