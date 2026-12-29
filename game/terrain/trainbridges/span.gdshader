shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;

varying vec3 world;
varying float kind;

void vertex() {
    world = (MODEL_MATRIX * vec4(VERTEX,1.)).xyz;
    kind = COLOR.a * 255.;
    if(kind>1.5) {
        world.y += .015*sin(3.*TIME + world.x*1.1 + world.z);
        VERTEX.y=world.y;
    }
}

void fragment() {
    vec3 n = normalize(cross(dFdx(world),dFdy(world)));
    vec3 view_normal = mat3(VIEW_MATRIX)*n;
    NORMAL = dot(view_normal,VIEW) < 0. ? -view_normal : view_normal;
    vec3 c = COLOR.rgb;
    if (kind>0.5 && kind<1.5) {
        vec2 q = vec2(abs(n.x)>abs(n.z)?world.z:world.x,world.y);
        q /= vec2(1.05,.48);
        vec2 footprint=fwidth(q);
        q.x+=.5*mod(floor(q.y),2.);
        vec2 border=abs(fract(q)-.5);
        float joint=smoothstep(.46,.50,max(border.x,border.y));
        float patch=sin(dot(mod(floor(q),32.),vec2(4.2,5.7)));
        c *= 1.+(.044*patch-.115*joint)*(1.-smoothstep(.08,.56,max(footprint.x,footprint.y)));
    }
    if(kind>1.5) {
        c *= .91+.08*sin(2.*TIME+world.z*5.);
        EMISSION = c*.12;
    }
    ALBEDO = pow(c,vec3(2.2));
    ROUGHNESS = .87;
}
