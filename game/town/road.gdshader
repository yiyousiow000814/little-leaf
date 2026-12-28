shader_type spatial;
render_mode cull_disabled,diffuse_lambert_wrap;
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
uniform int mode;
varying vec3 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 vec2 uv=mat2(vec2(.82,.572),vec2(-.572,.82))*p.xz;
 vec3 color=COLOR.rgb;
 float fleck=texture(grain,uv/13.).r-.5;
 color*=.981+.078*(texture(grain,uv/460.).r-.5)+.116*fleck;
 if(mode>0){
  float h=mode==3?.4:(mode==4?.11:.3);
  vec2 t=uv/h;
  if(mode==2){
   vec2 g=floor(t);
   if(mod(g.x+g.y,4.)>=2.) t=vec2(-t.y,t.x);
   t.x-=floor(t.y+4.)*-1.;
  }else{ t.x+=mod(floor(t.y),2.); }
  t.x*=.5;
  vec2 edge=abs(fract(t)-.5);
  float j=max((edge.x-.5)*2.,edge.y-.5);
  float atten=1.-smoothstep(7.,44.,distance(CAMERA_POSITION_WORLD,p));
  float joint=smoothstep(-.032,-.002,j);
  float band=texture(grain,floor(t)*.067).r-.5;
  color*=1.+.135*band-.247*joint*atten;
 }
 ALBEDO=pow(max(color,vec3(.001)),vec3(2.13));
 ROUGHNESS=.944;
}
