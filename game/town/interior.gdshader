shader_type spatial;
render_mode cull_disabled, diffuse_burley;
varying vec3 metre;
varying vec3 face;
varying vec3 extent;
varying float upward;
varying vec3 pigment;
varying vec3 contrast;
varying float motif;
varying vec2 decal;

float noise_at(vec2 p) {
    vec3 v = fract(p.xyx * vec3(.1031,.103,.0973));
    v += dot(v,v.yzx+33.33);
    return fract((v.x+v.y)*v.z);
}

float fleck(vec2 p) {
    vec2 k=floor(p);
    vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
    return mix(mix(noise_at(k),noise_at(k+vec2(1.,0.)),f.x),
               mix(noise_at(k+vec2(0.,1.)),noise_at(k+1.),f.x),f.y);
}

float inset(vec2 p, float w) {
    vec2 f=.5-abs(fract(p)-.5);
    return smoothstep(w,w+max(.004,length(fwidth(p))*.32),min(f.x,f.y));
}

void vertex() {
    // The interior lining and the shell share a reveal at doors and windows.
    // Offset only the lining depth. Keep projection, collision and plan unchanged.
    vec4 eye_vertex=MODELVIEW_MATRIX*vec4(VERTEX,1.);
    POSITION=PROJECTION_MATRIX*eye_vertex;
    if (PROJECTION_MATRIX[3][3]==0.0 && POSITION.w>0.0) {
        float separation=min(.0035,.002*POSITION.w);
        POSITION.z += PROJECTION_MATRIX[3][2]*separation/(POSITION.w-separation);
    }
    extent=vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz));
    metre=extent*VERTEX;
    upward=NORMAL.y;
    face=abs(NORMAL);
    motif=round(COLOR.a*255.);
    pigment=pow(COLOR.rgb,vec3(2.18));
    contrast=pow(INSTANCE_CUSTOM.rgb,vec3(2.18));
    decal=VERTEX.xy+.5;
}

void fragment() {
    vec2 p=face.y>.51?metre.xz:(face.x>.5?metre.zy:metre.xy);
    float smudge=fleck(p*3.5);
    float dust=fleck(p*72.);
    vec3 ink=pigment;
    int id=int(motif+.1);
    ROUGHNESS=.86;
    if (id==0 || id==12) {
        vec2 s=(id==0?p:p.yx)/vec2(1.72,.21);
        s.x+=noise_at(vec2(3.,floor(s.y)))*3.;
        vec2 grain=vec2(s.x*3.,s.y*8.+.37*sin(s.x*4.)+.32*smudge);
        ink*=.82+.14*noise_at(floor(s))+.19*fleck(grain);
        ink*=mix(.69,1.,inset(s,.005));
        ROUGHNESS=.7;
    } else if (id==1 || id==2 || id==3) {
        vec2 s=p/(id==1?vec2(.69,.42):vec2(.256));
        if(id==1) s.x+=mod(floor(s.y),2.)*.5;
        if(id==3){
            vec2 a=vec2(1.,1.73205);
            vec2 f=mod(s,a)-a*.5;
            vec2 g=mod(s+a*.5,a)-a*.5;
            vec2 t=abs(dot(f,f)<dot(g,g)?f:g);
            ink*=1.-.3*smoothstep(.47,.50,max(t.x,dot(t,vec2(.5,.866))));
        } else {
            if(id==2) ink=mix(ink,contrast,mod(floor(s.x)+floor(s.y),2.));
            ink*=mix(.72,1.,inset(s,.008));
        }
        ink*=.91+.15*noise_at(floor(s));
    } else if (id==4) {
        vec2 s=p/vec2(.9,1.8);
        ink=mix(contrast,ink,smoothstep(.016,.021,.5-abs(fract(s.x)-.5)));
        ink*=.9+.16*dust;
    } else if (id==6) {
        ink=mix(vec3(.18,.077,.046),ink,inset(p/vec2(.26,.38),.025));
        EMISSION=ink*.15;
    } else if (id==7) {
        vec2 s=p/.17;
        ink*=mix(.78,1.15,smoothstep(.25,.27,dot(abs(fract(s)-.5),vec2(1.))));
    } else if (id==8) {
        EMISSION=ink*1.25;
    } else if (id==9) {
        vec2 s=decal;
        float ridge=.44+.10*sin(8.*s.x)+.11*sin(4.*s.x);
        ink=mix(vec3(.17,.069,.036),mix(contrast,pigment,smoothstep(ridge-.01,ridge+.01,s.y)),inset(s,.061));
        ink=mix(ink,vec3(.98,.65,.31),1.-smoothstep(.071,.083,distance(s,vec2(.72,.73))));
    } else if (id==13) {
        vec2 s=p/vec2(.126,.155);
        s.x+=mod(floor(s.y),2.)*.5;
        vec2 f=fract(s)-.5;
        vec2 r=mat2(vec2(.84,.54),vec2(-.54,.84))*f;
        float leaf=length(r*vec2(8.,4.));
        ink=mix(ink,contrast,.55*(1.-smoothstep(.8,1.,leaf)));
    } else if (id==10) {
        ROUGHNESS=.39;
        METALLIC=.46;
    }
    // Tint the soft bounce along the skirting and beneath timber beams.
    // Use local dimensions so the transition follows each movable wall.
    if (id!=8 && id!=6) {
        float tall=smoothstep(1.75,2.28,extent.y);
        float bottom=1.-smoothstep(.0,.42,metre.y+extent.y*.5);
        float top=1.-smoothstep(.0,.29,extent.y*.5-metre.y);
        float wall=tall*(1.-face.y);
        float ceiling=smoothstep(.54,.91,-upward);
        ink*=mix(vec3(1.),vec3(.74,.64,.61),bottom*wall);
        ink*=1.-wall*.17*top;
        ink*=mix(vec3(1.),vec3(.83,.80,.78),ceiling);
        // Preserve coloured whitewash in bright pools under the lights.
        float white=smoothstep(.31,.97,max(max(ink.r,ink.g),ink.b));
        ink*=1.-white*(OUTPUT_IS_SRGB?.22:.12);
        EMISSION=ink*vec3(.091,.081,.076);
    }
    ALBEDO=ink*(.946+.076*smudge+.046*dust);
}
