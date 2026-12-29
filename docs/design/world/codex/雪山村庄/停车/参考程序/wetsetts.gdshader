shader_type spatial;
// heated street: wet dark stone setts, puddled unevenly
uniform sampler2D grain : filter_linear_mipmap,repeat_enable;
varying vec2 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz;}
void fragment(){
 vec2 q=mat2(vec2(.974,-.2266),vec2(.2266,.974))*p;
 q*=vec2(4.1,6.2);float row=floor(q.y);q.x+=.5*mod(row,2.);
 vec2 c=floor(q),f=abs(fract(q)-.5);
 float near=1.-smoothstep(14.,50.,distance(p,CAMERA_POSITION_WORLD.xz));
 float joint=smoothstep(.40,.48,max(f.x,f.y))*near;
 float tone=fract(sin(dot(c,vec2(12.98,78.2)))*43758.5);
 float g=texture(grain,p/23.).r+.6*texture(grain,p/7.).r;
 float wet=smoothstep(.55,.95,g);
 vec3 a=COLOR.rgb*(.86+.20*tone*near+.1*(g-.8));
 a=mix(a,a*.62,wet*.6);a*=1.-.30*joint;
 ALBEDO=pow(max(a,vec3(.001)),vec3(2.13));
 ROUGHNESS=mix(.62,.36,wet)+.25*joint;SPECULAR=.35;
}
