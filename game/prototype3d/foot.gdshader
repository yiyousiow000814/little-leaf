shader_type spatial;
render_mode unshaded, depth_draw_never;
uniform float strength;
uniform bool ring;
void fragment(){
	vec2 uv=2.0*UV-1.0;
	float r=length(uv);
	float edge=max(.0001,fwidth(r));
	if (ring){
		float a=abs(atan(uv.y,uv.x));
		float f=abs(sin(2.0*a));
		ALBEDO=vec3(1.0);
		ALPHA=strength*smoothstep(.82-edge,.82+edge,r)*(1.-smoothstep(1.-edge,1.,r))*smoothstep(.4-edge,.4+edge,f);
	}else{
		ALBEDO=vec3(.27,.16,.065);
		ALPHA=strength*(1.-smoothstep(.3,1.,r));
	}
}
