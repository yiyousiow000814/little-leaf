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

def entrance(g,w,k,rng,c,style,lamp_side=-1):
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
    if shed or k in (2435,2244):return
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
            color=rng.choice(['b95f45','b45d3f','bd6246'])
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

def roof(f,a,h,H,k,rng,plaster):
    w,d=a['w'],a['d']
    kind,tone=a['roof'],a['color']
    if kind=='flat':
        layer(f,'Iron').b(0,0,h+.026,w+.24,d+.24,.195,tone)
        return
    straw_roof=k in (13599,13605)
    # The shop sign hangs on the street gable. Hips span the long axis.
    if k==11059 or (kind=='hip' and d>w):
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    ext=min(.422,.109*min(w,d))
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
            face=Frame(*f.at(x,0,h),f.a-side*pi/2,'Walls' if plaster==lime else ('Stone' if plaster==fieldstone else 'Paint'))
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

def build(p,g,levels):
    k=p['id']
    if k==2076 or p['kind']=='footbridge':return
    base,storeys,h,total,_=levels[k]
    rng=Random(k)
    if p['kind']=='silo' or k==2244:
        cylinder(p,base,h,total,rng)
        return
    kind=p['kind']
    barn=kind=='barn'
    shed=kind=='shed' and k!=2435
    school=k==2243
    boards=barn or shed
    wall='Paint' if boards else 'Stone' if k%5==0 or k in (1999,2435) else 'Walls'
    plaster=fieldstone if wall=='Stone' else lime
    if boards:plaster=rng.choice(['a4593c','97503b','aa6147']) if barn else rng.choice(['a5774e','97704f','83684a'])
    color={11059:'397771',11063:'b15535',2243:'497567',2435:'587d88'}.get(k,
        rng.choice([sage,sage,sage,sage,'678b7a','698694','875c45','b46545']))
    a=p['parts'][0]
    origin=Frame(a['x'],a['y'],base,a['angle'])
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
        if main:
            left,right=centre-door_w/2,centre+door_w/2
            runs=without(runs,left,right)
            head=2.85 if k==2307 else 2.36 if k in SHOP_WIDTH else 2.84 if barn else 2.51 if school else 2.26
            f.b(centre,-.071,(h+head)/2,door_w,.142,h-head,plaster,True)
            entry=f.sub(centre,0)
            if k in SHOP_WIDTH:
                local_shop_door()(entry,door_w,k,rng)
            else:
                entrance(entry,door_w,k,rng,wood if boards else color,kind,1 if left<.46 else -1)
                if school:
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
            stone.b(mid,0,-.181,hi-lo,.294,1.039,fieldstone)
            stone.b(mid,.017,.36,hi-lo,.319,.088,'dfcda5')
            count=ceil((hi-lo)/.589)
            step=(hi-lo)/count
            for j in range(count):
                x=lo+(j+.5)*step
                z=.086+rng.uniform(-.017,.017)
                stone.b(x,.152,z,step-.018,.045,.408,rng.choice(['cabb9c','bcab8c','d1bd9e']))
            if boards:
                for i in range(ceil((hi-lo)/.272)):
                    x=lo+i*.272
                    f.b(x,.014,h*.5+.173,.036,.058,h-.408,shade(plaster,.795))
        timber.b(.012,.021,h/2,.153,.168,h,beam)
        for j in range(storeys):
            z=3.2+j*3
            timber.b(L/2,.018,z-.124,L,.188,.168,beam)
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
                    casement(f,x,level,width,color,rng,not (boards or school) and side-width>1.25 and k%7!=1,kind)
                    if not j and school:
                        for s in (-1,1):timber.b(x+s*(side*.5-.106),.079,h/2,.153,.178,h-.14,beam)
                    if not j and main and k not in SHOP_WIDTH and not (school or boards or k==2435) and rng.random()<.29:
                        pot(f,x,.399,rng)
    for j,a in enumerate(p['parts']):
        f=Frame(a['x'],a['y'],base,a['angle'],'Roofs')
        H=(total-h)*(.758 if j else 1.)
        roof(f,a,h,H,k,rng,plaster)
        if not j and kind=='house' and (k%4!=0 or k in SHOP_WIDTH):
            stack(f,a,h,total,k)
