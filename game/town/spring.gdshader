shader_type spatial;
render_mode cull_disabled, specular_disabled, world_vertex_coords;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
varying vec3 base;
varying vec3 rest;
varying flat float sprig;

void vertex(){
    rest=VERTEX;
    sprig=step(.1,dot(UV2,UV2));
    float gust=sin(dot(rest.xz,vec2(.77,.42))-TIME*1.7);
    float flutter=sin(dot(rest,vec3(.45,2.3,2.07))-TIME*2.3);
    VERTEX+=vec3(.84,.18,.58)*UV.x*(.25+.65*gust+.18*flutter);
    base=pow(COLOR.rgb,vec3(2.1));
}
void fragment(){
    vec3 col=base;
    if(sprig>.5){
        vec2 p=UV2;
        float d=length(p);
        float a=atan(p.y,p.x+.0001);
        float edge=.76+.07*sin(5.*a)+.059*cos(8.*a)+.029*cos(17.*a);
        edge+=.052*sin(3.*a+1.7);
        if(d>edge) discard;
        float floret=length(fract(p*2.9+vec2(.31,.52))-.5);
        col=mix(base*.79,vec3(1.,.83,.85),.15+.32*smoothstep(.25,.86,d)+.18*smoothstep(.26,.45,floret));
    }
    if(UV.x>.008){
        // Layer warm blossom tips above cool lavender shade. Use the tree's
        // rest position so clusters travel with the branch.
        vec2 p=rest.xz+vec2(.67,-.88)*rest.y;
        vec2 q=rest.yx+vec2(-.58,.29)*rest.z;
        float mottling=texture(grain,p*.036).r;
        float spray=.52*texture(grain,p*.132).r+.48*texture(grain,q*.165).r;
        float highlight=smoothstep(.45,.68,.37*mottling+.63*spray);
        col=mix(col*vec3(.98,.85,.99),vec3(1.,.78,.83),highlight*.43);
        col+=vec3(.09,.065,.07)*smoothstep(.59,.71,spray);
        EMISSION=col*vec3(.067,.033,.051);
    }
    ALBEDO=col;
    ROUGHNESS=1.;
}
void light(){
    float sun=dot(NORMAL,LIGHT);
    float diffuse=smoothstep(-.28,.39,sun);
    float falloff=mix(.24,.62+.31*max(sun,0.),diffuse);
    DIFFUSE_LIGHT+=ALBEDO*LIGHT_COLOR*ATTENUATION*falloff*mix(vec3(.79,.65,.94),vec3(1.),diffuse)/PI;
}
