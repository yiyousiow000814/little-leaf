shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap,specular_disabled;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform int mode;
uniform vec3 visitor=vec3(0.,-500.,0.);
uniform float daylight;
uniform float rain;
uniform float dusk;
uniform vec3 sun_dir;
varying vec3 world;
varying vec3 norm;
void vertex(){
 world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 norm=MODEL_NORMAL_MATRIX*NORMAL;
}
void fragment(){
 vec2 plane=world.xz + vec2(.43,.32)*world.y;
 float patch=textureLod(grain,plane/1700.,4.5).r;
 float d=textureLod(grain,plane/400.,3.5).r;
 float scale=texture(grain,plane/22.).r;
 float light=smoothstep(.3,.75,patch*.8+.17*d+.03*scale);
 vec3 c=pow(max(COLOR.rgb,vec3(.01)),vec3(2.18));
 if(!FRONT_FACING) NORMAL=-NORMAL;
 if(mode==0){
   // 两个方向的木纹慢慢混在一起,不突然换;横着走的根改由顶点颜色带着纹路
   vec2 uv=vec2(dot(world.xz,normalize(vec2(.71,-.69))),world.y);
   vec2 uw=vec2(world.x*.79+world.z*.62,world.y);
   float turn=smoothstep(.45,1.1,abs(norm.x+norm.z));
   float grainline=mix(texture(grain,uv/vec2(110.,900.)+.04*d).r,texture(grain,uw/vec2(110.,900.)+.04*d).r,turn);
   float groove=smoothstep(.57,.68,grainline+.17*(scale-.5));
   c*=.97+.1*(d-.5)+.05*(scale-.5);
   c=mix(c,vec3(.14,.293,.058),smoothstep(.42,.7,d+.3*patch+.1*scale-.2)*smoothstep(.35,.95,norm.y)*.85);
   // 老树皮:裂纹跟着木头斜斜往上,近处才看得到细的
   vec2 around=world.xz-vec2(2970.,3870.);
   float reach=length(around);
   float high=world.y-94.16;
   float turnby=atan(dot(around,vec2(.644,.765)),dot(around,vec2(.765,-.644)))/6.2831853-high*.31/360.;
   float wood=smoothstep(1.,40.,high)*(1.-smoothstep(500.,600.,high))*(1.-smoothstep(300.,430.,reach));
   vec2 bv=vec2(turnby,high/900.);
   float wob=.02*(d-.5);
   float b1=texture(grain,vec2((bv.x+wob*.5)*1.,bv.y*.09)).r;
   float b2=texture(grain,vec2((bv.x+wob*.3)*3.,bv.y*.22+.37)).r;
   float b3=texture(grain,vec2(bv.x*8.,bv.y*.6+.71)).r;
   float line1=smoothstep(.07,.0,abs(b1-.5));
   float line2=smoothstep(.06,.0,abs(b2-.52));
   float near_=1.-smoothstep(160.,520.,length(CAMERA_POSITION_WORLD-world));
   float line3=smoothstep(.07,.0,abs(b3-.5))*near_;
   float bark=clamp(.7*line1+.55*line2+.4*line3,0.,1.);
   c=mix(c,c*vec3(.50,.47,.47),bark*.75*wood);
   c*=1.+wood*(.34*(b2-.5)+.4*(b1-.5));
   c=mix(c,vec3(.17,.27,.075),wood*.3*smoothstep(.60,.74,texture(grain,vec2(bv.x*1.+.2,bv.y*.2)).r));
   ALBEDO=mix(c*mix(vec3(.74,.8,.78),vec3(1.16,1.05,.92),light),vec3(.05,.13,.085),.38*smoothstep(1000.,1700.,world.y));
   EMISSION=c*vec3(.06,.1,.13);
 }else if(mode==1){
   // COLOR.a is openness to the sky, continuous around the whole crown.
   // Three painted tones share it with the leaf noise, so the change from
   // light to shade wanders through the leaves instead of drawing a line.
   vec3 side=abs(norm)+.001;
   side/=side.x+side.y+side.z;
   float leaf=texture(grain,world.xz/41.).r*side.y+texture(grain,world.xy/41.).r*side.z+texture(grain,world.zy/41.).r*side.x;
   float spray=texture(grain,world.xz/190.+world.y*vec2(.0031,-.0023)).r;
   float open=COLOR.a+.5*(spray-.5)+.42*(leaf-.5)+.16*(patch-.5)+.5*(dot(normalize(norm),normalize(sun_dir))-.3)*daylight;
   c*=.8;
   // At dusk the leaves settle towards the evening light, not neon green.
   c=mix(c,vec3(dot(c,vec3(.3,.6,.1)))*vec3(1.16,1.,.8),.3*dusk);
   vec3 shade=c*vec3(.13,.33,.42);
   vec3 body=c*vec3(.55,.74,.55);
   vec3 sunlit=c*vec3(1.42,1.14,.62);
   vec3 tone=mix(shade,body,smoothstep(.27,.5,open));
   tone=mix(tone,sunlit,smoothstep(.6,.84,open));
   ALBEDO=tone;
   EMISSION=tone*mix(vec3(.03,.1,.14),vec3(.1,.17,.12),daylight);
 }else if(mode==2){
   ALBEDO=c;
   EMISSION=c*mix(.95,.34,daylight);
 }else if(mode==3){
   float edge=COLOR.r+.28*(scale-.5)+.32*(d-.52);
   float path=smoothstep(.04,.55,edge)*smoothstep(51.,60.,distance(world.xz,vec2(2970.,3870.)));
   float seed=texture(grain,world.xz/8.).r;
   vec3 dirt=vec3(.414,.344,.151)*(.84+.29*seed+.24*(scale-.5));
   vec3 moss=vec3(.148,.31,.087)*(.94+.28*(seed-.38));
   ALBEDO=mix(moss,dirt,path)*mix(vec3(.29,.51,.51),vec3(1.3,1.1,.86),light);
   EMISSION=vec3(.11,.8,.53)*(1.-daylight)*(1.-path)*(1.-smoothstep(.7,3.1,distance(world,visitor)))*smoothstep(.38,.74,seed);
 }else{
   float fleck=texture(grain,world.xz*.17).r;
   c*=.9+.34*(scale-.5)+.24*fleck;
   ALBEDO=c*mix(vec3(.29,.51,.51),vec3(1.3,1.1,.86),light);
   EMISSION=c*vec3(.025,.055,.058);
 }
 ROUGHNESS=.91;
}