"""Wall runs follow the actual footprint, eaves follow each surveyed wing."""
from math import *
from random import Random
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
from functools import lru_cache
import shapely as sh
from shapely.geometry import Point,LineString
from mesh import Frame,shade
wood='724631';beam='905534';cream='ffebc1';straw='deac5a';iron='424d4c'
def tree(p,r,h,rng,fruit=False):
    # Crooked leader, radial scaffold branches and separately lit clumps.
    p.rod((0,0,-.18),(.09,-.07,h*.57),.045*h,wood,.021*h,9,solid=h>3)
    for i in range(6):
        a=2.4*i+rng.uniform(-.2,.2);dx,dy=cos(a),sin(a)
        v=r*(.58 if i<5 else .07)
        x,y=v*dx,v*dy
        z=h*(.58+i*.047)
        p.rod((.06,-.04,h*.32),(x,y,z),h*.025,wood,.024,6)
        f=p.sub(x,y,z,key='Leaves')
        tone=rng.choice(['749441','6f8d42','93a945','7b9c47'] if not fruit else ['65934a','4c8246'])
        f.ball(0,0,0,r*.64,tone,.89,1.06,9)
        for j in range(6):
            t=a+j*2.4
            X,Y,Z=cos(t)*r*.48,sin(t)*r*.47,rng.uniform(-.34,.27)*r
            f.ball(X,Y,Z,.346*r,shade(tone,1+Z/r*.49),1,.97,6)
            if fruit and j%2==1:f.ball(X*1.5,Y*1.5,Z-.18,.081,'ed972c')
def pot(p,x,y,rng):
    p.rod((x,y,0),(x,y,.36),.139,'ae5d40',.212,12)
    p.rod((x,y,.324),(x,y,.39),.223,'cf7953',n=12)
    for j in range(12):
        a=j*2.4
        X,Y=x+.202*cos(a),y+.203*sin(a)
        p.ball(X,Y,.489,.088,rng.choice(['517f42','829844','5e8e4a']),.96,1.12)
        p.ball(X,Y,.597,.056,rng.choice(['ffd062','fff2ca','e98660']),1,.69)
# Supplied by bake.py from the gdoor fixture layer before buildings are drawn.
garages=[]
SHOP_WIDTH={11059:1.4,11063:1.45,1999:1.75,2307:4.45}
lime='f1e6cc'
fieldstone='cbbd9c'
sage='5f8f78'

@lru_cache(maxsize=1)
def local_shop_door():
    # shell/shops.py also bakes assets on import. Resolve the local generator
    # explicitly even for isolated tests with tools/shell first on sys.path.
    spec=spec_from_file_location('wheat_shop_fronts',Path(__file__).with_name('shops.py'))
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.shop_door

def layer(f,name):
    return f.sub(0,0,key=name)

def casement(f,x,z,w,c,rng,shutters,style='house'):
    g=f.sub(x,0,z,key='Paint')
    school=style=='school'
    h=1.91 if school else (1.05 if style=='barn' else rng.choice([1.38,1.52,1.56]))
    # Glazing is opaque at this exterior-only stage. Recessed rails and a
    # separate light surface let the village dim the panes independently.
    g.b(0,.034,0,w+.164,.133,h+.168,wood)
    g.b(0,.096,0,w+.051,.077,h+.062,c)
    glass=layer(g,'Windows')
    glass.q((-w/2,.138,-h/2),(w/2,.138,-h/2),(w/2,.138,h/2),(-w/2,.138,h/2),rng.choice(['8aa6a6','87a1a5','9aaba4','7996a1']))
    n=4 if school else (3 if w>1.46 else 2)
    for j in range(n+1):
        g.b(w*(j/n-.5),.154,0,.056,.056,h+.055,cream)
    for j in [-.5,.5,.147 if not school else .196]:
        g.b(0,.155,j*h,w+.053,.063,.053,cream)
    if school:
        g.b(0,.154,-.154*h,w,.06,.051,cream)
    layer(g,'Stone').b(0,.104,-h/2-.096,w+.356,.35,.128,fieldstone)
    layer(g,'Timber').b(0,.087,h/2+.105,w+.315,.24,.122,beam)
    if not shutters:return
    sw=min(.425,w*.34)
    for s in (-1,1):
        v=g.sub(s*(w/2+.098),.143,0,s*rng.uniform(.1,.36))
        v.b(s*sw/2,0,0,sw,.068,h+.069,shade(c,.76))
        for j in range(10):
            l=h*(j/10-.5)
            v.q((s*.022,.035,l+h*.093),(s*(sw-.022),.035,l+h*.093),
                (s*(sw-.022),.071,l),(s*.022,.071,l),shade(c,rng.uniform(1.02,1.14)))
        for j in (.019,sw-.019):v.b(s*j,.055,0,.041,.055,h+.071,c)
        for j in [-.47,.47]:
            v.b(s*sw/2,.06,j*h,sw,.055,.114,c)
            layer(v,'Iron').b(s*.055,.096,j*h,.153,.019,.046,iron)

def lantern(g,x,z):
    p=g.sub(x,.23,z,key='Iron')
    p.b(0,-.128,.134,.063,.31,.055,iron)
    layer(p,'PorchLight').rod((0,0,-.116),(0,0,.118),.096,'ffcf78',.109,6)
    p.rod((0,0,.115),(0,0,.207),.147,iron,.031,6)
    p.rod((0,0,-.151),(0,0,-.115),.079,iron,.125,6)
    for j in range(3):
        a=j*tau/3
        p.b(cos(a)*.095,sin(a)*.095,0,.017,.017,.24,iron)

def entrance(g,w,k,rng,c,style,lamp_side=-1,design_info=None):
    barn=style=='barn'
    school=style=='school'
    shed=style=='shed'
    h=2.84 if barn else 2.51 if school else 2.26
    timber=layer(g,'Timber')
    metal=layer(g,'Iron')
    sill=layer(g,'Stone')
    sill.b(0,.294,-.061,w+.331,.69,.119,fieldstone,True)
    if not barn:sill.b(0,.769,-.149,w+.426,.33,.119,'bca684')
    for s in (-1,1):
        timber.b(s*(w/2+.055),.048,h/2,.148,.252,h,wood)
        sill.b(s*(w/2+.055),.062,.137,.207,.264,.273,fieldstone)
    timber.b(0,.088,h+.058,w+.415,.26,.169,beam)
    if design_info:
        design_info.entry(g,w,h,style)
    door=layer(g,'Paint')
    door.b(0,.021,h*.5,w,.114,h,shade(c,.7),True)
    split=barn or school
    n=16 if barn else 10 if split else 7
    for j in range(n):
        door.b(((j+.5)/n-.5)*w,.086,h/2,w/n-.009,.055,h-.083,shade(c,rng.uniform(.87,1.09)))
    for s in ((-1,1) if split else (1,)):
        u=s*w*.25 if split else 0
        d=w*.5 if split else w
        for z in (.183,h-.183):door.b(u,.141,z,d-.031,.059,.132,shade(c,1.18))
        if barn or shed:
            for turn in ((-1,1) if barn else (1,)):
                timber.rod((u+turn*d*.457,.157,.241),(u-turn*d*.457,.157,h-.241),.077,'c89968',n=4)
            for z in (.314,h-.323):metal.b(u+s*d*.373,.208,z,d*.261,.051,.071,iron)
        else:
            door.b(u,.148,1.575,d*.734,.063,.922,cream)
            layer(g,'Windows').b(u,.186,1.575,d*.651,.023,.81,'91aaa9')
            door.b(u,.205,1.575,.042,.036,.83,cream)
            door.b(u,.205,1.575,d*.673,.036,.041,cream)
            door.b(u,.149,.643,d*.759,.039,.564,shade(c,.82))
        metal.ball(u-s*d*.392,.222,1.015,.052,'c59856')
    if barn:
        metal.b(0,.201,h+.093,w+.477,.053,.081,iron)
        for j in [-.386,-.13,.13,.386]:
            metal.b(w*j,.195,h-.059,.069,.082,.331,iron)
            metal.rod((w*j,.197,h+.107),(w*j,.276,h+.107),.077,iron,n=9)
        return
    lantern(g,lamp_side*(w/2+.251),1.931)
    if design_info and not school:return
    if shed or k in (2435,2244) or (region>1 and k in shop_signs):return
    if school or k%3!=1:
        reach=1.37 if school else .796
        span=w+.87 if school else w+.573
        for s in (-1,1):
            x=s*(w/2+.08)
            timber.rod((x,.119,h-.361),(x,reach*.784,h+.176),.058,beam,n=5)
            timber.b(x,reach/2,h+.135,.123,reach,.142,wood)
        cover=layer(g,'Roofs')
        n=ceil(span/.254)
        for j in range(n):
            a,b=span*(j/n-.5),span*((j+1)/n-.5)
            color=design_info.tile if design_info else rng.choice(['b95f45','b45d3f','bd6246'])
            cover.q((a,0,h+.438),(b,0,h+.438),(b,reach,h+.214),(a,reach,h+.214),color)
            cover.rod((a,0,h+.438),(a,reach,h+.214),.033,shade(color,1.1),n=5)
        timber.b(0,reach-.014,h+.18,span,.091,.085,beam)
    if k==13599:
        bar=g.sub(w/2+.596,.125,1.96,key='Iron')
        bar.b(0,0,0,1.014,.084,.084,wood)
        for j in range(3):
            x=(j-1)*.29
            bar.rod((x,.083,-.32),(x,.083,-.69),.03,beam,n=5)
            for i in range(7):
                def pt(t):return (x+.141*sin(t*.521),.086,-.178-.153*cos(t*.521))
                bar.rod(pt(i),pt(i+1),.029,iron,.028 if i<6 else .005,5)

def school_clock(g):
    # The salvaged granary truss surrounds the clock. No lettering or numerals.
    p=g.sub(0,.144,1.48,key='Timber')
    q=layer(p,'Iron')
    q.rod((0,0,0),(0,.167,0),1.11,'43585b',1.079,36)
    q.rod((0,.165,0),(0,.199,0),1.008,'d09c51',n=36)
    layer(p,'Paint').rod((0,.196,0),(0,.235,0),.945,cream,n=36)
    for j in range(12):
        a=j*pi/6
        q.rod((sin(a)*.755,.241,cos(a)*.755),(sin(a)*.89,.241,cos(a)*.89),.025,iron,n=5)
    for a,l in [(-.92,.504),(.941,.746)]:
        q.rod((0,.254,0),(l*sin(a),.254,l*cos(a)),.049,'344a48',.026,5)
    q.ball(0,.271,0,.077,'bc7d32')
    for s in [-1,1]:
        p.rod((1.38*s,0,-1.43),(1.38*s,0,1.31),.104,beam,n=5)
        p.rod((4.77*s,0,-1.43),(1.38*s,0,1.31),.104,beam,n=5)

def book(g,z):
    p=g.sub(0,.223,z,key='Paint')
    p.b(0,0,0,1.345,.112,.649,sage)
    for s in (-1,1):
        p.q((0,.124,-.209),(s*.526,.079,-.134),(s*.526,.079,.224),(0,.124,.143),cream)
        p.rod((0,.124,-.229),(s*.548,.079,-.15),.028,'dba952',n=5)
    p.b(0,.13,-.038,.032,.021,.4,wood)

def roof(f,a,h,H,k,rng,plaster,wall=None):
    w,d=a['w'],a['d']
    kind,tone=a['roof'],a['color']
    if kind=='grassroof':
        # Rounded sod over an earthen vault, with its exposed soil visible at the edges.
        grass=layer(f,'Leaves')
        def pt(i,j):
            a=pi*j/16
            return (i*(w/2+.24),(d/2+.26)*cos(a),h-.031+(H+.031)*sin(a))
        for j in range(16):
            grass.q(pt(-1,j),pt(1,j),pt(1,j+1),pt(-1,j+1),shade('84954b',rng.uniform(.925,1.051)))
            for s in [-1,1]:
                f.tri((s*(w/2+.24),0,h-.031),pt(s,j),pt(s,j+1),tone)
                if j<6:
                    for i in range(8):
                        x=rng.uniform(-w/2,w/2)
                        _,y,z=pt(1,j)
                        grass.tri((x,s*y,z),(x+.085,s*y,z),(x+.1,s*y+s*.094,z+.128),'a7ae57')
        return
    if kind=='flat' and region>1:
        metal=layer(f,'Iron')
        metal.b(0,0,h+(H-.107)*.5,w+.21,d+.21,H-.107,tone)
        metal.b(0,0,h+H-.058,w+.373,d+.373,.116,shade(tone,.796))
        for sign in (-1,1):
            metal.b(0,sign*(d/2+.118),h+.126,w+.29,.071,.081,'567c7c')
        return
    if kind=='flat':
        layer(f,'Iron').b(0,0,h+.026,w+.24,d+.24,.195,tone)
        return
    straw_roof=k in (13599,13605) or kind=='thatch'
    # The shop sign hangs on the street gable. Hips span the long axis.
    if k==11059 or (kind=='hip' and d>w):
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    ext=min(.422,.109*min(w,d))
    if k==2001:ext=1.073
    if region==5:ext=1.24 if k==1952 else .716
    L,D=w*.5+ext,d*.5+ext
    ridge=max(.06,L-D*.894) if kind=='hip' else L
    r=layer(f,'Straw' if straw_roof else 'Roofs')
    timber=layer(f,'Timber')
    top=h+H
    # Overlap the wall plane. All caps, rolled hip lines and stacks fit
    # under the recorded ridge elevation, including on very small sheds.
    cap=min(.119,H*.133)
    high=top-cap
    eaves=h-.067
    def panel(a,b,c,d):
        def lerp(u,v,t):return tuple(x+t*(y-x) for x,y in zip(u,v))
        def lower(pt,d):return (pt[0],pt[1],pt[2]-d)
        def point(t,x):return lerp(lerp(a,d,t),lerp(b,c,t),x)
        rows=max(2,round(hypot(high-eaves,D)/(.374 if straw_roof else .346)))
        timber.rod(lower(a,.127),lower(b,.127),.09,beam,n=6)
        r.q(lower(a,.16),lower(b,.16),b,a,shade(tone,.803))
        for i in range(rows):
            t=i/rows
            end=(i+1)/rows
            width=dist(point(t,0),point(t,1))
            count=max(1,round(width/(.202 if straw_roof else .29)))
            step=.046 if straw_roof else .028
            if i==0:
                # Distinct barrel rolls and the ragged straw fringe cast real shadows.
                for j in range(count):
                    u=point(0,j/count)
                    v=point(0,(j+1)/count)
                    if straw_roof:
                        for m in range(5):
                            a1=lerp(u,v,m*.2)
                            b1=lerp(u,v,(m+1)*.2)
                            q=lower(lerp(a1,b1,.5),rng.uniform(.184,.297))
                            r.tri(a1,b1,(q[0]*1.019,q[1]*1.019,q[2]),shade(tone,rng.uniform(.83,1.121)))
                    else:
                        m=lerp(u,v,.5)
                        m=(m[0]*1.009,m[1]*1.009,m[2]+.055)
                        b1=lower(point(end,(j+.5)/count),step-.037)
                        r.tri(u,m,lower(m,.078),shade(tone,.86))
                        r.tri(m,v,lower(m,.078),shade(tone,.88))
                        r.tri(u,m,b1,tone)
                        r.tri(m,v,b1,shade(tone,1.084))
            for j in range(count):
                u,v=j/count,(j+1)/count
                a1,b1=point(t,u),point(t,v)
                c1,d1=lower(point(end,v),step),lower(point(end,u),step)
                color=shade(tone,rng.uniform(.943,1.067))
                if straw_roof:
                    z=rng.uniform(.031,.066)
                    m=lower(lerp(a1,b1,.5),-z)
                    r.q(a1,m,lerp(c1,d1,.5),d1,color)
                    r.q(m,b1,c1,lerp(c1,d1,.5),shade(color,.966))
                else:
                    r.q(a1,b1,c1,d1,color)
                if i:
                    r.q(lower(a1,step+.007),lower(b1,step+.007),b1,a1,shade(color,.853 if not straw_roof else .949))
    for side in (-1,1):
        def at(x,t):return x*(L*(1-t)+ridge*t),side*D*(1-t),eaves+(high-eaves)*t
        # External normal follows the two opposite pitches.
        panel(at(side,0),at(-side,0),at(-side,1),at(side,1))
        for sign in [-1,1]:
            r.rod(at(sign,0),at(sign,1),cap*.779,shade(tone,.933),n=7)
        if kind=='hip':
            apex=(side*ridge,0,high)
            panel((side*L,-side*D,eaves),(side*L,side*D,eaves),apex,apex)
        else:
            # Gable wall sits on the surveyed wall, below the flying verge.
            x=side*w/2
            face=Frame(*f.at(x,0,h),f.a-side*pi/2,wall or ('Walls' if plaster==lime else ('Stone' if plaster==fieldstone else 'Paint')))
            face.tri((-D,0,eaves-h),(0,0,high-h),(D,0,eaves-h),plaster)
            for sg in (-1,1):
                timber.rod((side*L,sg*D,eaves-.097),(side*L,0,high-.088),.083,beam,n=5)
            if k==2243:
                school_clock(face)
            elif k!=11059 and H>1.48:
                timber.b(x,0,h+(high-h)*.49,.124,.161,(high-h)*.975,beam)
                for sg in (-1,1):
                    timber.rod((x,sg*D*.626,h),(x,0,h+(high-h)*.704),.071,beam,n=4)
        for j in range(max(1,ceil(w/.764))):
            timber.b(-w/2+(j+.5)*w/ceil(w/.764),side*(D-ext/2),h-.172,.102,ext+.08,.151,beam)
        timber.b(0,side*(D-ext/2),h-.137,2*L,ext+.125,.084,'a47348')
    r.rod((-ridge,0,high),(ridge,0,high),cap,shade(tone,.913),n=10)
    for j in range(ceil(2*ridge/.467)):
        x=-ridge+j*.467
        r.rod((x,0,high-.007),(x+.043,0,high-.007),cap+.006,shade(tone,1.03),n=7)

def stack(f,a,h,total,k):
    if k==11059:
        # Map symbol sr_wheat draws its stack at (3.6,-7) from (7404.4,8594.2),
        # angle 2.566. Convert once to wing coordinates to follow relocations.
        g=f.sub(3.498915,.299403,key='Stone')
        w,d=1.3,1.1
    else:
        g=f.sub(a['w']*.288,-a['d']*.213,key='Stone')
        w,d=.68,.637
    z=h+(total-h)*.229
    g.b(0,0,(z+total)*.5,w,d,total-z-.107,'bba787')
    for ht,col in [(-.291,'afa083'),(-.109,'d8c59d')]:
        g.b(0,0,total+ht,w+.137,d+.124,.124,col)
    g.b(0,0,total-.038,w-.116,d-.114,.034,'514134')

def cylinder(p,base,h,total,rng):
    a=p['parts'][0]
    library=p['id']==2244
    f=Frame(a['x'],a['y'],base,a['angle'],'Stone' if library else 'Iron')
    rx,ry=a['w']/2,a['d']/2
    n=36
    def ring(z,scale=1.,extra=0):
        return [((rx*scale+extra)*cos(i*tau/n),(ry*scale+extra)*sin(i*tau/n),z) for i in range(n)]
    def shell(low,high,color,solid=False):
        for j in range(n):
            f.q(low[j-1],low[j],high[j],high[j-1],shade(color,rng.uniform(.975,1.025)),solid)
    shell(ring(-.83),ring(h),fieldstone if library else 'b6b5a7',True)
    for z in ([.3,3.17,6.16,h-.14] if library else [.38,h*.51,h-.15]):
        shell(ring(z-.102,extra=.064),ring(z+.086,extra=.064),beam if library else '787d77')
    metal=layer(f,'Iron')
    if library:
        for j in range(12):
            side=f.sub(0,0,0,j*tau/12).sub(0,ry-.022)
            for i in range(3):
                if j==6 and i==0:
                    entrance(side,1.43,2244,rng,sage,'house')
                    book(side,2.767)
                else:casement(side,0,i*3.+1.624,1.038,sage,rng,False)
    else:
        # Folded metal seams and a caged service ladder.
        for j in range(n):
            metal.rod(ring(.314)[j],ring(h)[j],.023,'999b98',n=4)
        for x in [-.254,.254]:
            metal.rod((x,ry+.168,.25),(x,ry+.168,h+.367),.039,iron,n=6)
            for z in [.5,h-.338]:
                metal.rod((x,ry-.091,z),(x,ry+.168,z),.036,iron,n=5)
        for j in range(int(h/.285)):
            metal.b(0,ry+.171,.316+j*.285,.489,.056,.043,'696f68')
        for j in range(2,int(h)):
            for i in range(8):
                def hoop(t):return (.441*cos(pi*t/8),ry+.167+.596*sin(pi*t/8),j)
                metal.rod(hoop(i),hoop(i+1),.024,iron,n=4)
    roof=a['roof']
    prev=ring(h,extra=.192)
    for j in range(1,10):
        t=j/9
        if roof=='cone':size,y=1-t*.979,t
        else:size,y=cos(t*pi*.492),sin(t*pi*.492)
        new=ring(h+(total-h-.078)*y,size,.192*size)
        for i in range(n):
            metal.q(prev[i-1],prev[i],new[i],new[i-1],shade(a['color'],1 if i%2 else .965))
            if i%3==0:metal.rod(prev[i],new[i],.035,shade(a['color'],.873),n=5)
        prev=new
    metal.rod((0,0,total-.18),(0,0,total),.217,shade(a['color'],.877),.139,12)


def without(runs,a,b):
    return [(l,r) for u,v in runs for l,r in ((u,min(a,v)),(max(b,u),v)) if r-l>.002]

region=1
# Explicitly select the village, never enable a new design on another map.
design=0
avoid=None
shop_signs={2022,12243,12252,2012,11708,11709,2319,2251,13113,2002,11258,11259,16587,2295,1952,2494,11979,16660,2317,11209,13074,11367}
open_fronts={2012,13113,2002,11258,2311,2484,2017,2001,2483,2004}

def portico(f,w,reach,tone):
    q=layer(f,'Timber')
    for sign in (-1,1):
        x=(w*.5-.243)*sign
        q.b(x,reach-.267,1.298,.184,.196,2.596,wood,True)
        q.b(x,reach*.5,2.601,.172,reach,.182,beam)
        q.rod((x,reach-.267,1.96),(x,reach-.878,2.57),.074,wood,n=5)
        q.rod((x,reach-.267,2.08),(x-.49*sign,reach-.267,2.58),.075,wood,n=5)
        layer(q,'Stone').b(x,reach-.267,.163,.29,.28,.326,fieldstone)
    q.b(0,reach-.267,2.562,w,.201,.182,beam)
    tiles=layer(q,'Roofs')
    for i in range(5):
        y=reach*i/5
        end=reach*(i+1)/5
        z=3.077-.084*i
        tiles.q((-w/2,y,z),(w/2,y,z),(w/2,end,z-.059),(-w/2,end,z-.059),tone)
        q.b(0,end,z-.104,w,.064,.095,beam)
    for i in range(ceil(w/.256)+1):
        x=w*(i/ceil(w/.256)-.5)
        tiles.rod((x,0,3.079),(x,reach,2.681),.041,shade(tone,1.08),n=6)

def open_bay(f,L,centre,h,k,plaster,tone):
    # Recessed shop floor. All piers have physical clearance at the marked entry.
    a,b=(max(.22,centre-2.2),min(L-.22,centre+2.2)) if k in (2017,2311,2484) else (.22,L-.22)
    industrial=k in (2311,2484)
    q=layer(f,'Iron' if industrial else 'Timber')
    trim='486467' if industrial else wood
    mid,span=(a+b)/2,b-a
    f.b(mid,-.071,(h+2.86)/2,span,.142,h-2.86,plaster,True)
    depth=5.5 if k in (2004,2483,2017,2001) else 3.28
    q.b(mid,-depth*.5,-.086,span,depth,.17,'b6a991' if industrial else 'b58c5c',True)
    q.b(mid,-depth*.5,2.91,span,depth,.104,'a97c52')
    q.b(mid,.031,2.934,span+.22,.245,.232,trim)
    n=ceil(span/5.49)
    for i in range(n+1):
        x=a+i*span/n
        if i not in (0,n) and abs(x-centre)<1.1:continue
        q.b(x,0,1.434,.173,.201,2.868,trim,True)
        q.b(x,-depth*.5,2.79,.157,depth,.157,trim)
        for sign in (-1,1):
            if 0<i+sign*.5<n:q.rod((x,0,2.249),(x+sign*.58,0,2.827),.068,trim,n=5)
    if k==2004:
        for i in range(ceil(span/.237)):
            step=span/ceil(span/.237)
            q.b(a+step*(i+.5),.018,(h+3.06)/2,step-.01,.061,h-3.06,shade(plaster,1+.073*sin(i*3.6)))
        # A pair of sliding rails just above the opening.
        layer(q,'Iron').b(mid,.167,3.012,span+.35,.066,.071,iron)
    if k==2001:portico(q.sub(mid,0),span,2.26,tone)
    return [(0,a),(b,L)]

def feather_bundle(f,x,z,w):
    # A tied sheaf behind the lower sash; keep the light surface visible.
    p=f.sub(x,.151,z-.573,key='Props')
    for i in range(9):
        u=(i-4)*w*.074
        y=.003*i
        top=.69+.122*cos(i*2.37)
        p.rod((u*.19,y,.014),(u,y,top),.007,'dcb983',.004,4)
        for s in [-1,1]:
            mid=(u*.816+s*.061,y+.005,top*.719)
            p.tri((u*.441,y,top*.337),mid,(u,y,top),['fff9e8','edece1','fffae7'][i%3])
    p.b(0,.018,.121,w*.276,.047,.044,'af8965')

def airy_frame(f,a,h,total,k,rng,style=None):
    # A continuous raised deck with structural posts. Slats and glass
    # have independent mesh layers and no opaque wall behind them.
    w,d=a['w'],a['d']
    f=layer(f,'Timber')
    f.b(0,0,-.108,w,d,.221,'ab7954',True)
    for side in [-1,1]:
        for along in (True,False):
            L=w if along else d
            q=f.sub(0,side*d/2,0,0 if side==1 else pi) if along else f.sub(side*w/2,0,0,-side*pi/2)
            n=ceil(L/(2.16 if a['roof']=='glass' else 3.91))
            step=L/n
            q.b(0,0,h-.094,L,.178,.191,beam)
            for j in range(n):
                x=j*step-L/2
                q.b(x,0,h*.5,.139,.14,h,wood,True)
                if a['roof']=='glass':
                    if not along:continue
                    pane=layer(q,'Glass')
                    pane.q((x,0,.227),(x+step,0,.227),(x+step,0,h-.118),(x,0,h-.118),'cfe6e2')
                    for z in [.183,.894,2.47]:q.b(x+step*.5,0,z,step,.113,.084,'91866f')
                elif k==2167:
                    if along and j==n//2:continue
                    for z in [.33,h*.5,h-.422]:
                        q.b(x+step*.5,-.021,z,step,.126,.136,'ad835e')
                    count=ceil(step/.241)
                    for i in range(count):
                        q.b(x+step*(i+.5)/count,.082,h*.5,step/count-.049,.072,h-.21,
                            shade('b18662',rng.uniform(.91,1.07)))
                elif along:
                    q.rod((x,0,h-.853),(x+.733,0,h-.117),.06,beam,n=5)
    if a['roof']=='glass':
        for sign in (-1,1):
            pane=layer(f,'Glass')
            pane.q((-w/2,sign*d/2,h),(w/2,sign*d/2,h),(w/2,0,total-.053),(-w/2,0,total-.053),a['color'])
            for i in range(ceil(w/2.16)+1):
                x=w*(i/ceil(w/2.16)-.5)
                f.rod((x,sign*d/2,h),(x,0,total-.054),.046,'877761',n=5)
        f.b(0,0,total-.047,w,.117,.094,'977a59')
    elif a['roof']=='flat' and style and style.region>2:
        style.shed_cover(f,a,h,total)
    elif a['roof']=='flat':
        layer(f,'Iron').b(0,0,total-.081,w+.34,d+.34,.162,a['color'])
        for s in [-1,1]:
            f.b(0,d*.47*s,(h+total)/2,w,.143,total-h,beam)
    else:
        if not style or not style.roof(f,a,h,total,True):
            roof(f,a,h,total-h,k,rng,'b18662')
    if k==2167:
        for y in [-d*.311,0.,d*.311]:
            for z in (1.83,4.21):
                f.rod((-w/2,y,z),(w/2,y,z),.036,wood,n=5)
                for x in range(-17,18,2):
                    feather_bundle(f.sub(x,y),0,z-.18,1.29)

def regional_palette(k,kind,wall,plaster,color):
    if region==2:
        if k==2255:return 'Timber','ad8b65','658897'
        if kind=='house':
            return 'Walls','f6eedb',['88a8ad','7195a2','7195a2','789895','698994'][k%5]
    if region==3 and kind not in ('barn','shed'):
        return ('Stone',fieldstone,'375c4a') if k%3!=1 or k in (2251,2012) else ('Walls',lime,'54725a')
    if region==4:
        if k in (2099,2311,2484,16587):return 'Walls','e2dfcf','4a7175'
        if kind in ('school','house','hospital'):return 'Walls',lime,['678a84','748796','486f79'][k%3]
    if region==5:
        return 'Timber',['a79882','aa9b85','918b7b','ab9b89','968d79'][k%5],['537a70','617a78','5e777d'][k%3]
    if region==6 and kind not in ('shed','ware','factory'):
        return 'Walls',['f1e9d4','eee8d6','f4efdf'][k%3],['4b796c','4d7775','547a7e'][k%3]
    if region==7:
        if kind=='barn' or k==2004:
            return 'Paint',['9f4736','ad5143','9a483d','b3634a'][k%4],'833e32'
        if kind!='shed':return 'Walls',lime,'7b6854'
    return wall,plaster,color

def build(p,g,levels):
    k=p['id']
    if k==2076 or p['kind']=='footbridge':return
    base,storeys,h,total,_=levels[k]
    rng=Random(k)
    style=None
    if 2<=region<=7 and design==region:
        from regional import Style
        style=Style(region,p,avoid)
    if p['kind']=='silo' or k==2244:
        if style and region==7:
            style.granary(p,base,h)
            p=dict(p,parts=[dict(p['parts'][0],color=style.tile)])
        cylinder(p,base,h,total,rng)
        return
    if k==2476:
        # The malt works is one survey entry with separate hall and conical bin.
        bin_part=dict(p,parts=p['parts'][1:])
        if style:
            style.granary(bin_part,base,h)
            bin_part=dict(p,parts=[dict(bin_part['parts'][0],color=style.tile)])
        cylinder(bin_part,base,h,total,rng)
        g=max(g.geoms,key=lambda part:part.area)
        p=dict(p,parts=p['parts'][:1])
    kind=p['kind']
    barn=kind=='barn' or (region>1 and kind=='ware')
    shed=kind=='shed' and k!=2435
    school=kind=='school'
    boards=barn or shed or k in (2255,2483,2004)
    wall='Paint' if boards else 'Stone' if k%5==0 or k in (1999,2435) else 'Walls'
    plaster=fieldstone if wall=='Stone' else lime
    if boards:plaster=rng.choice(['a4593c','97503b','aa6147']) if barn else rng.choice(['a5774e','97704f','83684a'])
    color={11059:'397771',11063:'b15535',2243:'497567',2435:'587d88'}.get(k,
        rng.choice([sage,sage,sage,sage,'678b7a','698694','875c45','b46545']))
    a=p['parts'][0]
    wall,plaster,color=regional_palette(k,kind,wall,plaster,color)
    if style:
        wall,plaster,color=style.wall,style.plaster,style.door
    origin=Frame(a['x'],a['y'],base,a['angle'])
    if region>1 and (kind in ('canopy','greenhouse') or k in (2167,2256,13657,16702)):
        airy_frame(origin,a,h,total,k,rng,style)
        return
    coords=list(sh.orient_polygons(g.simplify(.056)).exterior.coords)
    edges=[LineString([v,u]) for u,v in zip(coords,coords[1:]) if dist(u,v)>.03]
    # Unmarked barns and sheds look out from their main wing's long face.
    target=Point(p.get('door',origin.at(0,a['d']/2)[:2]))
    front=min((edge for edge in edges if edge.length>1.69),key=target.distance)
    door_w=SHOP_WIDTH.get(k,3.67 if barn else 2.28 if school else 1.4 if shed else 1.22)
    # Survey edges are rounded to 10 cm. Keep the exact longitudinal door mark.
    centre=front.project(target)
    if 'door' not in p:centre=front.length/2
    door_w=min(door_w,2*min(centre,front.length-centre)-.23)
    assert door_w>.64,(k,centre,front.length)
    for edge in edges:
        (x,y),(u,v)=edge.coords
        L=edge.length
        f=Frame(x,y,base,atan2(v-y,u-x),wall)
        timber=layer(f,'Timber')
        stone=layer(f,'Stone')
        main=edge==front
        runs=[(0,L)]
        gaps=[]
        for xy in garages:
            pos=Point(*xy[:2])
            if edge.distance(pos)<.23:
                gx=edge.project(pos)
                gaps.append((gx-1.77,gx+1.77))
        if style and main:style.porch(f,L,centre,door_w,gaps)
        if main and k in open_fronts:
            runs=open_bay(f,L,centre,h,k,plaster,style.tile if style else a['color'])
        elif main:
            left,right=centre-door_w/2,centre+door_w/2
            runs=without(runs,left,right)
            head=2.85 if k==2307 else 2.36 if k in SHOP_WIDTH else 2.84 if barn else 2.51 if school else 2.26
            f.b(centre,-.071,(h+head)/2,door_w,.142,h-head,plaster,True)
            entry=f.sub(centre,0)
            if k in SHOP_WIDTH:
                local_shop_door()(entry,door_w,k,rng)
            else:
                entrance(entry,door_w,k,rng,wood if boards and not style else color,'barn' if barn else kind,1 if left<.46 else -1,style)
                if k==2251:portico(entry,3.92,2.17,style.tile if style else a['color'])
                if k==2243:
                    book(entry,3.44)
                    bell=entry.sub(0,.366,4.51,key='Iron')
                    bell.b(0,-.146,.751,.17,.779,.138,wood)
                    bell.rod((0,0,.19),(0,0,.77),.024,iron)
                    bell.rod((0,0,-.22),(0,0,.334),.353,'b47f37',.174,18)
                    bell.rod((0,0,-.28),(0,0,-.196),.427,'da9c4d',.343,18)
                    bell.ball(0,0,-.318,.083,'774622')
            stone.b(centre,-.071,-.469,door_w,.142,.867,fieldstone)
        for lo,hi in runs:
            mid=(hi+lo)/2
            f.b(mid,-.071,h/2-.416,hi-lo,.142,h+.832,plaster,True)
        clear=runs
        for lo,hi in gaps:clear=without(clear,lo,hi)
        for lo,hi in clear:
            mid=(hi+lo)/2
            if style and style.base(f,lo,hi):continue
            if region==5:
                span=hi-lo
                timber.b(mid,.144,-.093,span,.448,.186,'977c5d',True)
                timber.b(mid,.138,.082,span,.239,.157,wood)
                n=ceil(span/2.15)
                for i in range(n):
                    x=lo+span*(i+.5)/n
                    timber.b(x,.191,-.352,.221,.242,.611,wood)
                for i in range(ceil(h/.246)):
                    z=h*(i+.5)/ceil(h/.246)
                    timber.b(mid,.012,z,span,.051,h/ceil(h/.246)-.014,shade(plaster,rng.uniform(.91,1.061)))
                if k==11979:
                    # A high sheer at bow and stern, with a painted stripe below the rail.
                    for i in range(12):
                        def rail(t,z):return (lo+t*span,.38+.19*sin(t*pi),z+.44*(2*t-1)**4)
                        t,u=i/12,(i+1)/12
                        timber.q(rail(t,-.12),rail(u,-.12),rail(u,.329),rail(t,.329),'704a34')
                        timber.rod(rail(t,.351),rail(u,.351),.051,cream,n=6)
                        timber.rod(rail(t,.21),rail(u,.21),.066,'528580',n=6)
                continue
            stone.b(mid,0,-.181,hi-lo,.294,1.039,fieldstone)
            stone.b(mid,.017,.36,hi-lo,.319,.088,'dfcda5')
            count=ceil((hi-lo)/.589)
            step=(hi-lo)/count
            for j in range(count):
                x=lo+(j+.5)*step
                z=.086+rng.uniform(-.017,.017)
                stone.b(x,.152,z,step-.018,.045,.408,rng.choice(['cabb9c','bcab8c','d1bd9e']))
            if region==6 and wall=='Walls':
                # Uneven damp tide mark in a paler lime wash, kept below the sills.
                for i in range(count):
                    x=lo+step*i
                    z=.456+.138*abs(sin(x*.807+k))
                    f.q((x,.005,.394),(x+step,.005,.394),(x+step,.005,z+.044),(x,.005,z),
                        shade('c6c9ae',rng.uniform(.974,1.039)))
            if region==7 and (barn or k==2004):
                n=ceil((hi-lo)/.257)
                for i in range(n):
                    step=(hi-lo)/n
                    x=lo+(i+.5)*step
                    tone=shade(plaster,rng.uniform(.866,1.149))
                    f.b(x,.016,h*.5+.178,step-.014,.063,h-.41,tone)
                    if rng.random()<.37:
                        f.tri((x-.065,.05,.419),(x+.046,.05,.417),(x-.03,.05,rng.uniform(.52,.797)),'b07b58')
                continue
            if boards and k not in (2311,2484,2099) and (not style or wall=='Timber'):
                for i in range(ceil((hi-lo)/.272)):
                    x=lo+i*.272
                    f.b(x,.014,h*.5+.173,.036,.058,h-.408,shade(plaster,.795))
        if style:style.edge(f,L,h,storeys)
        else:timber.b(.012,.021,h/2,.153,.168,h,beam)
        if k in (13649,13654):continue
        for j in range(storeys):
            z=3.2+j*3
            if not style:timber.b(L/2,.018,z-.124,L,.188,.168,beam)
            if not j and k==2246:continue
            spans=[(0,L)] if j else clear
            if main:
                margin=2.43 if k==2307 else 1.14 if k==13599 else .52 if k in SHOP_WIDTH else .357
                if j==0 or school:spans=without(spans,centre-door_w/2-margin,centre+door_w/2+margin)
            for lo,hi in spans:
                span=hi-lo
                if span<(2.14 if not shed else 2.5):continue
                if shed and not main and L<=3.6:continue
                n=max(1,round(span/(5.1 if boards else 3.97 if school else 3.39)))
                for i in range(n):
                    x=lo+span*(i+.5)/n
                    side=span/n
                    width=min(side-.717,2.44 if school else 1.24 if boards else rng.choice([1.245,1.445,1.675]))
                    level=j*3+1.657
                    # Leave the raised end of the basement stair clear.
                    if k==1999 and main and j==0 and x>centre:continue
                    if style:
                        style.window(f,x,level,width,color,not shed and side-width>1.13)
                        if region==6 and not j:
                            for sign in (-1,1):
                                timber.b(x+sign*(width*.5+.207),.047,(h+.73)/2,.118,.163,h-.73,style.trim)
                    else:
                        casement(f,x,level,width,color,rng,not (boards or school) and side-width>1.25 and k%7!=1,kind)
                    if k==2022:feather_bundle(f,x,level,width)
                    if not j and school and (not style or region==4):
                        for s in (-1,1):timber.b(x+s*(side*.5-.106),.079,h/2,.153,.178,h-.14,beam)
                    if not j and main and k not in SHOP_WIDTH and k not in shop_signs and not (school or boards or k==2435) and rng.random()<.29:
                        pot(f,x,.399,rng)
    for j,a in enumerate(p['parts']):
        f=Frame(a['x'],a['y'],base,a['angle'],'Roofs')
        H=(total-h)*(.758 if j and k!=2245 else 1.)
        if style and region>2 and a['roof']=='flat':
            style.shed_cover(f,a,h,h+H)
        elif not style or not style.roof(f,a,h,h+H,not j):
            roof(f,a,h,H,k,rng,plaster,wall if region>1 else None)
        if not j and (style.has_flue() if style else kind=='house' and k!=2017 and (k%4!=0 or k in SHOP_WIDTH)):
            if style and region>2:style.flue(f,a,h,total)
            else:stack(f,a,h,total,k)
