shader_type spatial;
render_mode unshaded,blend_mix,cull_disabled,skip_vertex_transform,depth_draw_never,shadows_disabled;
uniform sampler2D grain:repeat_enable,filter_linear_mipmap;
uniform sampler2D deep:hint_depth_texture,filter_nearest;
uniform vec3 low_col:source_color=vec3(.86,.62,.42);
uniform vec3 top_col:source_color=vec3(.33,.45,.53);
uniform float density=.5;uniform float floor_y=6.12;
varying flat float seed;varying flat float far;varying float wy;
void vertex(){
 vec3 c=MODEL_MATRIX[3].xyz;
 seed=fract(c.x*.713+c.z*.291);
 vec2 k=VERTEX.xy*vec2(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz));
 c.x+=sin(TIME*.07+seed*40.)*1.2;
 wy=c.y+k.y;vec4 v=VIEW_MATRIX*vec4(c,1.);
 vec3 up=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz);
 v.xyz+=vec3(1.,0.,0.)*k.x+up*k.y;
 VERTEX=v.xyz;far=-v.z;
}
void fragment(){
 vec2 p=UV-.5;
 float a=texture(grain,UV*vec2(.030,.012)+seed*7.+vec2(TIME*.0011,0.)).r;
 float b=texture(grain,UV*vec2(.075,.034)+seed*3.+vec2(-TIME*.0016,a*.05)).r;
 float f=.62*a+.38*b;
 float r=length(p*vec2(1.,1.15));
 float shape=(1.-smoothstep(.08,.52,r+(.5-f)*.5))*smoothstep(0.,.16,min(min(UV.x,1.-UV.x),min(UV.y,1.-UV.y)));
 float z=texture(deep,SCREEN_UV).r;vec4 q=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.);
 float gap=clamp((VERTEX.z-q.z/q.w)/1.9,0.,1.);
 float t=clamp((1.-UV.y)*1.25+(f-.5)*.45,0.,1.);
 ALBEDO=mix(low_col,top_col,smoothstep(.05,.80,t))*(.78+.36*smoothstep(.36,.64,f));
 ALPHA=shape*gap*density*smoothstep(floor_y,floor_y+.93,wy)*smoothstep(1.5,6.,far);
}
