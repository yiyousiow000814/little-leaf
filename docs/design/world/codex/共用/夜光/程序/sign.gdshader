shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D masks:filter_linear_mipmap;
uniform vec3 board:source_color;
uniform vec3 ink:source_color=vec3(.13,.07,.06);
uniform float energy=1.3;
uniform vec2 cells=vec2(1.);
uniform int icon_a;uniform int icon_b;
void fragment(){
 vec2 q=UV*cells;vec2 f=fract(q);int k=int(floor(q.y))%2==0?icon_a:icon_b;
 vec2 g=(f-.5)*1.32+.5;
 float m=0.;
 if(all(greaterThan(g,vec2(.01)))&&all(lessThan(g,vec2(.99))))m=smoothstep(.35,.6,texture(masks,(vec2(float(k%8),float(k/8))+g)/8.).a);
 vec2 e=min(UV,1.-UV);
 float lamp=.80+.30*smoothstep(0.,.35,min(e.x,e.y)*2.2);
 ALBEDO=mix(board*lamp*energy,ink*board*.35,m);
}
