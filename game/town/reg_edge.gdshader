shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
uniform bool forest=false;
varying vec2 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
 vec3 c=COLOR.rgb;
 float detail=texture(grain,p/728.).r+.52*texture(grain,p/95.).r+.31*texture(grain,p/19.).r;
 if(forest){
    float sky=texture(grain,p/19032.).r;
    vec2 rot=mat2(vec2(.83,-.56),vec2(.56,.83))*p;
    c=mix(c,vec3(.25,.43,.31)+.16*sky, .8*smoothstep(485.,660.,length(p-vec2(2970.,3870.))));
    detail=sky+.5*texture(grain,rot/5280.).r+.3*texture(grain,p/790.).r;
 }
 c*=.983+.219*(detail-.915);
 ALBEDO=pow(max(c,vec3(.001)),vec3(2.13));
 ROUGHNESS=.91;
}
