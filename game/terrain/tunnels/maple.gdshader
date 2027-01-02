shader_type spatial;
render_mode diffuse_lambert_wrap,specular_disabled;
varying vec3 site;
varying vec3 orient;
void vertex(){
    site=VERTEX;
    orient=NORMAL;
}
void fragment(){
    vec3 tint=pow(COLOR.rgb,vec3(2.2));
    float lamp=step(.7,COLOR.a);
    vec2 st=abs(orient.y)>.9 ? site.xz : vec2(site.x+site.z,site.y);
    vec2 p=st/.6;
    float checker=mod(floor(p.x)+floor(p.y),2.);
    float fine=1.-smoothstep(.02,.24,max(fwidth(p.x),fwidth(p.y)));
    vec2 joints=abs(fract(p)-.5);
    float grout=smoothstep(.479,.494,max(joints.x,joints.y));
    float oak=1.-smoothstep(.25,.31,abs(COLOR.a-.27)*5.);
    float slab=step(.64,COLOR.b)*(1.-lamp);
    float parquet=sin(st.y*110.+sin(st.x*3.)+.4*sin(st.y*32.));
    tint*=1.-fine*(.12*grout*slab+.081*checker*step(.31,COLOR.a)*(1.-lamp)+.041*parquet*oak);
    float ceiling=1.-.13*max(-orient.y,0.);
    float ambient=.28+.16*max(0.,orient.y);
    ALBEDO=tint;
    ROUGHNESS=.88;
    EMISSION=tint*(ambient*ceiling+lamp*1.98);
}
