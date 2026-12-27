shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, blend_add;
uniform float seconds;
varying float progress;
varying float seed;
varying float strength;
void vertex(){
 seed=COLOR.r*18.43;
 float u=clamp((VERTEX.y-5.716)/max(.1,COLOR.g),0.,1.);
 float t=seconds*(5.6+1.6*sin(seed*13.37))+seed*7.5;
 float pulse=sin(t)*.16+.2*sin(.61*t+seed)+.11*cos(1.83*t+seed);
 strength=.86+.14*sin(t-seed);
 progress=u;
 VERTEX.y=5.716+u*COLOR.g*(.997+pulse);
 VERTEX.x+=u*u*(.035+.081*sin(1.088*t-6.8*u)+.034*cos(.86*t+4.*u));
 VERTEX.z+=u*u*(.037*sin(.74*t+seed-4.*u)+.021*cos(1.24*t-6.*u));
}
void fragment(){
 float edge=smoothstep(.0,.57,abs(dot(NORMAL,VIEW)));
 float center=clamp((1.-progress)*.87+.37*edge,0.,1.);
 vec3 c=mix(vec3(1.,.043,.002),vec3(1.,.367,.012),center);
 c=mix(c,vec3(1.,.855,.298),smoothstep(.75,1.13,center));
 ALBEDO=c*.88;
 ALPHA=(.17+.69*edge)*strength*smoothstep(.01,.24,progress)*(1.-smoothstep(.31,1.,progress));
}
