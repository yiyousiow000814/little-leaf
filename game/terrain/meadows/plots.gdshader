shader_type spatial;
render_mode cull_disabled, world_vertex_coords;

uniform sampler2D field : filter_nearest,repeat_disable;
uniform sampler2D palette : filter_nearest,repeat_disable;
uniform sampler2D terrain : filter_linear,repeat_disable;
uniform sampler2D water_map : filter_linear,repeat_disable;
uniform vec2 origin;
uniform sampler2D fine_lift : filter_linear,repeat_disable;
uniform sampler2D bore : filter_linear,repeat_disable;
uniform bool blades=false;
const vec2 EXTENT=vec2(28008.,17604.);
varying vec3 p;
varying vec3 dye;
varying float blade;
varying float shape;
varying vec2 axis;
float hash(vec2 v){
    vec3 p3=fract(v.xyx*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float fleck(vec2 a) {
    vec2 i=floor(a), f=fract(a);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec4 swatch(vec2 id) {
    return texelFetch(palette,ivec2(int(round(id.x*255.)),0),0);
}
float terrain97(vec2 xz){
    return textureLod(terrain,xz/EXTENT,0.).r+textureLod(fine_lift,(xz-origin+.5)/97.,0.).r;
}
void vertex(){
    blade=0.;
    dye=vec3(0.);
    p=VERTEX;
    shape=0.;
    axis=vec2(1.,0.);
    if(blades){
        // One instance covers a clump two metres wide, with individual
        // heads rooted on the local terrain. Distant rows use the field tint.
        vec2 c=MODEL_MATRIX[3].xz;
        vec2 uv=(c-origin)/96.;
        vec2 attr=textureLod(field,uv,0.).rg;
        vec4 crop=swatch(attr);
        float kind=round(crop.a*255.);
        if(kind==1. || (kind>=3. && kind<=6.)){
            float a=attr.y*3.14159265;
            vec2 along=vec2(cos(a),sin(a));
            vec2 across=vec2(-along.y,along.x);
            vec2 offset=VERTEX.xz-c;
            float spacing=kind==1.? .215 : kind==4.? .53 : .31;
            vec2 ground=c+UV;
            float row=dot(ground,across);
            ground+=across*(floor(row/spacing+.5)*spacing-row)*.88;
            float id=hash(floor(ground*9.));
            float growth=(kind==1.?.927:kind==4.?.39:kind==6.?1.05:.53)*(.8+.35*id);
            growth*=1.-smoothstep(31.,48.,distance(ground,CAMERA_POSITION_WORLD.xz));
            float y=terrain97(ground);
            blade=VERTEX.y;
            if(textureLod(field,(ground-origin)/96.,0.).r!=attr.r)growth=0.;
            float breeze=sin(TIME*1.5+dot(ground,vec2(.43,.23)))*.058+sin(TIME*.88+ground.x*.57)*.044;
            VERTEX.xz=ground+offset-UV+along*(breeze+.082*(id-.5))*blade*blade;
            VERTEX.y=y-.058+growth*blade;
            dye=crop.rgb*mix(.82,1.12,blade)*(.89+.14*id);
            if(kind==5. && blade>.72)dye=mix(dye,id<.5?vec3(1.,.94,.75):vec3(1.,.74,.36),.78);
            if(kind==1. && blade>.72)dye=mix(dye,vec3(1.,.87,.50),.72);
            NORMAL=vec3(0.,1.,0.);
            p=VERTEX;
            shape=kind;
        }else{
            VERTEX=vec3(c.x,-500.,c.y);
        }
    }else{
        VERTEX.y=terrain97(VERTEX.xz)+.016;
        p=VERTEX;
    }
}
void fragment(){
    vec2 w=p.xz;
    if(!blades && !FRONT_FACING)discard;
    if(texture(bore,(w-origin+.5)/97.).r>.45)discard;
    float range=distance(CAMERA_POSITION_WORLD,p);
    vec3 paint=dye;
    ROUGHNESS=.91;
    if(blades){
        NORMAL=normalize(mat3(VIEW_MATRIX)*vec3(0.,1.,0.));
    }else{
        vec2 st=(w-origin)/96.;
        vec2 cell=texture(field,st).rg;
        if(cell.r<.001)discard;
        vec4 crop=swatch(cell);
        float kind=round(crop.a*255.);
        vec3 normal=normalize(cross(dFdy(p),dFdx(p)));
        if(normal.y<0.)normal=-normal;
        NORMAL=normalize(mat3(VIEW_MATRIX)*normal);
        float a=3.14159265*cell.g;
        vec2 line=vec2(-sin(a),cos(a));
        float grain=fleck(w*1.7);
        float clouds=fleck(w*.065);
        paint=crop.rgb*(.865+clouds*.154+grain*.079+.026*fleck(w*9.));
        if(kind!=7. && range<68.){
            vec2 off=st*384.-.5;
            vec2 uv=floor(off);
            vec2 f=fract(off);
            float coverage=0.;
            for(int i=-1;i<=2;i++)for(int j=-1;j<=2;j++){
                vec2 tap=vec2(float(i),float(j));
                float weight=max(0.,1.-.49*length(tap-f));
                if(texture(field,(uv+tap+.5)/384.).x==cell.x)coverage+=weight;
            }
            if(coverage<2.40+(grain-.5)*.42+.27*fleck(w*14.))discard;
        }
        if(kind==0. && crop.g>crop.r){
            float tufts=fleck(w*vec2(11.3,15.7));
            paint*=.92+.17*tufts+.08*fleck(w*.24);
            paint=mix(paint,vec3(.93,.84,.42),smoothstep(.83,.94,tufts)*.24);
        }
        if(kind>=1. && kind<=6.) {
            float pitch=kind==1.?.215:kind==4.?.53:kind==2.?.83:.31;
            if(kind==1.)paint*=.81;
            float stride=dot(w,line)/pitch+(grain-.5)*.09;
            float seam=1.-smoothstep(.12,.46,abs(fract(stride+.5)-.5));
            paint*=.97+(.081*seam-.04)*(1.-smoothstep(.23,1.,fwidth(stride)));
            float ripple=sin(dot(w,vec2(.41,.24))+TIME*1.42+clouds*2.);
            paint*=1.+.035*ripple;
        }
        if(kind==7.){
            if(texture(water_map,w/EXTENT).r>p.y-.025)discard;
            float cover=0.;
            float mass=0.;
            vec2 uv=st*384.-.5;
            for(int ix=-1;ix<=2;ix++)for(int iz=-1;iz<=2;iz++){
                vec2 v=floor(uv)+vec2(float(ix),float(iz));
                float weight=max(0.,1.-.49*length(v-uv));
                cover+=texture(field,(v+.5)/384.).r==cell.r ? weight : 0.;
                mass+=weight;
            }
            cover/=mass;
            if(cover<.55+.05*(grain-.5))discard;
            float edge=smoothstep(.54,.99,cover);
            vec2 grad=vec2(terrain97(w+vec2(1.,0.))-terrain97(w-vec2(1.,0.)),terrain97(w+vec2(0.,1.))-terrain97(w-vec2(0.,1.)));
            vec3 water_normal=normalize(vec3(-grad.x,2.,-grad.y));
            NORMAL=normalize(mat3(VIEW_MATRIX)*water_normal);
            vec2 drift=water_normal.xz;
            float grade=length(drift);
            drift=drift/max(.08,grade);
            float pool=fleck(w*1.85-drift*TIME*.32);
            float wave=fleck(w*vec2(3.36,7.43)-drift*TIME*1.23);
            paint=mix(vec3(.54,.66,.51),paint*(.93+.13*pool),edge);
            paint=mix(paint,vec3(.95,.98,.87),.64*smoothstep(.72,.93,wave)*smoothstep(.54,.88,pool));
            paint+=vec3(.12,.12,.085)*(1.-edge)*smoothstep(.24,.8,pool);
            ROUGHNESS=.48;
        }
    }
    ALBEDO=pow(max(paint,vec3(.001)),vec3(2.18));
}
