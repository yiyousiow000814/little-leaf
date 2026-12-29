// Four woodcut subjects for the supplied 0–3 print IDs. Geometry remains
// a single solid frame. Measurements for circles and strokes use canvas height.
float woodcut(float dist, float aa) {
	return 1.-smoothstep(-aa,aa,dist);
}

float brush(vec2 p, vec2 a, vec2 b, float radius, float aa) {
	vec2 v=b-a;
	return woodcut(length(p-mix(a,b,clamp(dot(p-a,v)/dot(v,v),0.,1.)))-radius,aa);
}

vec3 station_print(vec2 uv, vec2 size, int slot, vec3 dye, float dust) {
	vec2 p=(uv-.5)*vec2(size.x/size.y,1.);
	float aa=clamp(.66*max(fwidth(p.x),fwidth(p.y)),.002,.15);
	vec2 margin=(.5-abs(uv-.5))*size;
	float edge=min(margin.x,margin.y);
	float seam=aa*size.y;
	vec3 paper=vec3(.98,.832,.586);
	vec3 blue=vec3(.035,.103,.143);
	vec3 ochre=vec3(.82,.37,.087);
	vec3 fir=vec3(.03,.14,.115);
	vec3 white=vec3(.99,.941,.797);
	vec3 ink=paper;
	if(slot==0) {
		// Red maples by the old stone arch.
		ink=mix(ochre,paper,.76-p.y*.44);
		ink=mix(ink,white,woodcut(length(p-vec2(.16,.235))-.088,aa));
		ink=mix(ink,dye*.62,woodcut(p.y-.012-.03*sin(7.*p.x),aa));
		ink=mix(ink,vec3(.14,.365,.377),woodcut(p.y+.104,aa));
		ink=mix(ink,fir,woodcut(p.x*.45+p.y+.215+.021*sin(8.*p.x),aa));
		for(int i=0;i<5;i++) {
			float k=float(i);
			vec2 a=vec2(-.228-k*.10,-.15+k*.043);
			float h=.33+.07*sin(k*2.7)-.024*k;
			ink=mix(ink,blue,brush(p,a,a+vec2(.0,h),.012,aa));
			ink=mix(ink,mix(dye,ochre,.1+.18*k),woodcut(length((p-a-vec2(.0,h-.087))*vec2(1.,.87))-.098,aa));
			ink=mix(ink,ochre,woodcut(length(p-a-vec2(.032,h-.044))-.043,aa));
		}
		float arch=length((p-vec2(.11,-.172))*vec2(.66,1.));
		ink=mix(ink,blue,woodcut(abs(arch-.17)-.042,aa)*smoothstep(-.115,-.105,p.y));
		ink=mix(ink,paper,woodcut(abs(arch-.194)-.006,aa)*smoothstep(-.115,-.105,p.y));
		ink=mix(ink,white,brush(p,vec2(.03,-.203),vec2(.19,-.203),.006,aa));
		ink=mix(ink,white,brush(p,vec2(.11,-.24),vec2(.15,-.24),.005,aa));
	} else if(slot==1) {
		// Moonlit sail with a broken reflection.
		ink=mix(dye,blue,smoothstep(-.23,.42,p.y));
		float moon=woodcut(length(p-vec2(-.155,.225))-.103,aa);
		moon*=1.-woodcut(length(p-vec2(-.111,.25))-.086,aa);
		ink=mix(ink,paper,moon);
		for(int i=0;i<8;i++) {
			float k=float(i);
			vec2 star=vec2(.43*cos(k*2.53),.246+.116*sin(k*4.42));
			ink=mix(ink,white,woodcut(length(p-star)-.008,aa));
		}
		ink=mix(ink,fir,woodcut(.02+p.y-.027*sin(14.*p.x),aa));
		ink=mix(ink,dye*.69,woodcut(p.y+.065,aa));
		for(int i=0;i<7;i++) {
			float k=float(i);
			vec2 a=vec2(-.15+.015*cos(3.5*k),-.085-k*.045);
			float w=.055+.023*sin(k*1.5);
			ink=mix(ink,paper,brush(p,a-vec2(w,0.),a+vec2(w,0.),.006,aa));
		}
		vec2 s=p-vec2(.113,-.144);
		ink=mix(ink,blue,woodcut(max(abs(s.x)-.133-s.y,abs(s.y+.024)-.026),aa));
		ink=mix(ink,paper,brush(s,vec2(0.),vec2(0.,.305),.006,aa));
		float sail=max(abs(s.y-.146)-.122,abs(s.x)-.137+.46*s.y);
		ink=mix(ink,s.x>.0?white:ochre,woodcut(max(.018-abs(s.x),sail),aa));
	} else if(slot==2) {
		// Mill and ribbons of ripe wheat.
		ink=mix(paper,vec3(.32,.613,.64),smoothstep(-.03,.49,p.y));
		ink=mix(ink,white,brush(p,vec2(.14,.212),vec2(.39,.212),.028,aa));
		ink=mix(ink,white,brush(p,vec2(.21,.258),vec2(.29,.258),.025,aa));
		ink=mix(ink,fir,woodcut(p.y+.012-.052*sin(p.x*7.),aa));
		vec2 s=p-vec2(-.102,.146);
		ink=mix(ink,mix(white,ochre,.23),woodcut(max(abs(s.y+.116)-.161,abs(s.x)-.059+.104*s.y),aa));
		ink=mix(ink,blue,brush(s,vec2(0.,-.196),vec2(0.,-.14),.016,aa));
		ink=mix(ink,ochre,woodcut(max(-s.y-.015,abs(s.x)+s.y-.074),aa));
		for(int j=0;j<4;j++) {
			float ang=.43+float(j)*1.5708;
			vec2 v=vec2(cos(ang),sin(ang));
			ink=mix(ink,blue,brush(s,vec2(.0),v*.174,.007,aa));
			ink=mix(ink,blue,brush(s,v*.079,v*.169,.018,aa));
		}
		ink=mix(ink,ochre,woodcut(length(s)-.021,aa));
		ink=mix(ink,dye,woodcut(p.y+.08+.041*sin(5.*p.x),aa));
		ink=mix(ink,ochre,woodcut(p.y+.173-.046*sin(6.*p.x),aa));
		ink=mix(ink,dye*.72,woodcut(p.y+.29+.053*cos(7.*p.x),aa));
		for(int i=0;i<6;i++) {
			float k=float(i);
			vec2 a=vec2(.04+.108*k,-.446+.012*sin(9.*k));
			ink=mix(ink,paper,brush(p,a,a+vec2(.044+.018*sin(k),.136+.028*cos(k*1.4)),.007,aa));
			ink=mix(ink,paper,brush(p,a+vec2(.044+.018*sin(k),.136+.028*cos(k*1.4)),a+vec2(.062+.022*sin(k),.193+.028*cos(k*1.4)),.016,aa));
		}
	} else {
		// White ridge, two snow caps and a spruce screen.
		ink=mix(paper,dye,smoothstep(-.16,.56,p.y));
		ink=mix(ink,paper,woodcut(length(p-vec2(.186,.207))-.082,aa));
		for(int i=0;i<2;i++) {
			vec2 s=p-(i==0?vec2(-.16,.306):vec2(.074,.21));
			float slope=s.y+abs(s.x)*1.08;
			ink=mix(ink,mix(dye,blue,smoothstep(-.01,.015,s.x)),woodcut(slope,aa));
			float snow=max(slope,-.125-s.y+.023*sin(s.x*67.));
			ink=mix(ink,white,woodcut(snow,aa));
		}
		ink=mix(ink,white,woodcut(p.y+.111+.021*sin(10.*p.x),aa));
		ink=mix(ink,dye*.77,woodcut(p.y+.231-.058*sin(5.*p.x),aa));
		for(int i=0;i<8;i++) {
			float k=float(i);
			float span=.17+.106*sin(1.7*k)+.049*cos(2.13*k);
			vec2 s=p-vec2(-.66+.178*k+.053*sin(k*4.),-.302+span+.035*sin(2.05*k));
			float fork=max(abs(s.x)*2.8+s.y,-s.y-span*.62);
			float pine=max(abs(s.x)*2.8+s.y+span*.24,-s.y-span);
			ink=mix(ink,blue,woodcut(min(pine,fork),aa));
			ink=mix(ink,blue,brush(s,vec2(0.,-.83*span),vec2(0.,-span-.075),.008,aa));
		}
	}
	vec3 timber=mix(vec3(.14,.054,.023),vec3(.47,.245,.079),woodcut(abs(edge-.016)-.0015,seam));
	vec3 framed=mix(timber,white,woodcut(.022-edge,seam));
	return mix(framed,ink*(.984+.032*dust),woodcut(.035-edge,seam));
}
