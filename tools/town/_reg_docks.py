"""Cherry drifts on the spring river and the stone waterfront of Lamp River."""
from math import atan2,ceil,cos,dist,pi,sin,tau
from random import Random

import numpy as np
import shapely as sh
from mesh import Frame,shade


def _wash_steps(topo):
    # A short abandoned stair at the toe of the slope. Local +Y points inland.
    f=Frame(21297,12558.43,float(topo.water(21297,12557)),.319,'Stone')
    rng=Random(93)
    for j in range(8):
        h=.158*j-.16
        y=.593*j+.20
        w=2.29+.088*sin(j*1.43)
        split=rng.uniform(-.358,.381)
        for l,r in [(-w/2,split),(split,w/2)]:
            c=rng.choice(('a9a599','bcb7aa','b3ac9d') if j>3 else ('8e9a8b','78897f'))
            f.b((l+r)/2,y,h/2-.517,r-l-.009,.588,h+1.034,c,True)
            f.b((l+r)/2,y-.287,h-.037,r-l-.011,.048,.061,shade(c,1.082))
        # Broken patches of moss, thicker at the damp edges of the steps.
        if j<2:
            continue
        for side in (-1,1):
            for _ in range(rng.randrange(3,7)):
                x=side*(w/2-.093-rng.random()**2*.719)
                v=y+rng.uniform(-.14,.117)
                c=rng.choice(('899c57','748c52','b0bc6b','667f51'))
                f.rod((x,v,h-.006),(x,v,h+rng.uniform(.009,.032)),.083,c,.063,6)
    return [f.x,f.y,f.h]


def cherry(topo):
    river=next(g for p,g in topo._rows('水面') if p['kind']=='river')
    # Resample both banks. Loose strings carried by the main current alternate
    # with eddies of petals near the shaded walk on the south bank.
    xx=np.arange(20856.,21709.,.55)
    cuts=sh.intersection(river,sh.linestrings(np.stack((np.column_stack((xx,xx*0+12500)),
                                                      np.column_stack((xx,xx*0+12700))),axis=1)))
    bounds=sh.bounds(cuts)
    centre=(bounds[:,1]+bounds[:,3])*.5
    rng=Random(3546)
    petals=[]
    for x in np.arange(20865.,21700.,2.4):
        y=np.interp(x,xx,centre)
        bank=sin(x*.104)+.96*cos(x*.049)
        scale=1.23 if 21068<x<21508 else .39
        n=int(scale*rng.uniform(8,34))
        if rng.random()<.176:
            bank=rng.choice((-1,1))*2.78
            n+=int(scale*26)
        for _ in range(n):
            d=rng.gauss(0,2.04)
            X=x+d
            shift=np.interp(X,xx,centre)-y
            v=rng.gauss(0,.418 if rng.random()<.73 else 1.86)
            Y=y+shift+bank+v+.275*sin(d*.983+x*.112)
            petals.append((X,Y))
    x,y=np.array(petals).T
    h=topo.water(x,y)
    valid=sh.contains_xy(river.buffer(-.65),x,y)&(topo.z(x,y)<h-.148)
    count=0
    for a,b,z in zip(x[valid],y[valid],h[valid]):
        f=Frame(a,b,z+rng.uniform(.034,.049),rng.random()*tau,'Petal')
        bloom=rng.random()<.043
        for j in range(5 if bloom else 1):
            t=f.sub(0,0,0,j*tau/5) if bloom else f
            r=.035 if bloom else rng.uniform(.028,.057)
            s=r*.97 if bloom else 0
            c=rng.choice(('ffcfdb','ffbccd','ffe1e8','fff1ef','ffced9'))
            t.q((s-r,0,0),(s+.26*r,-r*.69,.002),(s+r,.09*r,.006),(s+.28*r,r*.62,.004),c)
            count+=1
    return dict(river_petals=count,washing_steps=_wash_steps(topo))


DARK='3b505e'
IVORY='f8eddb'
YELLOW='df9d48'
IRON='5f6a74'
GLASS='47697c'
PLANK='ab7954'
CARGO=('788b82','bf6950','45748c','d1a359','b5b7ac','ad5e47','738ea4')
LEAN=(23843.7,12817.)
TIED=(23845.6,12818.9)


def _box(f,x,y,h,l,w,d,c):
    f.b(x,y,h+d/2,l,w,d,c)
    for end in (-1,1):
        f.b(x+end*(l*.5-.096),y,h+d/2,.154,w+.068,d+.026,shade(c,.82))
        for j in (0,1,2,3):
            f.b(x+(j-1.5)*l*.173,y+end*w/2,h+d/2,.073,.045,d-.167,shade(c,1.134))


def freight(f,k,w,d):
    # Flat transom and squared bow on the lighters, higher sheer and a deep
    # red boot stripe just above the water on the long-distance freighter.
    big=k=='cargoship'
    free=4.27 if big else 1.55
    def ring(scale,z):
        profile=[(-.5,.767),(-.439,.987),(-.347,1),(.27,1),(.406,.813),(.472,.394),(.5,.049)]
        if not big:
            profile=[(-.5,.914),(-.416,1),(.38,1),(.479,.927),(.5,.787)]
        return [(w*u*(.72+.28*scale),side*d*.5*v*scale,
                 z*free+max(u-.293,0)**2*(18 if big else 4))
                for side in (-1,1) for u,v in (profile if side<0 else reversed(profile))]
    prev=ring(.74,-.6)
    for scale,z,c in ((.945,.134,'a45242'),(1,.855,DARK if big else '557770'),
                      (1,.947,IVORY if big else YELLOW),(.994,1,IRON)):
        edge=ring(scale,z)
        for j in range(len(edge)):
            f.q(prev[j-1],prev[j],edge[j],edge[j-1],c)
        prev=edge
    for i in range(len(edge)//2-1):
        f.q(edge[i],edge[i+1],edge[-2-i],edge[-1-i],'9e9483')
    deck=f.sub(0,0,free)
    rng=Random(int(f.x))
    if not big:
        for side in (-1,1):
            deck.b(-.04*w,side*.417*d,.34,.784*w,.184,.682,DARK)
        if f.y>12810:
            for i in range(4):
                for side in (-1,1):
                    _box(deck,(i-1.6)*5.87,side*1.178,0,5.74,2.2,2.14,rng.choice(CARGO))
        else:
            for i in range(7):
                deck.b((i-3.35)*3.53,0,.313,3.44,d*.812,.6,'a8b2ab')
                deck.b((i-3.35)*3.53,0,.64,3.47,d*.819,.074,IVORY)
        return free
    # The irregular stepped load leaves the bridge sightlines and deck ends open.
    for i in range(8):
        for j in range(-2,3):
            for tier in range(rng.randint(1,2 if i in (0,7) else 3)):
                _box(deck,(i-3.12)*6.17,j*2.463,tier*2.381,6.,2.325,2.35,rng.choice(CARGO))
    cab=deck.sub(-w*.357,0)
    cab.b(0,0,4.14,10.86,10.76,8.28,IVORY)
    for side in (-1,1):
        for j in range(3):
            for i in range(5):
                cab.b((i-2)*1.832,side*5.394,2.521+2.103*j,.873,.089,.861,GLASS)
            cab.b(0,side*5.388,1.693+2.103*j,11.24,.68,.193,'aac0ba')
    cab.b(1.23,0,8.463,8.121,14.3,.411,IVORY)
    cab.b(1.23,0,9.584,6.897,12.752,1.838,GLASS)
    cab.b(1.23,0,10.67,7.852,13.81,.383,IVORY)
    for j in range(9):
        cab.b(4.683,(j-4)*1.527,9.571,.167,.146,1.837,IVORY)
    cab.b(-4.1,0,9.638,2.53,5.148,5.527,'bb6041')
    cab.b(-4.1,0,12.593,2.619,5.262,.902,DARK)
    cab.rod((1,0,10.68),(1,0,16.532),.172,IVORY,.09,7)
    for i in range(2):
        cab.b(1,0,12.439+i*2.23,.173,5.64-2.1*i,.17,IVORY)
    return free


def ship_crane(f,s,floor):
    # Ship-to-shore trolley crane on rail bogies, with the boom over the water.
    h=22.18*s
    g=f.sub(0,0,key='Iron')
    red='c46147'
    for side in (-1,1):
        y=side*7.196*s
        for sign in (-1,1):
            x=sign*6.82*s
            z=floor(*g.at(x,y)[:2])-g.h
            g.b(x,y,z+.487,1.515,3.69,.99,DARK,True)
            g.rod((x,y,z+.576),(x*.53,y*.771,h),.73,red,n=4,solid=True)
            g.rod((x,y,z+2.463),(-x*.53,y*.771,h),.193,red,n=4)
            g.rod((x*.53,y*.771,h),(2.5*s,y*.44,h+11.87*s),.452,red,n=4)
        g.b(7.05*s,side*2.884*s,h,45.9*s,.96,1.166,red)
        for x in (-14,20,28):
            g.rod((2.5*s,y*.44,h+11.87*s),(x*s,side*2.884*s,h),.099,DARK,n=5)
    for x in (-6.82,6.82):
        g.rod((x*s,7.196*s,.764),(x*s,-7.196*s,.764),.396,red,n=4)
    for i in range(16):
        g.b((i*2.831-14.391)*s,0,h-.172,.295,6.778*s,.492,red)
    g.b(-11.8*s,0,h+1.561,6.869,6.093,2.387,IVORY)
    g.b(-11.8*s,0,h+2.89,6.997,6.23,.354,IRON)
    x=20.7*s
    g.b(x,0,h+.832,4.443,6.29,1.168,YELLOW)
    g.b(x,2.763,h-1.46,2.566,1.896,2.513,IVORY)
    g.b(x,2.763,h-1.239,2.618,1.965,1.323,GLASS)
    for a in (-1,1):
        for b in (-1,1):
            g.rod((x+a,2*b,h+.461),(x+a,2*b,h-4.95),.063,DARK,n=5)
    g.b(x,0,h-5.042,2.499,6.288,.444,YELLOW)


def mooring_post(f,lean):
    x=.372 if lean else 0
    f.rod((0,0,-.347),(x,.103*x,.774),.183,'835a43',.166,9,True)
    f.rod((x,.103*x,.768),(x,.103*x,.791),.158,'c59460',n=9)
    f.rod((x*.694,.07*x,.51),(x*.819,.08*x,.593),.183,IRON,n=9)
    if not lean:
        for i in range(3):
            f.rod((0,0,.182+.066*i),(0,0,.246+.066*i),.216,'dcc294',n=10)


def ferry_stairs(f,s):
    # The point marks the centre between the two arms, two metres off the pier.
    g=Frame(f.x,f.y,1.55,f.a,'Stone')
    for j in range(11):
        h=-.169*(j+1)
        for side in (-1,1):
            c=('a6a59c','bcb9af','b3aea5')[j%3] if j<8 else '7a8986'
            g.b((j-5)*.365,side*1.275*s,h/2-1.15,.364,2.55*s-.01,2.3+h,c,True)
            g.b((j-5)*.365+.147,side*1.275*s,h-.024,.094,2.55*s-.018,.065,shade(c,1.128))


def _edge(topo):
    # Traverse so the water lies to the left. Mitre both corners of each
    # coping slab and sample the pavement outside the carved bank.
    g=next(g for p,g in topo.plots if p['kind']=='canalw')
    ring=sh.orient_polygons(g.simplify(.082)).exterior.segmentize(2.24)
    xy=sh.get_coordinates(ring)[:-1]
    delta=np.roll(xy,-1,axis=0)-xy
    normal=delta[:,::-1]*[-1,1]/np.linalg.norm(delta,axis=1)[:,None]
    normals=normal+np.roll(normal,1,axis=0)
    normals/=np.maximum(.66,(normals*normal).sum(axis=1))[:,None]
    bank=xy-1.18*normals
    side=xy+1.94*normals
    heights=np.maximum(.13,topo.z(*bank.T)+.041)
    # Both lips of the entrance to the dock are paved to the same height.
    throat=(xy[:,0]>23994)&(xy[:,0]<24014)&(xy[:,1]>12911)&(xy[:,1]<12924)
    heights[throat]=1.56
    return xy,bank,side,heights


def wall_surface(topo):
    xy,bank,side,h=_edge(topo)
    strip=sh.polygons(np.stack([side,np.roll(side,-1,axis=0),np.roll(bank,-1,axis=0),bank],axis=1))
    tree=sh.STRtree(strip)
    def get(x,y):
        p=sh.Point(x,y)
        for i in tree.query(p,predicate='intersects'):
            j=(i+1)%len(h)
            v=xy[j]-xy[i]
            t=np.clip(((x,y)-xy[i])@v/(v@v),0,1)
            return float(h[i]*(1-t)+h[j]*t)
        return -1000.
    return get


def _ashlar(f,a,b,c,d,ha,hb,rng):
    # a,b at the water, c,d at the road. The pale ashlar courses alternate
    # half-block joints over a recessed grey mortar face.
    def pt(u,v,out=0):
        n=((a-c)*(1-u)+(b-d)*u)/3.12
        return (*(a+(b-a)*u+n*out),-.88+(ha+.88+(hb-ha)*u)*v)
    f.q(pt(0,0),pt(0,1),pt(1,1),pt(1,0),'7d7c80',True)
    f.q((*c,ha),(*d,hb),pt(1,1),pt(0,1),'beb6aa',True)
    f.q((*c,ha-.614),(*d,hb-.614),(*d,hb),(*c,ha),'908e8e')
    nrows=max(2,round((ha+hb+1.76)/1.03))
    length=dist(a,b)
    tone=rng.choice(('d4cabe','d9d2c6','cbc5be'))
    f.q(pt(0,1,.346),pt(0,1),pt(1,1),pt(1,1,.346),tone,True)
    f.q(pt(0,1-1/nrows,.318),pt(0,1,.318),pt(1,1,.318),pt(1,1-1/nrows,.318),'837d7c')
    for i in range(nrows):
        y,z=(i+.035)/nrows,(i+.964)/nrows
        edge=i==nrows-1
        joints=[0.,.5,1.] if i%2 and length>1.355 and not edge else [0.,1.]
        for start,end in zip(joints,joints[1:]):
            l=start+min(.019,.021/length)
            r=end-min(.019,.021/length)
            k=.346 if edge else .029
            c0=tone if edge else rng.choice(('a79e98','aaa4a2','b0aaa7','b3aea8','a5a2a0'))
            if not edge and i<2:
                c0='748985' if i==0 else '85908c'
            f.q(pt(l,y,k),pt(l,z,k),pt(r,z,k),pt(r,y,k),c0)
    f.q(pt(0,1-1/nrows,.346),pt(1,1-1/nrows,.346),
        pt(1,1-1/nrows),pt(0,1-1/nrows),IRON)


def _landing(f):
    # A flight running *along* the quay so the centre of the channel stays open.
    n=ceil((f.h-.28)/.175)
    run=.334
    f.b(-.643,.747,-.226,1.288,1.74,.448,'c7bfb1',True)
    for j in range(n):
        x=run*(j+.5)
        z=(.28-f.h)*(j+1)/n
        for sign in (-1,1):
            f.b(x,.777+sign*.406,z-.225,run-.003,.806,.45,
                'bab0a2' if (j+sign)%3 else 'aca398',True)
        f.b(x,1.489,z-.012,run,.198,.433,'d3c9b8')
        if j%5==0 or j==n-1:
            f.rod((x,1.481,z+.144),(x,1.481,z+1.107),.047,DARK,n=6)
            if j:
                f.rod(prev,(x,1.481,z+1.054),.055,DARK,n=6)
            prev=x,1.481,z+1.054
    f.b(run*n+.881,.691,.1-f.h,1.795,1.843,.351,'aaa69e',True)
    for x in [.09,run*n+.18,run*n+1.39]:
        f.rod((x,1.235,-1.351-f.h),(x,1.235,max(-.116,.61-f.h) if x<1 else .611-f.h),.122,PLANK,n=7)
    for b in (.143,1.38):
        f.rod((0,b,-.221),(run*n,b,-f.h-.134),.176,IRON,n=4)
    return [round(float(t),2) for t in (f.x,f.y,f.h)]+[n]


def _walls(topo):
    xy,bank,side,h=_edge(topo)
    f=Frame(key='Stone')
    rng=Random(3742)
    length=0
    for i in range(len(h)):
        j=(i+1)%len(h)
        x,y=(xy[i]+xy[j])/2
        if x<=23274.06 or y<12811.:
            continue
        if 24016.75<x<24061.05 and abs(.153*(x-24038.95)+.988*(y-12927.85))<.58:
            continue
        if dist(side[i],side[j])<.04:
            continue
        _ashlar(f,side[i],side[j],bank[i],bank[j],h[i],h[j],rng)
        length+=dist(side[i],side[j])
    stairs=[]
    for u,v in [(23416,13189),(23536,13151),(23629,13148),(23761,13089),(23831,13090)]:
        i=np.argmin(np.sum((xy-[u,v])**2,axis=1))
        a=side[i]
        b=side[(i+1)%len(h)]
        angle=atan2(b[1]-a[1],b[0]-a[0])
        stairs.append(_landing(Frame(*a,h[i],angle,'Stone').sub(0,.191)))
    return round(length,2),stairs


def _chip(f,x,y,w,d,h,side):
    # Cut through both tread and riser. Each stone is one solid pentagon.
    a=x-side*w/2
    b=x+side*w/2
    pts=[(a,y),(b-side*.342,y),(b,y+.288),(b,y+d),(a,y+d)]
    if side<0:
        pts.reverse()
    for i in range(1,4):
        f.tri((*pts[0],h),(*pts[i],h),(*pts[i+1],h),'a1a6a0',True)
    for i,p in enumerate(pts):
        q=pts[i-1]
        f.q((*q,h),(*q,h-2.8),(*p,h-2.8),(*p,h),
            'c3bcad' if p[0]!=q[0] and p[1]!=q[1] else '808985',True)


def _basin():
    f=Frame(24038.95,12927.85,0,-.153,'Stone')
    rng=Random(3248)
    colors=('bbb6b1','c7bdb3','c2bab2','d4cabe','c2bfba')
    # The two lowest 1.6 m shelves are submerged at spring tide. The five
    # nested 3 m survey terraces have sitting-height courses and stair aisles.
    for j in range(2):
        y=-3.2+1.6*j
        h=-.283+j*.21
        for i in range(22):
            x=2*i-21
            if (i,j) in ((16,0),(15,1)):
                _chip(f,x,y,1.986,1.59,h,1 if j==0 else -1)
            else:
                f.b(x,y+.8,h-1.4,1.986,1.59,2.8,rng.choice(('87968f','8e9d97','a1a59c')),True)
    for terrace in range(5):
        for j in range(3):
            index=3*terrace+j
            y=index
            h=.45*(index+1)-.051
            for i in range(19):
                x=(i-9)*2
                c=rng.choice(colors)
                f.b(x,y+.5,h-1.21,1.991,.996,2.42,c,True)
                f.b(x,y+.053,h-.079,1.988,.147,.158,shade(c,1.073))
            for side in (-1,1):
                for i in range(3):
                    z=h-.15*(2-i)
                    f.b(20.51*side,y+(i+.5)/3,z-1.21,3.,.332,2.42,rng.choice(colors),True)
                f.b(22.106*side,y+.5,h-.746,.204,1.,1.861,'a19f9d',True)
                f.b(22.106*side,y+.5,h+.197,.276,.991,.107,'d5cabc')
    return [f.x,f.y,7]


def lamp_harbour(topo):
    walls,stairs=_walls(topo)
    return dict(embankment_m=walls,canal_stairs=stairs,basin_terraces=_basin(),
                chipped_treads=2,leaning_post=LEAN,tied_to=TIED,ferry_stairs=11)


def school_deck(f,s,floor):
    # The old ship in the playground has a flight of steps through a cut
    # in the gunwale and a child's captain's station amidships.
    w=23.8*s
    runs=[floor(*f.at(side*w*.46,0)[:2])-f.h for side in (-1,1)]
    def at(x):
        return 2.05+sum(runs)*.5+(runs[1]-runs[0])*x/(.92*w)
    g=f.sub(0,0,key='Timber')
    for i in range(30):
        x=(i-15)*.327
        for side in (-1,1):
            y=side*1.594
            g.q((x,0,at(x)),(x+.324,0,at(x+.324)),
                (x+.324,y,at(x+.324)),(x,y,at(x)),PLANK if i%3 else 'c29169',True)
    u=g.sub(1.62,0,at(1.62))
    u.b(0,0,.476,.276,.193,.958,'644636')
    u.rod((-.24,0,.844),(.13,0,.844),.089,YELLOW,n=8)
    def rim(j,r):
        return -.218,r*cos(j*pi/8),.844+r*sin(j*pi/8)
    for j in range(16):
        u.rod(rim(j,.29),rim(j+1,.29),.041,'82563e',n=6)
        if not j%2:
            u.rod(rim(j,0),rim(j,.389),.028,YELLOW,n=5)
    for j in range(15):
        x=-.55
        y=-6.188+.32*j
        h=at(x)*min(1,(j+1)/12)
        g.b(x,y,h-.106,1.127,.319,.212,'bc966c',True)
    for x in (-1.049,-.051):
        g.rod((x,-6.335,-.1),(x,-2.598,at(x)-.122),.119,PLANK,n=4)
        g.rod((x,-2.598,at(x)-.122),(x,-1.579,at(x)-.122),.119,PLANK,n=4)
        for y,h in ((-6.188,.172),(-2.668,at(x))):
            g.rod((x,y,h-.212),(x,y,h+.834),.044,PLANK,n=6)
        g.rod((x,-6.188,1.006),(x,-2.668,at(x)+.834),.054,'8b6041',n=6)


def repair_seams():
    # Paint left by successive hulls collects in the joints at the repair berth.
    g=Frame(23480.1,12847.3,1.569,-.408,'Stone')
    rng=Random(433)
    for j in range(6):
        x=-17.7+j*6.96
        for i in range(12):
            y=-4.23+i*.667
            c=rng.choice(('c66b56','367782','649282','e5ad50','e8d8b8'))
            g.q((x-.041,y,0),(x+.032,y+.12,0),(x+.086,y+.67,0),(x-.017,y+.643,0),c)
