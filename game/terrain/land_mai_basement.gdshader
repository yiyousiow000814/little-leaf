shader_type spatial;
render_mode cull_disabled, fog_disabled,ambient_light_disabled,specular_disabled;
uniform bool receive_canopy=false;
uniform bool chart_active=false;
global uniform vec4 mai_cycle;
uniform sampler2D habitat : filter_linear_mipmap,repeat_disable,hint_default_black;
uniform sampler2D coast : filter_linear, repeat_disable;
uniform sampler2D ground : filter_linear, repeat_disable;
uniform sampler2D runoff : filter_linear, repeat_disable;
uniform sampler2D zones : filter_linear, repeat_disable;
uniform sampler2D shape_map : filter_linear, repeat_disable;
uniform sampler2D pigment : filter_linear_mipmap, repeat_enable;
uniform bool connected=false;
uniform bool fine_page=false;
// Only connected Maiqiu source page 9_11 while its author ground is mounted.
uniform bool mai_basement_cut=false;
uniform vec2 mai_basement_quad[4];
uniform sampler2D lift : filter_linear,repeat_disable;
uniform sampler2D local_tint : filter_linear,repeat_disable;
uniform sampler2D tunnel_cut : filter_linear,repeat_disable;
uniform sampler2D inland : filter_linear,repeat_disable;
uniform vec4 stepped_pool = vec4(0.);
uniform sampler2D dryland : filter_linear,repeat_disable;
uniform sampler2D earth_tint : filter_linear,repeat_disable;
uniform sampler2D ocean_tint : filter_linear,repeat_disable;
uniform vec2 corner;
// Up to three districts currently share a terrain page. Only their colour
// is feathered. Road cuts, culverts and collision heights stay exact.
uniform vec4 survey_bounds[8];
uniform int survey_count=0;
uniform bool shell_island = false;
uniform int layer = 0; // bed, inland water, sea
uniform float clock_s = 0.0;
uniform float aerial = 0.0;
uniform int wall_count=0;
global uniform vec4 dd_look;
global uniform vec3 dd_grass; // 只有樱花小镇不是 1
vec3 dd_meadow(vec3 c){return dd_grass==vec3(1.)?c:min(c*mix(vec3(1.),dd_grass,smoothstep(0.,.07,c.g-max(c.r,c.b))),vec3(.95));}
varying vec3 rock_normal;
varying flat float wall_mix;
varying vec3 p;
varying vec2 uv;
varying float water_margin;
const vec2 extent = vec2(28008.,17604.);
#include "res://terrain/worldlight.gdshaderinc"
#include "res://terrain/reflection/clip.gdshaderinc"
#include "res://terrain/reflection/waves.gdshaderinc"
float n(vec2 st){return texture(pigment,st/512.).r;}
float wash(vec2 st){return n(st)*.52+n(st*2.37)*.28+n(st*5.8)*.14+n(st*14.)*.06;}
float bed(vec2 st){return textureLod(ground,st,0.).r;}
// #740 export.py palettes in sRGB, with distances in the map's 9 m units.
vec3 sea_tint(float d){
 vec3 c=mix(vec3(174,224,217),vec3(142,208,211),clamp(d/10.,0.,1.));
 c=mix(c,vec3(108,186,203),clamp((d-10.)/22.,0.,1.));
 c=mix(c,vec3(81,159,187),clamp((d-32.)/48.,0.,1.));
 c=mix(c,vec3(62,135,169),clamp((d-80.)/90.,0.,1.));
 return mix(c,vec3(48,112,149),clamp((d-170.)/160.,0.,1.))/255.;
}
vec3 meadow(float h){
 vec3 c=mix(vec3(195,207,152),vec3(188,208,143),clamp(h/30.,0.,1.));
 c=mix(c,vec3(171,198,131),clamp((h-30.)/90.,0.,1.));
 c=mix(c,vec3(149,179,116),clamp((h-120.)/140.,0.,1.));
 c=mix(c,vec3(147,160,122),clamp((h-260.)/120.,0.,1.));
 return mix(c,vec3(178,172,160),clamp((h-380.)/260.,0.,1.))/255.;
}
#include "res://terrain/cover/ground_paint.gdshaderinc"
#include "res://terrain/relief.gdshaderinc"
#include "res://terrain/canyon.gdshaderinc"
#include "res://terrain/littoral.gdshaderinc"
#include "res://terrain/snowline.gdshaderinc"
#include "res://terrain/places/kasa_snow.gdshaderinc"
#include "res://terrain/places/kasa_ice.gdshaderinc"
void vertex(){
 rock_normal=NORMAL;
 wall_mix=VERTEX_ID<wall_count?.61:.39;
 vec3 v=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 if(layer<2){
  v.xz=min(v.xz,extent-3.);
  VERTEX.xz=v.xz-MODEL_MATRIX[3].xz;
  // The clipped replacement mesh already carries the old triangle
  // height or author cap in its vertices. All ordinary terrain keeps
  // the original height sampling path, including every other region.
  bool mai_basement_surface=mai_basement_cut && connected && fine_page && layer==0 && UV.y==17.;
  if(!mai_basement_surface){
  if(!(connected && layer==1 && UV.y>1.5))
   v.y= (layer==0 ? textureLod(ground,v.xz/extent,0.).r : textureLod(runoff,v.xz/extent,0.).r)+VERTEX.y;
  if(layer==0 && connected && fine_page) {
    // Surveyed terrain offsets precede the seasonal layer.
    vec2 local_uv=(v.xz-corner+.5)/769.;
    v.y+=textureLod(lift,local_uv,0.).r;
  }
  if(layer==0 && connected)v.y+=kasa_sample(v.xz).r*1.275;
  if(layer==0 && !connected && VERTEX.y==0.){
    v.y=inset_height(v,CAMERA_POSITION_WORLD);
    v.y=shoreline(v);
    vec2 rim_uv=(v.xz-vec2(13950.,6240.)+.5)/vec2(1572.,660.);
    if(all(lessThan(abs(rim_uv-.5),vec2(.5)))){
      vec4 wash_map=textureLod(valley,rim_uv,0.);
      v.y=mix(v.y,textureLod(ground,v.xz/extent,0.).r,smoothstep(0.,.5,max(wash_map.r,wash_map.g)));
      v.y+=18.*textureLod(canyon_rim,rim_uv,0.).r-3.5*wash_map.a;
    }
  }
  }
  VERTEX.y=v.y;
 }
 p=v;
 uv=v.xz/extent;
 water_margin=UV.y;
}
bool inside_portal(vec3 mouth,vec2 out_dir){
 vec2 rel=p.xz-mouth.xz;
 float forward=dot(rel,out_dir);
 return forward>-6. && forward<1.5 && abs(dot(rel,vec2(-out_dir.y,out_dir.x)))<13.25 && p.y<mouth.y+6.3 && p.y>mouth.y-.25;
}
#include "res://terrain/places/forecourts.gdshaderinc"
// B40. Use the authored boundary, including the narrow west throat.
// Leave the water pass and the distant relief untouched.
uniform bool dong_road=false;
uniform sampler2D dong_mask:filter_linear,repeat_disable;
uniform bool ring_road=false;
uniform sampler2D ring_mask:filter_linear,repeat_disable;
uniform bool maple_river=false;
const vec2 river_bank[15] = vec2[15](
 vec2(-72.0,-8.4),
 vec2(-54.0,-10.4),
 vec2(-49.5,-11.1),
 vec2(-37.0,-11.6),
 vec2(-35.5,-22.0),
 vec2(-14.0,-26.5),
 vec2(7.0,-29.0),
 vec2(17.0,-30.0),
 vec2(30.0,-34.5),
 vec2(88.0,-34.5),
 vec2(88.0,31.0),
 vec2(52.0,33.0),
 vec2(40.0,40.0),
 vec2(-20.0,46.0),
 vec2(-72.0,46.0));
bool river_site(vec2 pos){
 vec2 q=pos-vec2(25020.,7210.);
 if(q.x< -72. || q.x>88. || q.y< -34.5 || q.y>46.)return false;
 bool inside=false;
 vec2 a=river_bank[14];
 for(int i=0;i<15;i++){
  vec2 b=river_bank[i];
  if((a.y>q.y)!=(b.y>q.y)){
   if(q.x<(b.x-a.x)*(q.y-a.y)/(b.y-a.y)+a.x)inside=!inside;
  }
  a=b;
 }
 return inside;
}
// Exact author quad in local metres: same native points and cross
// product as MaiBasementCut.inside. No raster/one-metre feather.
bool mai_basement_inside(vec2 at){
 if(at.x<7307. || at.x>7318. || at.y<8645. || at.y>8656.)return false;
 vec2 q=at-vec2(7307.,8645.);
 for(int i=0;i<4;i++){
  vec2 a=mai_basement_quad[i], b=mai_basement_quad[(i+1)%4];
  vec2 e=b-a, d=q-a;
  if(e.x*d.y-e.y*d.x<0.)return false;
 }
 return true;
}
void fragment(){
 if(mai_basement_cut && connected && fine_page && layer==0){
  bool inside=mai_basement_inside(p.xz);
  bool replacement=water_margin==17.;
  if((inside && !replacement) || (!inside && replacement))discard;
 }
 if(dong_road && (layer==3 || (layer==0 && fine_page)) && all(lessThan(abs(p.xz-vec2(14750.,6830.)),vec2(240.,80.)))
    && texture(dong_mask,(p.xz-vec2(14510.,6750.))/vec2(480.,160.)).r>.5)discard;
 if(ring_road && layer==0 && fine_page && all(lessThan(abs(p.xz-vec2(4140.,2840.)),vec2(120.,90.)))
    && texture(ring_mask,(p.xz-vec2(4020.,2750.))/vec2(240.,180.)).r>.5)discard;
 if(maple_river && layer==0 && river_site(p.xz))discard;
 if(water_cut(CAMERA_VISIBLE_LAYERS,p.y))discard;
 if(connected && layer==0 && leaf_stairs(p.xz))discard;
 if(connected && layer==0 && (inside_portal(vec3(8125.06,163.82,10347.837),vec2(.970896,-.239503))
        || inside_portal(vec3(26703.54,84.95,11272.17),vec2(.123404,-.992357))))discard;
 if(shell_island && layer==0 && all(lessThan(abs(p.xz-vec2(5826.,16017.)),vec2(369.,306.))))discard;
 // Differentiate the small view-space offsets first. Subtracting two
 // interpolated atlas positions loses millimetres near the east coast.
 vec3 footprint_pos=mat3(INV_VIEW_MATRIX)*VERTEX;
 vec3 area=cross(dFdy(footprint_pos),dFdx(footprint_pos));
 vec3 facet=dot(area,area)>1.e-22 ? normalize(area) : vec3(0.,1.,0.);
 vec3 eye=CAMERA_POSITION_WORLD;
 vec3 ray=normalize(p-eye);
 float dist=distance(p,eye);
 vec2 st=p.xz;
 vec4 biome=texture(zones,uv);
 vec4 shade=texture(coast,uv);
 vec4 info=texture(shape_map,uv);
 float h=bed(uv);
 vec2 outside=max(abs(st-extent*.5)-extent*.5,vec2(0.));
 if(layer==2)h=mix(min(h,0.),-120.,smoothstep(0.,750.,length(outside)));
 float broad=wash(st*.0037);
 float mid=wash(st*.026);
 float small=wash(st*.26);
 float clouds=smoothstep(.33,.81,wash(st*.00173+clock_s*.026));
 vec2 ripple=vec2(.5);
 vec3 c=vec3(0.);
 vec4 gorge_map=textureLod(canyon_map,(st-vec2(13950.,6240.)+.5)/vec2(1572.,660.),0.);
 if(layer==3){
  // Leave space where the new mountain roads cut through the older red-rock set.
  if(connected && ((distance(p.xz,vec2(14814.,6286.))<57. && p.y<222.) ||
        distance(p.xz,vec2(14556.7,6790.57))<34. ||
        distance(p.xz,vec2(14958.9,6841.8))<34.))discard;
  vec3 normal=facet;
  if(dot(normal,ray)>0.)normal=-normal;
  if(dot(rock_normal,rock_normal)>.1){
   vec3 soft=normalize(rock_normal);
   if(dot(soft,normal)<0.)soft=-soft;
   // Keep the break between planes but soften isolated triangle highlights.
   float blend=wall_mix;
   if(wall_mix>.5)blend+=.28*(1.-smoothstep(.6,.94,dot(normal,soft)));
   normal=normalize(mix(normal,soft,blend));
  }
  c=gorge(p,normal,c,gorge_map,dist,true);
 }else if(layer==0 || layer==4){
  vec2 d=6./extent;
  vec3 norm=normalize(vec3(bed(uv-vec2(d.x,0))-bed(uv+vec2(d.x,0)),12.,bed(uv-vec2(0,d.y))-bed(uv+vec2(0,d.y))));
  vec3 geometric=facet;
  if(geometric.y<0.)geometric=-geometric;
  norm=normalize(mix(norm,geometric,(layer==4?.64:.19)*(1.-smoothstep(40.,240.,dist))));
  float gradient=1.-norm.y;
  float cliff=smoothstep(.068,.264,gradient+.16*(mid-.5)+.094*(small-.5));
  float grit=.5*(broad-.5)+.26*(mid-.5)+.094*(small-.5);
  float dry=clamp(biome.r+grit*1.5*biome.r*(1.-biome.r),0.,1.);
  float slope=length(norm.xz)/max(norm.y,.01);
  float snow=smoothstep(460.,560.,h+grit*177.-max(slope-.55,0.)*350.)*(1.-dry);
  snow=clamp(snow+smoothstep(.38,.62,biome.g+(mid-.5)*.15)*(1.-smoothstep(.9,1.3,slope)*.8),0.,1.);
  float broken=field(st/106.).r-.5;
  snow*=1.-.92*smoothstep(.83,1.75,slope+broken*.72);
  float thaw=connected?thaw_influence(st):0.;
  if(thaw>0.) {
   // Broad melt interleaved with drifts, revealing grass then bare rock.
   float cover=thaw_cover(p);
   float drift=.45*broken+.36*(mid-.5)+.14*(small-.5)+.085*norm.z;
   float patches=mix(cover,smoothstep(.35,.64,cover+drift),.59);
   snow=mix(snow,patches*(1.-.85*smoothstep(.68,1.54,slope)),thaw);
  }
  cliff=clamp(cliff+broken*1.75*cliff*(1.-cliff),0.,1.);
  vec3 grass=mix(meadow(h),vec3(.827,.803,.588),smoothstep(-.15,.23,grit)*.48);
  float moisture=smoothstep(.04,.42,.55*(mid-.5)+.82*(broad-.5)+.27*(small-.5)+norm.z*.22);
  grass=mix(grass,vec3(.494,.661,.397),.67*moisture);
  vec3 sand=mix(vec3(236,214,162),vec3(232,201,141),smoothstep(0.,100.,h));
  sand=mix(sand,vec3(218,174,124),smoothstep(100.,180.,h));
  sand=mix(sand,vec3(194,138,94),smoothstep(180.,300.,h));
  grass=mix(grass,sand/255.,dry);
  float near_water=1.-smoothstep(.07,.81,info.a);
  grass=mix(grass,vec3(.46,.655,.373),near_water*.51);
  vec4 ecology=texture(habitat,uv);
  float hollow=ecology.b-.5;
  float soil=clamp(ecology.g*.81+.42*(mid-.5)+.18*small,0.,1.);
  float fertile=(1.-dry)*(1.-cliff)*(1.-snow);
  vec3 grasses=mix(vec3(.828,.791,.483),vec3(.319,.597,.325),soil);
  grass=mix(grass,grasses,.65*fertile);
  grass*=mix(vec3(1.),vec3(.451,.663,.545),min(1.,ecology.r*1.69)*fertile);
  float strand=info.b+.075*(mid-.5)+.022*(small-.5);
  float beach=(1.-smoothstep(2.8,8.,h))*(1.-smoothstep(.045,.264,strand))*(1.-smoothstep(.01,.2,shade.b));
  grass=mix(grass,vec3(.926,.863,.682),beach);
  float fracture=wash(vec2((st.x+st.y)*.047,h*.17+mid*2.3));
  vec3 stone=mix(vec3(.54,.523,.49),vec3(.79,.755,.687),.65*broad+.35*fracture);
  stone=mix(stone,mix(vec3(.605,.335,.218),vec3(.881,.692,.49),fracture),dry);
  vec3 planes=p*vec3(.019,.027,.019);
  planes.y+=(st.x*.0047+st.y*.0017)+.062*(mid-.5);
  vec4 bedding=project_stone(planes,norm*norm);
  float strata=smoothstep(.21,.84,bedding.r*.61+fracture*.29+.155*mid);
  float cool=smoothstep(-.34,.21,dot(norm,vec3(.56,-.23,-.66))+.33*(broad-.5));
  stone=mix(stone,mix(vec3(.352,.383,.464),vec3(.769,.722,.648),strata),.62*(1.-dry));
  stone*=mix(vec3(1.),vec3(.788,.85,.96),cool*.65);
  float face_break=(bedding.r-.46)*.57+(mid-.5)*.43;
  cliff=clamp(cliff+cliff*(1.-cliff)*face_break*2.6,0.,1.);
  c=mix(grass,stone,cliff);
  c=mix(c,mix(vec3(.897,.922,.978),vec3(.997,.995,1.),mid),snow);
  if(connected) {
    vec3 painted=texture(earth_tint,uv).rgb;
    if(fine_page){
      vec2 local_uv=(st-corner+.5)/769.;
      if(texture(tunnel_cut,local_uv).r>.45)discard;
      vec4 town=texture(local_tint,local_uv);
      float coverage=town.a;
      if(survey_count>0 && coverage>0.){
        float edge=-25.;
        for(int i=0;i<survey_count;i++){
          vec4 bounds=survey_bounds[i];
          vec2 gap=min(st-bounds.xy,bounds.zw-st);
          edge=max(edge,min(gap.x,gap.y));
        }
        float reach=148.+(wash(st*.008)-.5)*118.+(broad-.5)*95.;
        coverage*=smoothstep(-12.,reach,edge);
      }
      painted=mix(painted,town.rgb,coverage);
    }
    if(cover_on){
      // A smooth lean from the metre grid, so that a bank does not show its triangles.
      vec3 facing=geometric;
      if(layer==0 && fine_page && dist<220.){
        vec2 at=(st-corner+.5)/769.,e=vec2(1./769.,0.),g=vec2(1.,0.)/extent;
        vec2 fall=vec2(textureLod(lift,at-e.xy,0.).r-textureLod(lift,at+e.xy,0.).r+bed(uv-g.xy)-bed(uv+g.xy),
          textureLod(lift,at-e.yx,0.).r-textureLod(lift,at+e.yx,0.).r+bed(uv-vec2(0.,1./extent.y))-bed(uv+vec2(0.,1./extent.y)));
        facing=normalize(vec3(fall.x,2.,fall.y));
      }
      painted=ground_paint(painted,p,facing,dist,broad,mid,small);
    }
    float coastal=(1.-smoothstep(0.,3.,h))*(1.-texture(dryland,uv).r);
    float keep=max(thaw,max(max(coastal,beach),cliff));
    c=mix(painted*(.902+.125*mid+.071*small),c,.14+keep*.86);
  }
  float diffuse=dot(norm,lightdir);
  float sun=smoothstep(-.15,.32,diffuse)*.42+max(diffuse,0.)*.58;
  float occlusion=clamp(.94+(info.r-.5)*.41+(info.g-.5)*.24,.45,1.21);
  vec3 lit=mix(vec3(.63,.704,.79),vec3(1.197,1.149,1.09),sun)*occlusion;
  lit*=mix(vec3(1.),vec3(.68,.741,.829),shade.r*.78);
  lit*=mix(vec3(1.),vec3(.88,.921,.978),clouds*.55);
  lit*=mix(vec3(1.),vec3(.746,.836,.967),smoothstep(.045,.45,hollow)*.76);
  lit*=1.+smoothstep(.12,.43,-hollow)*.063;
  c*=mix(lit,vec3(1.),.098+.34*aerial);
  c=mix(c,c*vec3(.677,.806,.947),snow*.714*smoothstep(.09,.79,cool));
  c*=1.+(.14+moisture*.12)*(small-.5)+.129*(mid-.5);
  // Dry gravel gives way to a narrow line of wet stones at the waterline.
  float shore_noise=field(twist(st)/14.).b-.5;
  float bank=(1.-smoothstep(1.,5.,-bank_distance(uv)+shore_noise*3.))*smoothstep(.0,.18,shade.b);
  float reed=smoothstep(.291,.749,mid+shore_noise*.53+small*.11);
  vec3 mud=mix(vec3(.469,.422,.284),vec3(.811,.734,.534),small+shore_noise*.39);
  mud=mix(mud,vec3(.428,.582,.293),reed*.814);
  c=mix(c,mud*lit,bank*.85);
  c=finish_ground(p,footprint_pos,norm,c,dist,cliff,dry,snow,beach,bank);
  // Preserve the sunlit pigment on pale packed earth. Leave fresh snow
  // and the distant survey palette alone.
  if(connected && world_density>=0.){
    float high=max(max(c.r,c.g),c.b);
    float peak=max(0.,high-.68);
    float shoulder=(.68+peak/(1.+1.9*peak))/max(high,.68);
    c*=mix(1.,shoulder,(1.-snow)*(1.-smoothstep(80.,380.,dist)));
  }
  if(beach>0.)c=tide_ground(p,c,lit,norm,biome.b,beach,dist);
  if(gorge_map.r>0.)c=gorge(p,norm,c,gorge_map,dist,false);
  if(layer==0 && connected && all(lessThan(abs(st-vec2(10698.,6817.)),vec2(22.,13.)))){
    vec2 q=st-vec2(10698.,6817.);
    float market=1.-smoothstep(.68,1.,length(vec2(q.x/22.,(q.y-q.x*.13)/11.))+.095*(mid-.5));
    float texture_sand=.98+.13*(small-.5)+.14*(wash(q*1.86)-.5)+.066*(wash(q*8.)-.5);
    float verge=1.-smoothstep(.2,1.4,abs(q.y+8.95-q.x*.138)+.36*(small-.5));
    vec3 dust=mix(vec3(.967,.901,.796),vec3(.697,.774,.459),verge)*texture_sand;
    c=mix(c,dust,market);
  }
  // Nanmai: surveyed 14 x 8 m wheat plot across the fields from 11367.
  if(layer==0 && connected && all(lessThan(abs(st-vec2(5592.815,8893.22)),vec2(9.)))){
    vec2 delta=st-vec2(5592.815,8893.22);
    vec2 row=vec2(dot(delta,vec2(.8279,.5614)),dot(delta,vec2(-.5614,.8279)));
    float edge=min(7.-abs(row.x),4.-abs(row.y));
    vec3 corn=vec3(220.,187.,104.)/255.;
    c=mix(c,corn*(.93+.14*mid),smoothstep(.0,.47,edge));
  }
  if(layer==0 && connected && all(lessThan(abs(st-vec2(5722.,8863.)),vec2(14.,15.)))){
    vec2 delta=st-vec2(5713.3,8866.7);
    vec2 yard=vec2(dot(delta,vec2(.9079,-.4192)),dot(delta,vec2(.4192,.9079)));
    float x=yard.x,z=yard.y;
    float reach=smoothstep(2.6,4.5,x)*smoothstep(-9.,-5.5,z)*(1.-smoothstep(8.1,10.3,z))*(1.-smoothstep(15.12,15.82,x+.431*z));
    float trail=abs(x-4.78-.073*z)-.815+.106*sin(z*2.4)+.038*cos(5.1*z);
    // The local survey overrides the terrain colour here. Carry the
    // B02 four-metre paint strokes across its meadow and trail as well.
    vec4 paint=cover_on?texture(paint_map,st*.25):vec4(.5,.5,.5,0.);
    vec2 brush=mix(field(yard*vec2(.39,.15)).rg,paint.rb,.62)-.5;
    float track=smoothstep(4.2,4.85,z)*(1.-smoothstep(-.19,.26,trail+.19*brush.x+.09*(small-.5)));
    float patch=.51+.23*sin(1.4*x-.67*z)+.16*cos(3.*z+.7*x)+.1*sin(4.*x+z);
    vec3 meadow=mix(vec3(.565,.674,.427),vec3(.702,.82,.485),patch)*(.93+.13*small+.19*brush.x+.08*(paint.g-.5));
    float tread=1.-smoothstep(.96,1.15,abs(z-.4)+.083*(small-.5));
    vec3 path_color=vec3(.839,.72,.531)*(.903+.079*mid+.135*small+.25*brush.y+.08*brush.x+.105*paint.a);
    float base_dist=min(length(vec2(x-3.55,min(0.,z-4.63))),
                        length(vec2(x-5.9,max(0.,z-4.44)+max(0.,2.5-abs(z)))));
    float contact=.24*(1.-smoothstep(.1,.47,base_dist));
    contact=max(contact,.38*(1.-smoothstep(.68,1.19,length((yard-vec2(6.95,5.97))*vec2(1.24,.91)))));
    float wear=smoothstep(5.09,5.26,x)*(1.-smoothstep(5.9,6.41,x))*(1.-smoothstep(1.76,2.58,abs(z-.18)+.26*(small-.5)));
    float traffic=max(max(track,tread),wear*.87);
    c=mix(c,mix(meadow,path_color,traffic)*(1.-contact),reach);
  }
  if(layer==0 && connected)c=kasa_finish(c,st,lit,norm,mid,small,broken+.5);
 }else{
  if(layer==1){
   // The border of the height interpolation apron is dry, even on bends.
   float narrow=1.-textureLod(banks,uv,0.).g;
   float channel=max(bank_distance(uv),min((biome.a-.5)*6.,(shade.b-.31)*12.)-6.*(1.-narrow));
   if(connected){
     // Local ponds use their authored surface height. Where a river or
     // lake exists, only its continuous world mesh may write depth.
     if((texture(inland,uv).r>=.43)==(water_margin>1.5))discard;
     // The forest's seven horizontal basins supersede the interpolated
     // survey water only while their complete mesh is on screen.
     if(all(lessThan(abs(st-stepped_pool.xy),stepped_pool.zw)))discard;
   }else if(channel<-.27 || shade.b<.16)discard;
  }
  float depth=max(0.,p.y-h);
  vec2 drift=vec2(.24,.067)*clock_s;
  float swells=wash(st*vec2(.042,.216)+drift);
  float waves=n(st*vec2(.2,1.14)-drift*1.87);
  ripple=vec2(swells,waves);
  float foam=swells*.667+waves*.333;
  float shore_dist=shade.a*330.+(broad-.5)*10.;
  float margin=min(min(st.x,st.y),min(extent.x-st.x,extent.y-st.y));
  // Extend the shallow shelf around the small islet at the northern limit.
  float fade=1.-smoothstep(-580.,490.,margin);
  float north=length((st-vec2(10836.,60.))/vec2(1.32,1.));
  fade*=smoothstep(60.,530.,north);
  c=mix(sea_tint(shore_dist),sea_tint(330.),fade);
  if(connected && layer==2)c=mix(c,texture(ocean_tint,uv).rgb,.72*(1.-fade));
  if(layer==1)c=mix(vec3(.535,.805,.787),vec3(.414,.734,.813),smoothstep(.28,8.6,depth));
  float edge=1.-smoothstep(.08,1.33+.81*mid,depth+foam*.34);
  if(layer==1){
    edge=0.;
    vec2 swell_uv=twist(st);
    vec4 a=field(swell_uv*vec2(.056,.238)+drift*.15);
    vec4 b=field(st*vec2(.14,.043)-drift*.078);
    float wave=a.b*.41+b.b*.34+swells*.25;
    float reflection=pow(1.-clamp(-ray.y,0.,1.),3.);
    float shallows=1.-smoothstep(.10,3.1,depth);
    c=mix(c,vec3(.128,.504,.589),.51);
    c*=.96+.139*(mid-.35);
    c=mix(c,vec3(.536,.808,.753),shallows*.95);
    c=mix(c,vec3(.779,.905,.93),reflection*.68);
    c+=vec3(.095,.143,.156)*(wave-.5);
    c+=vec3(.307,.288,.215)*smoothstep(.686,.84,wave)*(.41+reflection);
    float contact=1.-smoothstep(-.75,2.,bank_distance(uv)+1.8*(a.r-.5));
    c=mix(c,vec3(.437,.695,.567),contact*.81);
    c+=vec3(.095,.104,.071)*smoothstep(.53,.73,wave+contact*.047);
    c+=vec3(.118,.107,.076)*contact*smoothstep(.42,.74,wave);
  }
  float phase=depth*4.1+mid*9.-clock_s*1.45;
  float line=smoothstep(.84,.974,sin(phase))*(1.-smoothstep(.94,2.75,depth))*.46;
  if(layer==1)line=0.;
  if(layer==2){
    float shore=1.-smoothstep(0.,680.,length(outside));
    edge=0.;
    line=0.;
    c=mix(c,shelf(c,st,depth,biome.b,dist,ray.y,foam,shade.r),shore*(1.-aerial)*(1.-smoothstep(1800.,6500.,dist)));
  }
  // In clear daylight the open sea holds a blue body below the reflected sky.
  // Keep surf, shallow reefs and harbour reflections in their own pigments.
  float offshore=0.;
  if(layer==2 && connected){
    offshore=smoothstep(1.7,6.3,depth)*smoothstep(.15,.48,lightdir.y)
        *sun_share*(1.-aerial)*smoothstep(.12,.38,world_tint.g);
    float reach=smoothstep(.04,.65,-ray.y);
    // Reefs and port shallows keep a turquoise bottom even at noon.
    offshore*=1.-.60*reach*(1.-smoothstep(5.,16.,depth));
    vec3 transmitted=mix(vec3(.199,.697,.867),vec3(.135,.533,.757),reach);
    transmitted+=vec3(.055,.084,.047)*(broad-.5)+.034*(mid-.5);
    c=mix(c,transmitted,.86*offshore);
  }
  float glint=smoothstep(.727,.925,foam);
  float path=pow(max(0.,dot(normalize(ray.xz+vec2(.0001)),normalize(lightdir.xz))),8.);
  vec3 still=c;
  c*=.933+.096*broad+.059*mid+.092*(swells-.5)-.116*clouds;
  c+=vec3(.133,.104,.045)*path*(.17+swells);
  if(layer==1)c*=mix(vec3(1.),vec3(.55,.745,.88),shade.r);
  c+=glint*(.11+.59*path)*(1.-.73*offshore);
  c=mix(c,still,.24+.74*aerial);
  if(layer==2 && connected){
    vec2 capillary=st*vec2(.65,3.47)+drift;
    float fine=n(capillary)*.36+n(capillary*1.93-drift*1.81)*.21+.43*swells;
    float fleck=smoothstep(.67,.86,fine)*(1.-smoothstep(.35,1.68,length(fwidth(capillary))));
    c+=vec3(.44,.42,.36)*fleck*offshore*(1.-smoothstep(160.,510.,dist));
  }
  c=mix(c,vec3(.873,.994,.977),clamp(edge*.93+line,0.,1.));
 }
 float low=1.-smoothstep(140.,930.,p.y);
 float haze=(1.-exp(-max(0.,dist-80.)*(.000119+.000108*low)))*(1.-aerial);
 vec3 mist=mix(vec3(.589,.81,.896),vec3(.916,.922,.834),pow(max(0.,dot(ray,lightdir)),3.));
 if(world_density<0.)c=mix(c,mist,haze);
 if(layer==0)c=dd_meadow(c);
 vec3 value=OUTPUT_IS_SRGB?c:mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
 // A11 uses a two-tone sun. This ground already has daylight baked
 // into its colour. Only shadow visibility should dim it across Wheat Hill.
 if(chart_active && layer==0){
  value=mix(world_air(value,dist),mix(world_mist,value,exp(-world_density*dist)),smoothstep(.22,.55,lightdir.y)*sun_share*(1.-mai_cycle.y));
 }else value=world_air(value,dist);
 if((layer==1 || layer==2) && quay_weight>0. && dist<395.){
   value=reflect_shore(value,SCREEN_UV,p.y,max(0.,p.y-h),dist,1.-clamp(-ray.y,0.,1.),ripple.x,ripple.y);
 }
 if(connected && layer==1 && dist<50. && all(lessThan(abs(st-vec2(21900.,6315.)),vec2(516.,495.)))){
  value=kasa_ice(value,st,dist,mid,small);
 }
 float direct=receive_canopy?sun_share*.62*(1.-smoothstep(160.,250.,dist)):0.;
 // At grazing sun angles, open water still reflects skylight in the
 // shadow of a bridge or a train. Keep the cast shadow, soften its contrast.
 if(layer==1 || layer==2)direct*=mix(.33,1.,smoothstep(.08,.48,lightdir.y));
 EMISSION=value*(1.-direct);
 ALBEDO=value*direct;
 if(dd_look.x>0. && (layer==0 || layer==4) && OUTPUT_IS_SRGB){ // 影子在线性里变暗，草地的影子不会接近黑
  float k=receive_canopy?sun_share*(1.-smoothstep(160.,250.,dist)):0.;
  vec3 dark=mix(value,pow(pow(max(value,vec3(0.)),vec3(2.2))*vec3(.50,.52,.80),vec3(1./2.2)),k);
  EMISSION=mix(EMISSION,dark,dd_look.x);ALBEDO=mix(ALBEDO,max(value-dark,vec3(0.)),dd_look.x);
 }
}
void light(){
 if(LIGHT_IS_DIRECTIONAL)DIFFUSE_LIGHT+=vec3(ATTENUATION)*(world_density<0. || (chart_active && layer==0)?1.:min(1.,dot(LIGHT_COLOR,vec3(.42))));
}
