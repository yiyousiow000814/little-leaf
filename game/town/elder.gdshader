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
 float patch=texture(grain,plane/840.).r;
 float d=texture(grain,plane/133.).r;
 float scale=texture(grain,plane/22.).r;
 float light=smoothstep(.4,.68,patch*.57+.31*d+.12*scale);
 vec3 c=pow(max(COLOR.rgb,vec3(.01)),vec3(2.18));
 if(!FRONT_FACING) NORMAL=-NORMAL;
 if(mode==0){
   vec2 uv=vec2(dot(world.xz,normalize(vec2(.71,-.69))),world.y);
   if(abs(norm.x+norm.z)>.81)uv.x=world.x*.79+world.z*.62;
   float grainline=texture(grain,uv/vec2(48.,216.)+.04*d).r;
   float groove=smoothstep(.57,.68,grainline+.17*(scale-.5));
   c*=.77+.38*d+.16*scale-.3*groove;
   c=mix(c,vec3(.14,.293,.058),smoothstep(.54,.73,d+.23*patch+.14*scale-.22)*smoothstep(-.3,.7,norm.y)*.78);
   ALBEDO=c*mix(vec3(.46,.65,.66),vec3(1.35,1.14,.92),light);
   EMISSION=c*vec3(.06,.1,.13);
 }else if(mode==1){
   float veins=texture(grain,plane/3560.).r;
   c*=.59+.66*veins+.25*smoothstep(.4,.55,scale+.33*d-.2);
   float sky=smoothstep(-.6,.42,norm.y);
   ALBEDO=c*mix(vec3(.085,.31,.34),vec3(1.21,1.1,.95),sky);
   EMISSION=c*mix(vec3(.01,.055,.083),vec3(.027,.16,.13)+.19*light,daylight);
 }else if(mode==2){
   ALBEDO=c;
   EMISSION=c*mix(2.2,.14,daylight);
 }else if(mode==3){
   float edge=COLOR.r+.28*(scale-.5)+.32*(d-.52);
   float path=smoothstep(.04,.55,edge)*smoothstep(51.,60.,distance(world.xz,vec2(2970.,3870.)));
   float seed=texture(grain,world.xz/8.).r;
   vec3 dirt=vec3(.414,.344,.151)*(.84+.29*seed+.24*(scale-.5));
   vec3 moss=vec3(.148,.31,.087)*(.94+.28*(seed-.38));
   ALBEDO=mix(moss,dirt,path)*mix(vec3(.29,.51,.51),vec3(1.3,1.1,.86),light);
   EMISSION=vec3(.11,.8,.53)*(1.-daylight)*(1.-path)*(1.-smoothstep(.7,3.1,distance(world,visitor)))*smoothstep(.38,.74,seed);
 }else if(mode==5){
   // The split logs under the roots receive diffuse light from both portals.
   float fibre=texture(grain,plane*vec2(.39,.052)).r;
   ALBEDO=c*(.92+.19*fibre);
   EMISSION=c*mix(vec3(.063,.088,.114),vec3(.31,.36,.38),daylight)*(.79+.42*fibre);
 }else{
   float fleck=texture(grain,world.xz*.17).r;
   c*=.9+.34*(scale-.5)+.24*fleck;
   ALBEDO=c*mix(vec3(.29,.51,.51),vec3(1.3,1.1,.86),light);
   EMISSION=c*vec3(.025,.055,.058);
 }
 ROUGHNESS=.91;
}