shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform int kind;
uniform float daylight;
uniform float dusk;
uniform float rain;
uniform vec3 sun_dir;
varying float phase;
varying float alpha;
void vertex(){
    vec3 center=MODEL_MATRIX[3].xyz;
    phase=fract(center.x*.477+center.z*.033);
    float d=distance(CAMERA_POSITION_WORLD,center);
    alpha=kind==2 ? smoothstep(12.,34.,d)*(.045+.47*dusk+.14*rain) : smoothstep(1.,5.,d)*(kind==1?.68:.34);
    MODELVIEW_MATRIX=VIEW_MATRIX*mat4(INV_VIEW_MATRIX[0],INV_VIEW_MATRIX[1],INV_VIEW_MATRIX[2],MODEL_MATRIX[3]);
    VERTEX.x+=sin(TIME*.76+phase*6.+UV.y*4.)*(1.-UV.y)*(kind==2?1.6:.39);
}
void fragment(){
    vec2 uv=UV+phase;
    float trail=texture(grain,uv*.016+vec2(TIME*.0008,TIME*.0025)).r;
    float wind=texture(grain,uv*.007+vec2(TIME*.0006,TIME*.0014)).r;
    float falloff=1.-smoothstep(.05,.5,length(UV-.5+vec2((trail-.5)*.23,0.)));
    float plume=.26+.72*smoothstep(.24,.73,.46*wind+.54*trail);
    ALBEDO=mix(vec3(.145,.208,.274),vec3(1.,.984,.929),daylight)+dusk*vec3(.25,.1,.02);
    ALPHA=alpha*falloff*plume;
}
