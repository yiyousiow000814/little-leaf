// Sparse 32 m pages cover the bore footprint only. Red is rail/road
// elevation, green side clearance, blue depth, alpha a discrete lamp ID.
uniform sampler2D tunnel_index : filter_nearest, repeat_disable;
uniform sampler2D tunnel_cells : filter_linear, repeat_disable;
uniform sampler2D tunnel_lights : filter_nearest, repeat_disable;
uniform vec3 lamp_color : source_color;
uniform float lamp_radius;
uniform float tunnel_night = 0.;
uniform bool has_tunnels = false;

vec3 underground(vec3 p,vec3 eye) {
    vec3 result=vec3(0.);
    if (has_tunnels) {
        vec2 tile=floor(p.xz/32.);
        float code=textureLod(tunnel_index,(tile+.5)/vec2(1024.,512.),0.).r;
        float id=abs(code)-1.;
        if (id>=0.) {
            vec2 xy=vec2(mod(id,32.),floor(id/32.))*34.+mod(p.xz,32.)+1.;
            vec4 cell=textureLod(tunnel_cells,xy/vec2(textureSize(tunnel_cells,0)),0.);
            if (code<0.) {
                vec2 other=vec2(mod(id+1.,32.),floor((id+1.)/32.))*34.+mod(p.xz,32.)+1.;
                vec4 upper=textureLod(tunnel_cells,other/vec2(textureSize(tunnel_cells,0)),0.);
                if (abs(p.y-upper.r-2.5)<abs(p.y-cell.r-2.5)) {
                    cell=upper;
                    xy=other;
                }
            }
            float h=p.y-cell.r;
            float inside=smoothstep(-2.,-1.4,h)*(1.-smoothstep(6.55,7.,h));
            inside*=smoothstep(0.,1.,cell.g)*smoothstep(.0,10.,cell.b);
            if (inside>.0) {
                int lamp=int(texelFetch(tunnel_cells,ivec2(xy),0).a+.5);
                vec3 light_pos=texelFetch(tunnel_lights,ivec2(lamp,0),0).xyz;
                float dist=distance(light_pos,p);
                float halo=1.-smoothstep(.0,lamp_radius,dist);
                float realtime=1.-smoothstep(18.,32.,distance(eye,light_pos));
                result=vec3(inside,halo,realtime);
            }
        }
    }
    return result;
}

// Keep the real light contribution small and fade the matching baked
// component over the same interval. No dependency on time of day inside.
float illuminate(vec3 eye,vec3 p, vec3 diffuse, inout vec3 albedo, inout vec3 glow) {
    vec3 field=underground(p,eye);
    if (field.x>0.) {
        vec3 bore_indirect=diffuse*(vec3(.212,.223,.254)+lamp_color*field.y*.97*(1.-.06*field.z));
        vec3 light=OUTPUT_IS_SRGB ? pow(max(bore_indirect,vec3(0.)),vec3(.45455)) : bore_indirect;
        albedo=mix(albedo,diffuse*.006,field.x);
        light*=mix(1.,OUTPUT_IS_SRGB?.844:.71,tunnel_night);
        glow=mix(glow,light,field.x);
    }
    return field.x;
}
