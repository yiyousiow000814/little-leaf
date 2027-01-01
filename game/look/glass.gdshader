shader_type spatial;
render_mode cull_disabled,specular_disabled;
// Clear pane by day; after sunset about half of the rooms are lit, unequally.
uniform float evening=0.;
uniform float shop_clarity=0.;
#include "res://town/relative.gdshaderinc"
#include "res://look/palette.gdshaderinc"
varying vec4 pane;
varying vec3 p;varying vec3 wn;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 pane=COLOR;
 wn=MODEL_NORMAL_MATRIX*NORMAL;
 POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);
}
float h(vec3 q){return fract(sin(dot(q,vec3(12.98,78.23,37.72)))*4375.85);}
// Windows share an atlas. A hard room ID per fragment split panes at
// arbitrary map grid lines. Blend neighbouring lighting samples instead.
float room_light(vec3 cell){
 float k=h(mod(cell,97.)+.5);
 return step(.46,k)*mix(.45,1.,fract(k*7.3));
}
float row_light(vec3 q){
 vec3 i=floor(q);
 vec2 w=smoothstep(vec2(.18),vec2(.82),fract(q.xy));
 return mix(mix(room_light(i),room_light(i+vec3(1.,0.,0.)),w.x),
            mix(room_light(i+vec3(0.,1.,0.)),room_light(i+vec3(1.,1.,0.)),w.x),w.y);
}
void fragment(){
 vec3 n=normalize(wn);
 vec2 along=vec2(dot(vec2(n.z,-n.x),p.xz),p.y);
 // Displays already have lit interiors. A restrained reflection at night
 // keeps the front clear, with a warmer glow beyond the streaming radius.
 float level=0.;
 if(evening>0.){
    if(shop_clarity>0.){
       float range=distance(p.xz,CAMERA_POSITION_WORLD.xz);
       float height=(p.y-CAMERA_POSITION_WORLD.y)/max(range,.1);
       float bounce=mix(.13,.255,smoothstep(-.19,.09,height));
       level=mix(.065,bounce,smoothstep(3.55,6.12,range));
    }else{
       vec3 q=vec3(along/vec2(4.8,3.2),dot(n.xz,p.xz)*.25);
       level=mix(row_light(q),row_light(q+vec3(0.,0.,1.)),smoothstep(.18,.82,fract(q.z)));
    }
 }
 float on=smoothstep(0.,.65,level)*evening;

 vec3 r=reflect(-normalize(CAMERA_POSITION_WORLD-p),n);
 float band=smoothstep(.55,.95,sin(dot(r,vec3(3.4,5.1,2.4))*1.4+along.x*.9));
 ALBEDO=mix(vec3(.24,.48,.68),vec3(.75,.9,1.),band);
 ALBEDO=mix(ALBEDO,vec3(.5,.25,.08),on);
 EMISSION=vec3(1.,.36,.075)*evening*level*.95;
 // Shop panes keep the display legible behind the reflection.
 ALPHA=mix(mix(.30,.46,band)*(1.-shop_clarity),mix(.80,.48,shop_clarity),on);
 // Keep the near view through the real interior. At street distance,
 // the sill, curtain folds and lamp pool stay anchored to the pane.
 if(shop_clarity>0.){
    float veil=smoothstep(3.55,6.12,distance(p.xz,CAMERA_POSITION_WORLD.xz));
    bool tagged=abs(pane.a-.5)<.02;
    vec2 uv=tagged ? pane.rg : vec2(.5,smoothstep(-.25,.28,r.y));
    float seed=tagged ? pane.b : .65;
    float lamp_x=.31+.38*fract(seed*5.);
    float halo=exp(-5.2*dot(uv-vec2(lamp_x,.62),uv-vec2(lamp_x,.62)));
    float occupancy=smoothstep(.24,.32,seed)*(.58+seed*.36);
    float edge=min(uv.x,1.-uv.x);
    float curtain=1.-smoothstep(.06,.105,edge-.135*uv.y*uv.y);
    float fold=.72+.19*cos(uv.x*80.);
    float shelf_height=.17+.13*fract(seed*4.77);
    float shelf=1.-smoothstep(.012,.023,abs(uv.y-shelf_height));
    float col=uv.x*(3.+floor(seed*5.))+seed;
    float jar_width=.18+.09*sin(floor(col)*4.+seed);
    float jar_height=.094+.072*cos(floor(col)*5.+seed);
    float rel_y=uv.y-shelf_height;
    float mouth=1.-smoothstep(jar_height*.62,jar_height*.91,rel_y);
    float profile=jar_width*mix(.46,1.,mouth);
    float rim=abs(fract(col)-.5);
    float lip=1.-smoothstep(.005,.016,abs(rel_y-jar_height+.013));
    float crock=(1.-smoothstep(-.003,.012,max(max(-rel_y,rel_y-jar_height),(rim-profile-.045*lip)*.22)))
                *smoothstep(.12,.35,fract(floor(col)*.77+seed));
    float shade=1.-.67*curtain*fold-.45*max(shelf,crock);
    float line=uv.x-.41*uv.y-.18;
    float blur=min(.12,fwidth(line));
    float streak=1.-smoothstep(.014,.043+blur,abs(line));
    streak+=.42*(1.-smoothstep(.003,.021+blur,abs(line-.083)));
    vec3 sky=mix(vec3(.032,.056,.086),vec3(.24,.444,.635),smoothstep(.05,1.,uv.y));
    vec3 day_view=(sky+vec3(.12,.102,.08)*halo)*(.55+.45*shade)+streak*vec3(.15,.18,.195);
    vec3 night_view=vec3(.013,.025,.05)+vec3(1.,.638,.289)*occupancy*(.088+.66*halo)*shade;
    ALBEDO=mix(ALBEDO,day_view*.23,veil);
    EMISSION=mix(EMISSION,mix(day_view*.85,night_view,evening),veil);
    ALPHA=mix(ALPHA,1.,veil);
 }
 // Real furnished displays need only the faint sky reflection.
 if(abs(pane.a-.19)<.003 && pane.r<.05 && shop_clarity==0.){
    // Two pale highlights swept across the street-facing pane.
    float span=fract((along.x-.58*along.y)*.353+.14);
    float aa=min(.04,fwidth((along.x-.58*along.y)*.353));
    float stripe=1.-smoothstep(.028,.041+aa,abs(span-.51));
    stripe+=.55*(1.-smoothstep(.004,.012+aa,abs(span-.565)));
    float sunlit=(1.-evening)*smoothstep(.65,2.35,distance(p.xz,CAMERA_POSITION_WORLD.xz));
    ALPHA=.22+.065*band+.125*stripe*sunlit;
    ALBEDO=vec3(.29,.168,.09);
    EMISSION=mix(vec3(.74,.37,.143),vec3(.18,.092,.037),evening)+vec3(.31,.27,.23)*stripe*sunlit;
 }
 // Leaf 864. Real rooms and half-height curtains behind recessed panes.
 // A daylight reflection belongs to the outside face only.
 if(shop_clarity==0. && pane.r==0. && (abs(pane.a-.23)<.003 || abs(pane.a-.27)<.003)){
    bool upper=abs(pane.a-.27)<.003;
    float height=pane.g;
    float light=upper ? step(.57,pane.b)*(.37+.22*pane.b) : .40;
    float ramp=along.x-.73*along.y;
    float d=abs(fract(ramp*.38)-.5);
    float edge=clamp(fwidth(ramp)*.38,.001,.08);
    float sheen=1.-smoothstep(.035,.035+edge,d);
    sheen+=.57*(1.-smoothstep(.008,.008+edge,abs(d-.067)));
    float glare=(1.-evening)*sheen;
    float outside=step(0.,dot(wn,CAMERA_POSITION_WORLD-p));
    vec3 tint=mix(vec3(.20,.134,.088),vec3(.082,.053,.034),evening);
    ALBEDO=tint;
    EMISSION=vec3(.18,.104,.053)*(1.-evening)+vec3(.44,.32,.24)*glare;
    EMISSION+=out_lin(hex_lin(vec3(1.,209./255.,128./255.)))*evening*light*(.45+.56*smoothstep(.15,.78,height));
    // The two occupied rooms should still read as warm from across
    // the bend. Leave the unlit rooms and the interior view clear.
    float interior_glow=upper ? evening*smoothstep(.40,.52,light) : 0.;
    ALPHA=mix(.08,.30+.18*glare-.10*evening+.32*interior_glow,outside);
 }
 // Surveyed clear sash. Keep the view into real rooms open.
 if(shop_clarity==0. && UV.x< -1.99 && UV.y< -1.99){
    float room=pane.b;
    float warm=step(.56,room)*evening;
    float pool=1.-smoothstep(.06,.75,length(pane.rg-vec2(.32+.32*room,.73)));
    ALBEDO=mix(vec3(.19,.28,.34),vec3(.24,.115,.04),warm);
    EMISSION=vec3(1.,.638,.216)*warm*(.18+.59*pool);
    ALPHA=FRONT_FACING ? mix(.21+.12*band,.46,warm) : .09;
 }
 // Wheat Hill. Keep the transmitted room visible below a sky reflection.
 if(all(lessThan(abs(p.xz-vec2(7386.,8598.)),vec2(336.,312.)))){
    float fresco=pow(1.-clamp(abs(dot(normalize(NORMAL),VIEW)),0.,1.),3.);
    vec3 reflected=mix(vec3(.83,.92,.97),vec3(.53,.72,.90),smoothstep(.0,.6,r.y));
    reflected=out_hex(reflected);
    ALBEDO*=evening;
    EMISSION+=reflected*(1.-evening);
    ALPHA=mix(.235+.095*band+.28*fresco,ALPHA,evening);
 }
 ROUGHNESS=.4;
}
