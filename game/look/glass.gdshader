shader_type spatial;
render_mode cull_disabled,specular_disabled;
// Clear pane by day; after sunset about half of the rooms are lit, unequally.
uniform float evening=0.;
uniform float shop_clarity=0.;
varying vec3 p;varying vec3 wn;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=MODEL_NORMAL_MATRIX*NORMAL;}
float h(vec3 q){return fract(sin(dot(q,vec3(12.98,78.23,37.72)))*4375.85);}
void fragment(){
 vec3 n=normalize(wn);
 vec2 along=vec2(dot(vec2(n.z,-n.x),p.xz),p.y);
 vec3 cell=vec3(floor(along/vec2(2.7,2.9)),floor(dot(n.xz,p.xz)*.4));
 float k=h(mod(cell,97.)+.5);
 float on=step(.46,k)*evening;
 float bright=mix(.45,1.,fract(k*7.3));
 vec3 r=reflect(-normalize(CAMERA_POSITION_WORLD-p),n);
 float band=smoothstep(.55,.95,sin(dot(r,vec3(3.4,5.1,2.4))*1.4+along.x*.9));
 ALBEDO=mix(vec3(.24,.48,.68),vec3(.75,.9,1.),band);
  ALBEDO=mix(ALBEDO,vec3(.5,.25,.08),on);
 EMISSION=vec3(1.,.36,.075)*on*bright*.95;
 // Shop panes keep the display legible behind the reflection.
 ALPHA=mix(mix(.30,.46,band)*(1.-shop_clarity),mix(.80,.48,shop_clarity),on);
 ROUGHNESS=.4;
}
