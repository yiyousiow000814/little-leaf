shader_type spatial;
// 真的材料、真的手做：凹凸从做法来，颜色深浅从一块一块的料来，边从抹圆、刨圆来。
render_mode cull_disabled,diffuse_burley,specular_disabled;
uniform sampler2DArray maps : filter_linear_mipmap_anisotropic,repeat_enable;
uniform int layer=0;
uniform float size=3.;                                     // 一张铺几米
uniform float relief=1.;                                   // 凹凸
uniform float tint=1.;                                     // 深浅
uniform float edge=.02;                                    // 边抹圆多宽
uniform float piece=0.;                                    // 每一块自己的颜色差多少（木头、石头）
uniform float hollow=.3;                                   // 凹的地方暗多少
uniform float swap=0.;                                     // 1：木纹跟着这一块的长边
uniform int detail=2;                                      // 画质 scenery/ground：0 只有深浅，1 加凹凸，2 加近处细纹和圆边
uniform vec3 mean_c:source_color=vec3(.565,.565,.575);
varying vec3 along;varying vec3 d3;varying vec3 wn;varying vec3 wp;
void vertex(){along=CUSTOM1.rgb;d3=CUSTOM0.rgb;wn=NORMAL;wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec3 n=normalize(wn);vec3 u=normalize(along-n*dot(along,n)+1e-5);vec3 w=cross(n,u);
 float seed=UV2.x;vec2 st=UV+vec2(seed*37.1,seed*91.7)*swap;
 vec2 q=st/size;
 vec4 a=texture(maps,vec3(q,float(layer)));
 vec4 far=texture(maps,vec3(st.yx/size/6.3+.31,1.));       // 十几米一片的深浅，远看也在
 vec3 c=COLOR.rgb;
 float paint=swap*smoothstep(.72,.86,min(c.r,min(c.g,c.b)));a.a=mix(a.a,.5,paint*.8);a.b=mix(a.b,.5,paint*.8);  // 刷了白漆的，木纹只剩一点点
 float lum=1.+(a.a-.5)*.62*tint+(far.a-.5)*.34*tint;
 float cav=(a.b-.5);
 lum*=1.+min(cav,0.)*hollow*1.4;                           // 凹的地方暗
 lum*=1.+piece*(fract(seed*7.31)-.5);
 vec3 warm=mix(vec3(.965,.985,1.03),vec3(1.035,1.0,.95),fract(seed*3.77+.2));
 c*=lum*mix(vec3(1.),warm,clamp(piece*3.,0.,1.));
 c=mix(c,c*vec3(1.03,.995,.955),clamp((far.a-.5)*2.4,-1.,1.)*tint*.5+.0);
 vec3 bent=n;
 if(detail>0)bent-=((a.r-.5)*u+(a.g-.5)*w)*relief;
 float d=min(d3.x,min(d3.y,d3.z));
 if(detail>1&&edge>0.){
  float wide=edge*(.55+1.1*far.b+.5*a.b);
  float k=1.-smoothstep(0.,wide,d);
  vec3 px=dFdx(wp),py=dFdy(wp);vec3 r1=cross(py,n),r2=cross(n,px);float det=dot(px,r1);
  vec3 g=(r1*dFdx(d)+r2*dFdy(d))*sign(det)/max(abs(det),1e-9);
  float gl=length(g);if(gl>1e-4&&gl<4.)bent-=g/gl*k*.75;
  c*=1.+.10*k;
 }
 bent=normalize(bent);
 NORMAL=normalize((VIEW_MATRIX*vec4(bent,0.)).xyz);
 vec3 lin=mix(c/12.92,pow((max(c,vec3(0.))+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));
 ALBEDO=lin*mean_c;ROUGHNESS=.87;
}
