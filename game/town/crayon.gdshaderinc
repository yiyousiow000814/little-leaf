// Children's rail sketches. Draw the strokes in paper space, including
// the skipped wax on the paper tooth, so the whole sheet stays one plane.
float fill_box(vec2 v,vec2 r,float aa){
    vec2 d=abs(v)-r;
    return 1.-smoothstep(-aa,aa,max(d.x,d.y));
}
float daub(vec2 v,float r,float aa){
    return 1.-smoothstep(r-aa,r+aa,length(v));
}
vec3 pastel(float t){
    if(t<.22)return vec3(.72,.067,.032);
    if(t<.42)return vec3(.03,.26,.49);
    if(t<.64)return vec3(.08,.38,.17);
    if(t<.81)return vec3(.91,.42,.024);
    return vec3(.46,.092,.36);
}
vec3 drawing(vec3 paper,vec2 uv,float k,float dust){
    float a=noise_at(vec2(k,2.)),b=noise_at(vec2(k,8.));
    vec2 p=(uv-.5)*vec2(1.37,1.);
    float aa=clamp(.42*length(fwidth(p)),.005,.12);
    p.y+=(a-.5)*p.x*.15;
    p+=(vec2(fleck(p*18.+k),fleck(p*21.-k))-.5)*.033;
    vec3 c=paper;
    float ridge=-.05+.16*sin(p.x*6.+42.*b)+.06*cos(16.*p.x+k);
    c=mix(c,vec3(.4,.66,.2),.42*(1.-smoothstep(ridge-aa,ridge+aa,p.y)));
    c=mix(c,vec3(.24,.58,.93),.35*smoothstep(.15,.38,p.y+b*.08));
    vec2 sun=p-vec2(.83*a-.425,.31);
    if(mod(k,5.)==1.){
        c=mix(c,vec3(.092,.115,.31),smoothstep(-.2,.18,p.y));
        c=mix(c,vec3(1.,.9,.46),daub(sun,.1,aa)-daub(sun-vec2(.05,.024),.09,aa));
        for(int j=0;j<5;j++){
            vec2 star=vec2(noise_at(vec2(k,float(j)))*1.17-.59,.25+.13*sin(k+float(j)*1.97));
            c=mix(c,paper,daub(p-star,.024,aa));
        }
    } else if(b>.55){
        c=mix(c,vec3(1.,.54,.04),daub(sun,.064+.047*b,aa));
    } else {
        float peaks=.34-abs(fract(1.8*p.x+k*.182)-.5)*.74;
        c=mix(c,vec3(.15,.45,.46),.74*smoothstep(p.y-aa,p.y+aa,peaks));
        if(p.y>.24)c=mix(c,paper,smoothstep(p.y-aa,p.y+aa,peaks));
    }
    vec3 coal=vec3(.055,.045,.055);
    vec3 body=pastel(b);
    vec3 trim=pastel(fract(a+.2));
    p.y+=.19+.135*(b-.5);
    if(mod(k,3.)==1.){
        c=mix(c,vec3(.075,.41,.72),.7*smoothstep(.16,.24,-p.y));
        c=mix(c,coal,.7*fill_box(vec2(fract(p.x*4.9)-.5,p.y+.255),vec2(.094,.165),aa));
    }
    if(a<.51)p.x=-p.x;
    c=mix(c,coal,.73*fill_box(p+vec2(0.,.086),vec2(.58,.014),aa));
    p.x*=.94+.3*b;
    p.y*=.94+.35*a;
    if(mod(k,4.)==3.){
        // A head-on view with a big round boiler, lamp and cowcatcher.
        c=mix(c,body,fill_box(p-vec2(0.,.185),vec2(.253,.214),aa));
        c=mix(c,trim,fill_box(p-vec2(0.,.425),vec2(.303,.049),aa));
        c=mix(c,paper,fill_box(vec2(abs(p.x)-.142,p.y-.283),vec2(.071,.07),aa));
        c=mix(c,coal,daub(p-vec2(0.,.125),.174,aa));
        c=mix(c,trim,daub(p-vec2(0.,.125),.13,aa));
        c=mix(c,vec3(1.,.84,.16),daub(p-vec2(0.,.16),.069,aa));
        c=mix(c,body,fill_box(p,vec2(.36,.04),aa));
    }else if(mod(k,4.)<1.){
        c=mix(c,trim,fill_box(p-vec2(0.,.132),vec2(.46,.125),aa));
        for(int j=0;j<5;j++){
            float x=float(j-2)*.174;
            c=mix(c,paper,fill_box(p-vec2(x,.176),vec2(.051,.045),aa));
        }
        c=mix(c,body,fill_box(p-vec2(0.,.048),vec2(.47,.034),aa));
    }else{
        c=mix(c,trim,fill_box(p-vec2(-.266,.183),vec2(.145,.16+.056*b),aa));
        c=mix(c,body,fill_box(p-vec2(-.266,.342+.052*b),vec2(.19,.023),aa));
        c=mix(c,paper,fill_box(p-vec2(-.253,.227),vec2(.077,.054),aa));
        c=mix(c,coal,fill_box(p-vec2(.213,.227),vec2(.05,.12),aa));
        c=mix(c,body,fill_box(p-vec2(.085,.105),vec2(.33,.09+.04*a),aa));
        c=mix(c,trim,daub(p-vec2(.38,.127),.066,aa));
        for(int j=0;j<3;j++){
            vec2 smoke=vec2(.23-float(j)*.12,.38+.061*float(j));
            c=mix(c,vec3(.52,.5,.46),.69*daub(p-smoke,.036+.01*float(j),aa));
        }
    }
    for(int j=0;j<3;j++){
        if(mod(k,4.)==3. && j==1)continue;
        vec2 axle=p-vec2(float(j-1)*.30,0.);
        float size=.084+.018*cos(k+float(j));
        c=mix(c,coal,daub(axle,size,aa));
        c=mix(c,trim*.7+paper*.3,daub(axle,size*.46,aa));
    }
    float stroke=sin(p.x*65.+p.y*92.+k);
    float wax=.84+(.08*stroke+.29*(dust-.5))*(1.-smoothstep(.008,.04,aa));
    return mix(paper,c,wax)*(.94+.06*dust);
}
