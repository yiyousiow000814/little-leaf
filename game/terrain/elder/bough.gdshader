shader_type spatial;
render_mode cull_disabled, diffuse_burley;

uniform float daylight = 1.0;
varying vec3 wood;
varying vec3 view_point;

void vertex(){
    wood = VERTEX;
    view_point = (MODELVIEW_MATRIX * vec4(VERTEX,1.0)).xyz;
}
void fragment(){
    vec3 cp = cross(dFdx(view_point), dFdy(view_point));
    vec3 n = dot(cp,cp) > 1e-18 ? normalize(cp) : VIEW;
    NORMAL = faceforward(n,-VIEW,n);
    vec3 grain = wood * vec3(1.8, 11.0, 2.3);
    float phase = dot(grain,vec3(1.0)) + 1.3*sin(wood.y*1.4+wood.x*.93);
    float light = 1.0 + .055 * sin(phase) + .035*sin(phase*3.1+sin(wood.x*5.0));
    vec3 pigment = pow(max(COLOR.rgb,vec3(.001)), vec3(2.12));
    ALBEDO = pigment * light;
    ROUGHNESS = .84;
    EMISSION = pigment * (COLOR.a * mix(.92,.13,daylight) + vec3(.134,.076,.025));
}
