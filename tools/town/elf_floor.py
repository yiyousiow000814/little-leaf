"""Forest understorey, riverstone trails and outdoor props, in survey metres."""
from collections import Counter
from math import sin, cos, atan2, tau, pi, hypot
from random import Random
import numpy as np
import shapely as sh
from bake_town import mesh, geo, topo, read

def fern(f,rng,size):
    # Pinnae curve down at their tip. A narrower, unfurled centre frond.
    for i in range(9):
        q=f.sub(0,0,-.04,2.4*i,key='ElfFern')
        r=size*rng.uniform(.47,1.02)
        color=rng.choice(('629545','7eb953','4a9558','63aa69','90c465'))
        def p(t):return r*t,.054*sin(t*5)*r,r*(1.8*t-1.32*t*t)
        for j in range(8):
            t=j/8.
            a,b=p(t),p(t+.125)
            q.tri((a[0],a[1]-.017*r,a[2]),(a[0],a[1]+.017*r,a[2]),b,'bfdb68')
            for s in [-1,1]:
                w=.183*r*s*sin((.083+t)*pi)**.66
                q.tri(a,(a[0]+.117*r,a[1]+w,a[2]+.091*r),b,mesh.shade(color,.7+.53*t))
                q.tri(b,(a[0]+.117*r,a[1]+w,a[2]+.091*r),(b[0]+.043*r,b[1]+w*.55,b[2]+.015*r),color)

def lantern(f):
    wood='775539'
    last=(0,0,-.22)
    for i in range(1,10):
        t=i/9
        end=(.73*t**4-.135*sin(t*4),.13*sin(t*pi),3.32*t-.93*t**9)
        f.rod(last,end,.078-.045*t,wood,n=7)
        last=end
    glow=f.sub(*last,key="ElderGlow")
    glow.ball(0,0,-.25,.155,'eeffae',1,1.6,10)
    for i in range(5):
        q=glow.sub(0,0,.015,tau*i/5,key='ElfFern')
        q.q((0,0,0),(.185,.107,-.117),(.27,0,-.26),(.185,-.107,-.117),'77b969')

def ring(f,rng,r):
    ledge=f.sub(0,0,0,key='Stone')
    # Worn rock, the moss grows in patches above the darker foot.
    prev=None
    irregular=[rng.uniform(.89,1.08) for i in range(13)]
    for z,wide,col in [(-.48,.91,'746751'),(.22,1,'7b826c'),(.54,.89,'989987'),(.61,.735,'b0b6a0'),(.638,.52,'96ae58'),(.672,.02,'80af54')]:
        loop=[(cos(i*tau/13)*w*wide*r,sin(i*tau/13)*w*wide*r*.75,(z+.027*sin(i*tau/13))*r) for i,w in enumerate(irregular)]
        if prev:
            for i in range(13):
                ledge.q(prev[i-1],prev[i],loop[i],loop[i-1],mesh.shade(col,.92+.1*irregular[i]))
        prev=loop

def path_details():
    rng=Random(740)
    stairs=sh.union_all([g.buffer(1.24) for p,g in geo('桥和隧道')])
    dirt=sh.union_all([g for p,g in topo.paves])
    bed=dirt.buffer(-.46).difference(stairs).difference(sh.Point(2970,3870).buffer(54.))
    sh.prepare(bed)
    stone=mesh.Frame(key='Stone')
    # Loose runs of river stones skip intersections, roots and the cave.
    n=0
    for p,g in geo('道路'):
        t=rng.random()
        while t<g.length-.2:
            a=g.interpolate(t)
            b=g.interpolate(t+.16)
            angle=atan2(b.y-a.y,b.x-a.x)
            drift=.27*sin(t*.81)+rng.uniform(-.23,.23)
            x,y=a.x-drift*sin(angle),a.y+drift*cos(angle)
            if sh.contains_xy(bed,x,y):
                f=stone.sub(x,y,.031,angle+rng.uniform(-.44,.44))
                w=rng.uniform(.19,.36)
                d=rng.uniform(.32,.47)
                color=rng.choice(('b4b6a0','9aa088','c4bfa6','a7a895'))
                def spot(u,v,h):
                    px,py,z=f.at(u,v,h)
                    return px,py,topo.road(px,py)+z
                centre=spot(0,0,.029)
                prev=None
                for j in range(9):
                    idx=j%8
                    t0=idx*tau/8
                    m=.86+.16*sin(idx*7.1+x)
                    pt=spot(cos(t0)*w*m,sin(t0)*d*m,.015)
                    foot=spot(cos(t0)*w*m*1.08,sin(t0)*d*m*1.08,-.047)
                    if prev:
                        stone.tri(centre,prev,pt,color)
                        stone.q(prev,pt,foot,low,mesh.shade(color,.76))
                    prev,low=pt,foot
                n+=1
            t+=rng.uniform(.86,1.42) if rng.random()<.78 else rng.uniform(3.3,8.)
    return n

def build():
    import things,reg_misc,reg_props
    rng=Random(271)
    avoid=sh.STRtree([g for _,g in topo.paves])
    counts,holds=Counter(),Counter()
    lights=[]
    for p,point in geo('小物件'):
        k=p['kind']
        if k in ('round','reeds','lily','firefly','duck','fall'):continue
        if k in ('ladder','crownring','sr_mend','bookleaf'):
            holds[k]+=1
            continue
        x,y=point.coords[0]
        z=topo.z(x,y)
        f=mesh.Frame(x,y,z,p.get('angle',0),'Props')
        s=p.get('scale',1.)
        if k=='fern':fern(f,rng,s)
        elif k=='stone':ring(f,rng,s*rng.uniform(1.06,1.61))
        elif k=='leaflamp':
            lantern(f)
            lights.append([*f.at(.83,0,2.14)])
        elif k in ('mushroom','glowshroom','glow'):
            for j in range(6):
                a=2.4*j
                r=.191*j*s
                h=rng.uniform(.15,.39)*s*(1.86 if k=='glowshroom' else 1.)
                u,v=x+r*cos(a),y+r*sin(a)
                q=mesh.Frame(u,v,topo.ground(u,v),a,'Props')
                q.rod((0,0,-.061),(.08*h,0,h),h*.141,'eed9ae',h*.079,n=5)
                lit=k!='mushroom'
                head=q.sub(.08*h,0,h,key='ElderGlow' if lit else 'Props')
                head.ball(0,0,.019,h*.42,rng.choice(['79f7df','aafabb','bff7ed'] if lit else ['a05f43','b97a42']),.95,.62,8)
        elif k=='hedge':
            for j in range(8):
                q=f.sub(rng.uniform(-1.42,1.42)*s,rng.uniform(-.44,.44),.47*s,key='ElfFern')
                q.ball(0,0,0,s*.58,rng.choice(['488443','6f9d39','719c4c']))
        elif sundries(f,k,s,rng,avoid):pass
        elif not(reg_misc.fixture(p,f) or reg_props.fixture(p,f) or things.fixture(p,f)):
            holds[k]+=1
            continue
        counts[k]+=1
    return dict(lamps=lights,outside=counts,waiting=holds,stones=path_details())

def undergrowth():
    from scipy.ndimage import distance_transform_edt
    import elf_pool, streets
    # Grass is grown in patches, also marking the untrodden edges of the paths.
    rng=np.random.default_rng(227)
    a,b,c,d=topo.bounds
    road=sh.union_all([g for _,g in topo.paves])
    bare=sh.union_all([road.buffer(.42),sh.Point(2970,3870).buffer(54.5),topo.wet.buffer(.57)]
                      +[g.buffer(.5) for h,g in elf_pool.stages()[0]]
                      +[g.buffer(.42) for _,g in geo('房子')])
    sh.prepare(bare)
    dist=distance_transform_edt(topo._mask([(road,1)])==0)
    x=rng.uniform(a,c,240000)
    y=rng.uniform(b,d,len(x))
    s=dist[(y-b).astype(int),(x-a).astype(int)]
    green=.39+.23*np.sin(x*.44+y*.22)+.22*np.cos(x*.18-y*.4)+.24*np.cos(y*.21)
    pick=(rng.random(len(x))<(green-.29)*.66+.73*np.exp(-s*.26))
    x,y=x[pick],y[pick]
    xx=np.repeat(x,4)+rng.normal(0,.42,len(x)*4)
    yy=np.repeat(y,4)+rng.normal(0,.42,len(x)*4)
    keep=(xx>a)&(xx<c)&(yy>b)&(yy<d)&~sh.contains_xy(bare,xx,yy)
    x,y=xx[keep],yy[keep]
    h=topo.ground(x,y)-.022
    w=rng.uniform(.1,.44,len(h))*(.81+.26*np.sin(.62*x+.37*y))
    color=np.stack([112+26*np.sin(y*.58),161+17*np.sin(x*.78),71+11*np.cos(x*.23)],axis=1)
    root=np.stack([x,y,h],axis=1)
    rise=root.copy()
    rise[:,2]+=w
    off=np.array([.08,0,0])
    streets._geometry('GrassSeed',np.stack([root-off,root+off,rise],axis=1),color)
    return len(w)

def sundries(f,k,s,rng,avoid):
    import reg_yards
    if k=='flowerbed':
        reg_yards._flowerbed(f,s,rng)
    elif k=='linen':
        reg_yards._wash(f,'cloth_w',.563*s,topo.z,rng,avoid,[])
    elif k=='signpost':
        f.rod((0,0,-.26),(.09,.08,1.87),.102,'65402f',.076)
        for i in range(2):
            q=f.sub(.08,0,1.57-.36*i,.14+i*2.86)
            q.b(.32,0,0,.99,.074,.21,'976e48')
            q.tri((.76,-.04,-.13),(1.,-.04,0),(.76,-.04,.13),'976e48')
    elif k=='loom':
        for x in (-.7,.7):
            f.rod((x,-.2,-.14),(x,.3,1.42),.065,'73553c')
            f.rod((x,.3,-.14),(x,.1,.86),.058,'745237')
        for t in (.1,.57,1.39):
            y=t*.32-.18
            f.rod((-.82,y,t),(.82,y,t),.067,'94704a')
        for i in range(27):
            x=i*.042-.54
            f.rod((x,-.15,.1),(x,.261,1.39),.012,'ead5a6',n=4)
        for i in range(46):
            z=.14+i*.015
            f.rod((-.57,z*.32-.208,z),(.57,z*.32-.208,z),.013,('60a293','c4c974','ead7a5')[i//6%3],n=4)
    elif k in ('st_fish','st_junk'):
        f.rod((0,0,-.16),(0,0,.73),.68,'70513a',.55,n=12)
        f.rod((0,0,.73),(0,0,.757),.546,'c79456',n=12)
        for i in range(4):
            q=f.sub(-.3+.197*i,.08*sin(i),.814,.12*sin(i*3))
            if k=='st_fish':
                q.ball(0,0,0,.077,'83adb2',2.49,1,8)
                q.tri((0,.12,0),(-.068,.25,.01),(.068,.25,.012),'4f7379')
                q.ball(.028,-.12,.05,.016,'414840')
            else:
                q.rod((0,0,-.063),(0,0,.18*i+.04),.074,'966c45',.057)
    else:return False
    return True
