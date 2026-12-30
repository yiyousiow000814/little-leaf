shader_type spatial;
#include "res://kit/breeze.gdshaderinc"
render_mode cull_disabled, world_vertex_coords, diffuse_lambert, specular_disabled;

uniform vec2 deflection[80];
uniform vec2 heading;
varying vec3 tint;
varying float style;
varying float lamina;

void vertex(){
    bool leaf=UV.x<0.;
    int family=int(round(leaf ? INSTANCE_CUSTOM.x : UV.x));
    float weight=leaf ? INSTANCE_CUSTOM.y : UV.y;
    float phase=dot(VERTEX.xz,vec2(.59,.32));
    vec2 bend=breeze_plant(VERTEX,MAIN_CAM_INV_VIEW_MATRIX[3].xyz,1.);
    vec2 push=deflection[family]*weight;
    vec2 right=vec2(heading.y,-heading.x);
    vec3 offset=vec3(0.);
    offset.xz=right*push.x+heading*push.y;
    offset.y=-.1*abs(push.x);
    offset.xz+=.09*bend*weight;
    style=-1.;
    lamina=0.;
    if(leaf){
        float u=UV2.x;
        float side=UV2.y;
        float seed=INSTANCE_CUSTOM.w;
        style=floor(seed);
        float k=mod(style,4.);
        float spread=fract(seed);
        float width=(k<.5?.165:k<1.5?.362:k<2.5?.29:.20);
        float arch=pow(max(0.,sin(u*3.14159)),k<.5?.82:.58);
        float radius=arch*width*(.88+.23*spread)*(1.23-.46*u);
        if(k==2.&&side>0.)radius*=1.-.61*(1.-smoothstep(.03,.19,abs(u-.667)));
        float curl=k==3.?1.:0.;
        float fold=radians(15.+20.*spread)+curl*1.04;
        float roll=.17*sin(u*3.14)-u*u*(.12+.18*spread);
        float flick=.086*dot(bend,vec2(cos(phase+spread),sin(phase+spread)));
        vec3 local=vec3(u,roll+abs(side)*radius*sin(fold)+u*flick,side*radius*cos(fold)+.052*u*sin(phase));
        VERTEX=(MODEL_MATRIX*vec4(local,1.)).xyz;
        NORMAL=normalize(mat3(MODEL_MATRIX)*vec3(.41*u-.12,1.,-side*.54));
        float shade=INSTANCE_CUSTOM.z;
        tint=mix(vec3(.036,.125,.037),vec3(.31,.53,.068),fract(shade));
        if(shade>=1.)tint=mix(vec3(.38,.24,.037),vec3(.76,.56,.093),fract(shade));
        tint*=.72+.31*u;
        lamina=1.;
    }else{
        float moss=smoothstep(.42,.9,NORMAL.y)*smoothstep(-.21,.7,sin(phase*8.+VERTEX.y*3.));
        tint=mix(vec3(.118,.062,.031),vec3(.137,.218,.043),moss);
    }
    VERTEX+=offset;
}

void fragment(){
    vec3 c=tint;
    if(lamina>.5){
        if(style>=4. && length((UV2-vec2(.55,.46))*vec2(1.,.34))<.063)discard;
        float rib=1.-smoothstep(.015,.07+fwidth(UV2.y),abs(UV2.y));
        c*=1.+rib*.24;
        if(!FRONT_FACING)c=mix(c,vec3(.31,.41,.23),.32);
        BACKLIGHT=vec3(.29,.43,.049)*(.76+.24*UV2.x);
    }
    NORMAL=FRONT_FACING?NORMAL:-NORMAL;
    ALBEDO=c;
    ROUGHNESS=.85;
}
