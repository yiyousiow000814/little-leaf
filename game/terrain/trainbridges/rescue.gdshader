shader_type spatial;
render_mode cull_disabled,diffuse_lambert,specular_disabled;

varying vec3 world;
void vertex() {
	world=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment() {
	vec3 n=normalize(cross(dFdx(world),dFdy(world)));
	vec3 view_normal=mat3(VIEW_MATRIX)*n;
	NORMAL=dot(view_normal,VIEW)<0.?-view_normal:view_normal;
	float part=UV2.x;
	vec3 c=vec3(.84,.78,.68);
	vec2 p=vec2(UV.x,UV.y);
	if (part>1.5 && part<2.5) {
		p=vec2(UV.x+UV.y,world.y);
		c=vec3(.647,.608,.55);
	}
	p/=vec2(1.0,.5);
	vec2 dx=fwidth(p);
	p.x+=.5*mod(floor(p.y),2.);
	vec2 side=abs(fract(p)-.5);
	float joint=smoothstep(.477,.5,max(side.x,side.y));
	float tone=sin(dot(mod(floor(p),32.),vec2(4.2,5.7)));
	c*=1.+(.035*tone-.15*joint)*(1.-smoothstep(.065,.53,max(dx.x,dx.y)));
	if(part<1.5) {
		float edge=clamp(fwidth(UV.y),.001,.25);
		c*=.925+.075*smoothstep(.22-edge,.22+edge,UV.y);
		c=mix(c,vec3(.87,.657,.244),1.-smoothstep(.06-.5*edge,.06+.5*edge,abs(UV.y-.60)));
	}
	if(part>2.5 && part<3.5)c=vec3(.28,.36,.35);
	ALBEDO=pow(c,vec3(2.2));
	ROUGHNESS=.91;
}
