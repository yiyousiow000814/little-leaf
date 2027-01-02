shader_type spatial;
render_mode unshaded;
varying vec2 xz;
global uniform vec4 train_wind;
global uniform float train_lamp;
void vertex(){xz=VERTEX.xz;}
void fragment(){
    vec2 p=xz*.55+train_wind.xz*TIME*.17;
    float glint=sin(p.y*4.4+sin(p.x*1.1+TIME*.16))+sin(p.y*7.0+p.x*.82);
    float d=length(VERTEX);
    vec3 color=mix(vec3(.042,.44,.56),vec3(.126,.39,.56),smoothstep(0.,55.,d));
    color+=vec3(.23)*smoothstep(1.73,1.98,glint)*(1.-smoothstep(22.,68.,d));
    float evening=smoothstep(.27,.88,train_lamp);
    vec3 water=mix(color,vec3(.48,.75,.89),smoothstep(50.,460.,d));
    vec3 late=mix(water*vec3(.42,.26,.39),vec3(.59,.25,.22),smoothstep(23.,310.,d));
    ALBEDO=mix(water,late,evening);
}
