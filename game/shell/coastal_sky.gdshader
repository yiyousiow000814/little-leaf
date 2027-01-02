shader_type sky;
uniform int cloud_layers=2;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
uniform vec3 solar;
uniform float daylight;
uniform float warmth;
uniform float rain;
uniform float seconds;

void sky(){
 vec3 r=EYEDIR;
 float h=max(.0,r.y);
 vec3 upper=mix(vec3(.009,.021,.07),vec3(.12,.45,.84),daylight);
 vec3 band=mix(vec3(.065,.12,.225),vec3(.75,.92,1.),daylight);
 float haze=pow(1.-h,4.);
 float sun=length(r-solar);
 float moon=length(r+solar);
 vec3 sky=mix(upper,band,haze);
 sky=mix(sky,vec3(.97,.29,.13)+vec3(.74,.37,.09)*exp(-3.*sun),warmth*pow(1.-h,3.));
 sky+=warmth*vec3(1.,.44,.14)*exp(-4.*sun);
 vec2 q=r.xz/(h+.095);
 float stars=textureLod(grain,r.xz/(h+.4)*2.3,0.).x;
 sky+=smoothstep(.94,.996,stars)*smoothstep(.03,.48,h)*(1.-daylight);
 sky+=vec3(6.,4.2,2.1)*(1.-smoothstep(.032,.036,sun));
 sky+=vec3(.72,.86,1.)*(1.-smoothstep(.023,.025,moon)+.21*exp(-10.*moon));
 q=q*vec2(.09,.17)+vec2(seconds*.0017,0.);
 float a=textureLod(grain,q*.145,1.).x*.62;
 a+=cloud_layers>0?textureLod(grain,q*.4,1.).x*.24:.12;
 a+=cloud_layers>1?textureLod(grain,q,1.).x*.14:.07;
 float veil=smoothstep(.54-rain*.24,.689-rain*.19,a)*smoothstep(.01,.225,h);
 vec3 cloud=mix(vec3(.047,.085,.15),vec3(1.,.99,.95),daylight);
 cloud=mix(cloud,vec3(1.,.57,.34),warmth*.82);
 sky=mix(sky,cloud*(.77+.31*a),veil);
 COLOR=mix(sky,vec3(.28,.39,.55)*(.21+daylight*.81)*(.45+a),rain*.89);
}
