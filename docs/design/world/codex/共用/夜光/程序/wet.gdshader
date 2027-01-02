shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled;
// Second pass on ground materials after rain: each lit sign leaves one soft
// upright streak. Nothing that is dark may glow in the wet.
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
uniform vec4 spot[40];uniform vec4 hue[40];uniform int count=0;uniform float power=1.;
varying vec3 w;varying vec3 wn;
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=MODEL_NORMAL_MATRIX*NORMAL;}
void fragment(){
 if(abs(normalize(wn).y)<.7)discard;
 vec3 v=normalize(w-CAMERA_POSITION_WORLD);
 float n1=texture(grain,w.xz/4.7).r-.5;float n2=texture(grain,w.zx/7.1).r;
 float pool=smoothstep(.30,.72,texture(grain,w.xz/61.).r*.75+.25*n2);
 float unused=0.;vec3 r=normalize(vec3(v.x+n1*.03,-v.y,v.z+n1*.03));
 vec3 sum=vec3(0.);
 for(int i=0;i<count;i++){
  vec3 d=spot[i].xyz-w;float t=dot(d.xz,r.xz)/max(dot(r.xz,r.xz),1e-4);if(t<0.)continue;
  vec2 lat=d.xz-r.xz*t;float a=length(lat);float up=d.y-r.y*t;
  float wide=spot[i].w*(.8+.4*(1.-pool))+.018*t;
  sum+=hue[i].rgb*hue[i].a*exp(-a*a/(wide*wide))*exp(-up*up/9.);
 }
 float fres=.42+.40*pow(1.-abs(v.y),3.);
 sum=sum/(1.+.55*max(sum.r,max(sum.g,sum.b)));
 ALBEDO=sum*fres*mix(.55,1.,pool)*power;
}
