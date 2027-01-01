shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Only the shopfront rooms on the Star arcade receive this warm bounce.
// xyz is the front door centre at floor level. w fades with the local clock.
instance uniform vec4 arcade_spill = vec4(0.);
varying vec3 from_door;
varying vec3 metre;
varying vec4 curved_normal;
varying vec3 face;
varying vec3 extent;
varying float upward;
varying vec3 pigment;
varying vec3 contrast;
varying float motif;
varying float log_level;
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

// Filter the two axes separately, before staggering the rows. A seam
// thinner than a pixel loses coverage instead of spreading into a dark band.
float joint(vec2 p, vec2 width, vec2 footprint) {
    vec2 f=.5-abs(fract(p)-.5);
    vec2 half_pixel=max(vec2(.0001),.5*footprint);
    vec2 coverage=clamp((width+half_pixel-f)/(2.*half_pixel),0.,1.);
    coverage=min(coverage,width/half_pixel);
    return (1.-coverage.x)*(1.-coverage.y);
}
float inset(vec2 p, float w) {
    return joint(p,vec2(w),fwidth(p));
}

#include "res://town/relative.gdshaderinc"

void vertex() {
    // The interior lining and the shell share a reveal at doors and windows.
    // Offset only the lining depth. Keep projection, collision and plan unchanged.
    POSITION = relative_clip(VERTEX, MODEL_MATRIX, INV_VIEW_MATRIX, VIEW_MATRIX, PROJECTION_MATRIX);
    if (PROJECTION_MATRIX[3][3]==0.0 && POSITION.w>0.0) {
        float separation=min(.0035,.002*POSITION.w);
        POSITION.z += PROJECTION_MATRIX[3][2]*separation/(POSITION.w-separation);
    }
    extent=vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz));
    metre=extent*VERTEX;
    from_door=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-arcade_spill.xyz;
    upward=NORMAL.y;
    face=abs(NORMAL);
    motif=round(COLOR.a*255.);
    log_level=INSTANCE_CUSTOM.a;
    pigment=pow(COLOR.rgb,vec3(2.18));
    contrast=pow(max(INSTANCE_CUSTOM.rgb,vec3(0.)),vec3(2.18));
    if (INSTANCE_CUSTOM.a<.5 && face.y>.99) metre.xz+=INSTANCE_CUSTOM.rg;
    curved_normal=vec4(0.);
    if (INSTANCE_CUSTOM.a< -1.5) {
        vec2 delta=(mat3(MODEL_MATRIX)*VERTEX).xz;
        float c=cos(INSTANCE_CUSTOM.b);
        float s=sin(INSTANCE_CUSTOM.b);
        metre.xz=INSTANCE_CUSTOM.rg+mat2(vec2(c,-s),vec2(s,c))*delta;
    } else if (INSTANCE_CUSTOM.a<-.5 && face.y<.01) {
        vec3 radial=mat3(MODEL_MATRIX)*vec3(VERTEX.x+INSTANCE_CUSTOM.r,0.,VERTEX.z+INSTANCE_CUSTOM.g);
        vec3 tangent=mat3(MODEL_MATRIX)*vec3(-NORMAL.z,0.,NORMAL.x);
        // Only circumferential plaster. Window returns and stair cuts stay square.
        if (INSTANCE_CUSTOM.b>.5) {
            vec3 corner=INSTANCE_CUSTOM.b<1.5?vec3(1.,VERTEX.y,0.):vec3(0.,VERTEX.y,-1.);
            float d=length(mat3(MODEL_MATRIX)*(VERTEX-corner));
            curved_normal=vec4(mat3(VIEW_MATRIX)*(-normalize(radial)),d);
        } else if (abs(dot(normalize(radial),normalize(tangent)))<.17) {
            curved_normal=vec4(mat3(VIEW_MATRIX)*(-normalize(radial)),0.);
        }
    }
    decal=VERTEX.xy+.5;
}

#include "res://town/crayon.gdshaderinc"
#include "res://terrain/rooms/decor/prints.gdshaderinc"

void fragment() {
    if (dot(curved_normal.xyz,curved_normal.xyz)>.5) {
        float bevel=1.-smoothstep(.0,.021,curved_normal.w);
        NORMAL=normalize(mix(NORMAL,normalize(curved_normal.xyz),bevel));
    }
    vec2 p=face.y>.51?metre.xz:(face.x>.5?metre.zy:metre.xy);
    float smudge=fleck(p*3.5);
    vec2 px=fwidth(p);
    float span=max(px.x,px.y);
    float dust=mix(fleck(p*72.),.5,smoothstep(.006,.022,span));
    vec3 ink=pigment;
    int id=int(motif+.1);
    ROUGHNESS=.86;
    if (id==16) {
        float height=p.y+log_level;
        float f=fract(height/.25);
        float wear=fleck(vec2(p.x*1.7,height*48.+smudge*.63));
        float seam=joint(vec2(.5,height/.25),vec2(0.,.042),vec2(0.,px.y/.25));
        float roll=abs(2.*f-1.);
        ink*=(1.+.135*(wear-.5))*(1.-.12*roll*roll)*mix(.63,1.,seam);
        ROUGHNESS=.84;
    } else if (id==14 || id==15) {
        // The station dado uses continuous staves and unbroken chair rails.
        vec2 plank=id==15?p.yx:p;
        float fibre=fleck(vec2(plank.x*2.7,plank.y*38.+smudge*.31));
        vec2 joint_uv=vec2(.5,plank.y/.165);
        float indent=id==15?joint(joint_uv,vec2(0.,.009),fwidth(joint_uv)):1.;
        ink*=(.975+.119*(fibre-.5))*mix(.74,1.,indent);
        ROUGHNESS=.74;
    } else if (id==0 || id==12) {
        vec2 s=(id==0?p:p.yx)/vec2(1.72,.21);
        vec2 footprint=fwidth(s);
        s.x+=noise_at(vec2(3.,floor(s.y)))*3.;
        vec2 grain=vec2(s.x*3.,s.y*8.+.37*sin(s.x*4.)+.32*smudge);
        float board=noise_at(floor(s));
        float detail=1.-smoothstep(.13,.68,footprint.y);
        float fibre=fleck(grain);
        float curl=sin(grain.y*3.6+2.8*fibre+board*4.);
        float tone=.899+.116*board+(.18*(fibre-.5)+.032*curl)*detail;
        ink*=mix(.96,tone,1.-smoothstep(.27,.87,footprint.y));
        ink*=mix(.66,1.,joint(s,vec2(.0011,.008),footprint));
        ROUGHNESS=.7;
    } else if (id==1 || id==2 || id==3) {
        vec2 s=p/(id==1?vec2(.69,.42):vec2(.256));
        vec2 footprint=fwidth(s);
        if(id==1) s.x+=mod(floor(s.y),2.)*.5;
        float detail=1.-smoothstep(.2,.7,max(footprint.x,footprint.y));
        vec2 cell=floor(s);
        if(id==3){
            // Use the centre of the winning lattice for *both* the joint and
            // the firing tint. A square UV cell splits a single terracotta tile.
            vec2 pitch=vec2(1.,1.73205081);
            vec2 f=mod(s,pitch)-pitch*.5;
            vec2 g=mod(s+pitch*.5,pitch)-pitch*.5;
            vec2 local=dot(f,f)<dot(g,g)?f:g;
            cell=round((s-local)*2./pitch);
            vec2 t=abs(local);
            vec2 edge=dot(t,vec2(.5,.8660254))>t.x?vec2(.5,.8660254):vec2(1.,0.);
            float dist=.5-dot(t,edge);
            float half_px=max(.0005,.5*dot(footprint,edge));
            // Average the thin mortar line over the pixel, including across
            // the cell boundary. Keep a narrow fired lip beside the grout.
            float grout=clamp((.011+half_px-dist)/(2.*half_px),0.,min(1.,.011/half_px));
            float lip=1.-smoothstep(.012-half_px,.029+half_px,dist);
            ink*=1.+.064*lip*detail;
            ink=mix(ink,ink*vec3(.55,.66,.77),grout);
            ROUGHNESS=.79+.09*grout;
        } else {
            if(id==2) {
                // Integrate alternating colours at grazing angles instead of
                // picking one full tile colour per pixel.
                vec2 half_px=max(vec2(.0001),.5*footprint);
                vec2 hi=1.-abs(mod(s+half_px,2.)-1.);
                vec2 lo=1.-abs(mod(s-half_px,2.)-1.);
                vec2 stripe=clamp((hi-lo)/(2.*half_px),vec2(-1.),vec2(1.));
                ink=mix(ink,contrast,.5-.5*stripe.x*stripe.y);
            }
            ink*=mix(.67,1.,joint(s,id==1?vec2(.003,.005):vec2(.009),footprint));
        }
        ink*=.985+.126*(noise_at(cell)-.5)*detail;
    } else if (id==4) {
        vec2 s=p/vec2(.9,1.8);
        ink=mix(contrast,ink,joint(vec2(s.x,.5),vec2(.019),fwidth(s)));
        ink*=.9+.16*dust;
    } else if (id==6) {
        ink=mix(vec3(.18,.077,.046),ink,inset(p/vec2(.26,.38),.025));
        EMISSION=ink*.15;
    } else if (id==7) {
        vec2 s=p/.17;
        float aa=max(.01,span*4.);
        ink*=mix(1.1,mix(.78,1.15,smoothstep(.26-aa,.26+aa,dot(abs(fract(s)-.5),vec2(1.)))),1.-smoothstep(.025,.084,span));
    } else if (id==8) {
        EMISSION=ink*1.25;
    } else if (id>=57 && id<61) {
        ink=face.z>.99?station_print(decal,extent.xy,id-57,contrast,dust):vec3(.14,.054,.023);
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
        float aa=max(.1,span*24.);
        ink=mix(ink,contrast,.55*mix(.08,1.-smoothstep(.9-aa,.9+aa,leaf),1.-smoothstep(.025,.069,span)));
    } else if (id>=30 && id<57 && face.z>.99) {
        ink=drawing(ink,decal,float(id-30),dust);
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
        float wall=tall*(1.-face.y)*(1.-step(.5,dot(curved_normal.xyz,curved_normal.xyz)));
        float ceiling=smoothstep(.54,.91,-upward);
        ink*=mix(vec3(1.),vec3(.74,.64,.61),bottom*wall);
        ink*=1.-wall*.17*top;
        ink*=mix(vec3(1.),vec3(.83,.80,.78),ceiling);
        // Preserve coloured whitewash in bright pools under the lights.
        float white=smoothstep(.31,.97,max(max(ink.r,ink.g),ink.b));
        ink*=1.-white*(OUTPUT_IS_SRGB?.22:.12);
        EMISSION=ink*vec3(.091,.081,.076);
    }
    if (arcade_spill.w>0. && id!=8) {
        float shop=arcade_spill.w*(1.-smoothstep(2.91,3.17,from_door.y));
        float edge=smoothstep(2.7,7.0,abs(from_door.x));
        vec3 base_ink=ink;
        vec3 reflected=mix(vec3(.74,.55,.38),vec3(.43,.32,.24),edge);
        vec3 lamp=OUTPUT_IS_SRGB ? vec3(1.,.788,.529) : vec3(1.,.584,.242);
        ink*=mix(vec3(1.),reflected,shop);
        EMISSION*=mix(vec3(1.),reflected,shop);
        float pool=.43+.57*smoothstep(.06,2.15,from_door.y);
        EMISSION+=base_ink*lamp*shop*pool*mix(.48,.19,edge)*(OUTPUT_IS_SRGB?1.:.52);
    }
    ALBEDO=ink*(.946+.076*smudge+.046*dust);
}
