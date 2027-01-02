shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, depth_test_disabled, cull_disabled, fog_disabled;
uniform sampler2D scene_depth:hint_depth_texture,filter_nearest,repeat_disable;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform float daylight;
uniform float rain;
uniform float dusk;
uniform vec3 sun_dir;
void vertex(){ POSITION=vec4(VERTEX.xy,1.,1.); }
void fragment(){
 float z=textureLod(scene_depth,SCREEN_UV,0.).r;
 vec3 ndc=vec3(SCREEN_UV*2.-1.,z);
 #if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 ndc.z=ndc.z*2.-1.;
 #endif
 vec4 pos=INV_PROJECTION_MATRIX*vec4(ndc,1.);
 vec3 dir=mat3(INV_VIEW_MATRIX)*(pos.xyz/max(.00001,pos.w));
 float len=min(length(dir),76.);
 vec3 origin=CAMERA_POSITION_WORLD;
 dir=normalize(dir);
 vec3 sun=normalize(mix(vec3(-.48,.76,.37),sun_dir,daylight));
 vec2 slope=sun.xz/max(.43,sun.y);
 float jitter=fract(52.982*fract(dot(FRAGCOORD.xy,vec2(.06711056,.00583715))));
 vec2 seed=origin.xz-(origin.y-100.)*slope;
 vec2 inc=(dir.xz-dir.y*slope)*(len/24.);
 vec2 p=seed+jitter*inc;
 float glow=0.;
 for(int i=0;i<24;i++){
    float v=textureLod(grain,p/1320.,.0).r;
    float w=textureLod(grain,p/292.+vec2(.00064,.0004)*TIME,.0).r;
    float light=smoothstep(.59,.74,v*.65+w*.35);
    glow+=light*light*(.45+.55*w);
    p+=inc;
 }
 float strength=glow*(len/24.)*.014*(1.-smoothstep(135.,225.,origin.y));
 strength*=(1.-rain)*(.77+.86*max(0.,dot(dir,sun)));
 ALBEDO=strength*mix(vec3(.076,.3,.54),mix(vec3(1.,.95,.53),vec3(1.,.59,.25),dusk),daylight);
 ALPHA=1.;
}