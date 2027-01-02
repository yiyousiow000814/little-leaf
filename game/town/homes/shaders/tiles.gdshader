shader_type spatial;
render_mode cull_disabled,ambient_light_disabled,specular_disabled;
#define DD_OWN
#include "res://town/station/shaders/light.gdshaderinc"
// Flat clay tiles with a rounded lower edge, every other course shifted by half a tile.
// UV.x runs along the eave, UV.y up the slope from the eave, both in metres.
#include "res://terrain/places/roof_age.gdshaderinc"
uniform sampler2D rock:filter_linear_mipmap_anisotropic,repeat_enable;
const float W=.18;const float C=.205;
void vertex(){POSITION=relative_clip(VERTEX,MODEL_MATRIX,INV_VIEW_MATRIX,VIEW_MATRIX,PROJECTION_MATRIX);}
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.7);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void fragment(){
 vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);vec2 ux=dFdx(UV),uy=dFdy(UV);
 vec3 T=dx*uy.y-dy*ux.y,B=-dx*uy.x+dy*ux.x;float q=ux.x*uy.y-ux.y*uy.x<0.?-1.:1.;T=normalize(T*q+1e-9);B=normalize(B*q+1e-9);
 float py=length(vec2(ux.y,uy.y)),pw=length(vec2(ux.x,uy.x));
 // the course seen here: its rounded end hangs over the one below
 float r=floor(UV.y/C),x=UV.x/W+mod(r,2.)*.5,t=(fract(x)-.5)*2.,y=fract(UV.y/C)*C,lip=.052*t*t*t*t+.020*t*t;
 // The port uses straight slate, with a slight chamfer at the corners.
 if(UV2.x>.5)lip=.004+.006*t*t*t*t;
 float over=step(y,lip);float row=r-over;            // below the lip the course underneath shows
 float x2=UV.x/W+mod(row,2.)*.5,id=floor(x2),t2=(fract(x2)-.5)*2.;float yy=over>.5?y+C:y-lip;
 float near=1.-smoothstep(.035,.15,py),nearx=1.-smoothstep(.03,.11,pw);
 float shade=over>.5?mix(.50,.80,smoothstep(.0,.05,lip-y)):1.;                    // shadow the upper tile throws
 float edge=(1.-over)*(1.-smoothstep(.0,.012+py*.5,yy));                            // light catching the tile's front edge
 float joint=smoothstep(.95-pw*3.,.985,abs(t2))*(1.-smoothstep(C+.0,C+.05,yy));
 float tone=h(vec2(id,row));vec3 b=texture(rock,UV*1.1).rgb-.5;
 float lum=1.+near*nearx*((tone-.5)*.0)+(vn(UV*vec2(.55,.35))-.5)*.10+b.z*.22*near;
 float line=mix(.90,shade*(1.+edge*.30),near)*mix(1.,mix(1.,.62,joint),near*nearx);
 // far off the courses stay as faint bands before they average out
 vec3 c=COLOR.rgb*COLOR.rgb*lum*line*mix(vec3(1.),vec3(1.06,1.,.90),(h(vec2(row,id))-.4)*near*nearx);
 if(UV2.x>.5){
    float layer=mix(.5,step(.5,tone),near*nearx);
    c=mix(vec3(.09531,.16827,.22697),vec3(.07619,.13843,.18782),layer)*line*(1.+b.z*.15*near);
 }
 // 旧：每片瓦的深浅冷暖，加上一片一片的褪色
 c=roof_age(c/max(line,.3),(INV_VIEW_MATRIX*vec4(VERTEX,1.)).xyz,UV,vec2(id,row),near*nearx)*mix(1.,line,UV2.x>.5?.8:1.);
 vec2 n2=b.xy*.35*near+vec2(t2*.10*nearx,-.03+edge*-.35)*near;
 vec3 n=normalize(NORMAL+T*n2.x+B*n2.y);vec3 wn=(INV_VIEW_MATRIX*vec4(n,0.)).xyz;
 ALBEDO=c*.26;EMISSION=c*shade_light(wn)*mix(.42,1.,COLOR.a);
 town_finish(c,COLOR.a,ALBEDO,EMISSION);
 DD_FINISH(c,wn,COLOR.a,vec3(0.))
 DD_NIGHT(c,wn,COLOR.a)
 NORMAL=n;ROUGHNESS=1.;
}
void light(){float n=dot(NORMAL,LIGHT);DD_LIGHT(smoothstep(.02,.45,n)*ATTENUATION*LIGHT_COLOR/PI)}
