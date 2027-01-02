"""Seaside town: fishing piers, tidal terraces, family boats and net drying grounds."""
from collections import Counter
from functools import lru_cache
from math import atan2, ceil, cos, dist, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import json

import numpy as np
import shapely as sh
from shapely.geometry import Point, LineString, Polygon
from mesh import Frame, shade
from streets import _triangles, _geometry

IDS={13470,13471,13472,13473}
BOATS={'boat','trawler','ferryboat_s','dinghy','rowboat','coaster'}
KINDS=BOATS|set('boat_dry buoy bollard ladder netrack net ropecoil fishbox lifering drift crane hoist fishtable handcart fishscale rack2 icebox stall climb'.split())
BLUE, GREEN, RED, GOLD, WHITE='2f6f86','3f7a5e','a5452f','d9a03c','e8e0cc'
DARK, CEDAR, OAK, TWINE, ICE='304451','784c38','b87e4e','c8a778','cae9ed'
DECK=1.60
LANDING=3.373


def _landing(k,g):
    return k=='quay' and 6316<g.bounds[0]<6318


def _read(D,name):
    return json.loads((Path(D)/'地图'/name).read_bytes())


@lru_cache(maxsize=2)
def _plots(D):
    out=[]
    for f in _read(D,'地块.geojson')['features']:
        k=f['properties']['kind']
        if k in ('pier','quay','boardwalk','mole','step'):
            g=sh.geometry.shape(f['geometry']).buffer(0).simplify(.039)
            if not g.is_empty:
                out.append((k,g))
    return out


def surface(D,topo):
    """Deck datum for lamps, benches and other shared assets on the waterfront."""
    rows=[(k,g.buffer(.245)) for k,g in _plots(D) if k!='step']
    tree=sh.STRtree([g for k,g in rows])
    def z(x,y):
        h=topo.z(x,y)
        for i in sorted(tree.query(Point(x,y),predicate='intersects')):
            k=rows[i][0]
            if k=='pier':
                return max(DECK,h+.027)
            if k=='boardwalk':
                return max(2.393,h+.027)
            if k=='mole':
                return max(2.09,h+.033)
            if _landing(k,rows[i][1]):
                return max(LANDING,h+.056)
            return max(DECK,h+.056)
        return h
    return z


def canopy(p,g,levels,z):
    k=p['id']
    if k not in IDS:
        return False
    a=p['parts'][0]
    base,_,h,_,peak=levels[k][-5:]
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    w,d=a['w']/2,a['d']/2
    color=a['color']
    for s in (-1,1):
        f.b(0,s*(d-.183),h-.096,2*w,.208,.194,CEDAR)
        for t in (-1,1):
            u,v=t*(w-.197),s*(d-.183)
            f.b(u,v,h/2,.186,.186,h,OAK,True)
            f.b(u,v,.188,.217,.217,.376,DARK)
            f.rod((u,v,h-.806),(u-.962*t,v,h-.134),.095,CEDAR,n=5)
            f.rod((u,v,h-.794),(u,v-.712*s,h-.151),.081,CEDAR,n=5)
            f.b(u,v,h-.446,.202,.202,.122,WHITE)
        f.b(s*(w-.197),0,h-.126,.196,2*d,.184,CEDAR)
    f.sub(0,0,key='PorchLight').b(0,0,h-.219,.73,.273,.142,'ffdf88')
    roof=f.sub(0,0,key='Roofs')
    r=w*.427 if a['roof']=='hip' else w+.13
    top=peak-base-.076
    n=ceil(hypot(d,top-h)/.294)
    for s in (-1,1):
        t=roof.sub(0,0,0,0 if s==1 else pi)
        for i in range(n):
            def edge(j,side):
                b=j/n
                return side*((w+.204)*(1-b)+r*b),(d+.24)*(1-b),h+(top-h)*b
            t.q(edge(i,1),edge(i,-1),edge(i+1,-1),edge(i+1,1),shade(color,1-.067*(i%2)))
        if a['roof']=='hip':
            t.tri((w+.204,-d-.24,h),(w+.204,d+.24,h),(r,0,top),shade(color,.91))
        for side in (-1,1):
            t.rod((w+.204,side*(d+.24),h),(r,0,top),.076,shade(color,1.126),n=7)
    roof.rod((-r,0,top),(r,0,top),.076,shade(color,1.082),n=8)
    return True


def _walk(g,k,z,top,c,spacing):
    """Subdivide the surveyed curve before lifting shoreward stones onto the slope."""
    a=_triangles(g,spacing)
    if not len(a):
        return
    u,v=a.reshape(-1,2).T
    h=np.maximum(top,z(u,v)+(.056 if k=='quay' else .033))
    _geometry('Stone',np.dstack((a,h.reshape(-1,3))),c,True)


def _boards(g,angle,c,stage,topo,rng):
    # Each board is cut at both boundaries of the survey. Crosspieces of the
    # dog-leg and fish stalls remain part of the same load-bearing deck.
    from shapely.affinity import rotate
    rot=rotate(g,-angle,origin=(0,0),use_radians=True)
    x0,y0,x1,y1=rot.bounds
    n=ceil((x1-x0)/.252)
    t=Frame(a=angle,key='Timber')
    t.flat(rot,stage-.032,CEDAR,True)
    for j in range(n):
        x=x0+(x1-x0)*(j+.5)/n
        cut=LineString([(x,y0-.01),(x,y1+.01)]).intersection(rot)
        w=(x1-x0)/n
        for part in sh.get_parts(cut):
            if part.length<.06:
                continue
            a,b=part.bounds[1::2]
            shade1=shade(c,rng.uniform(.924,1.062))
            t.b(x,(a+b)*.5,stage-.053,w-.009,b-a,.106,shade1)
    for section in sh.get_parts(g):
        edge=section.exterior
        for i in range(ceil(edge.length/4.05)):
            p=edge.interpolate((i+.5)/ceil(edge.length/4.05),normalized=True)
            h=topo.z(p.x,p.y)
            if h>=stage-.16:
                continue
            post=Frame(p.x,p.y,stage,0,'Timber')
            post.rod((0,0,h-stage-.336),(0,0,-.166),.17,'574837',.157,8,True)
            post.rod((0,0,-.333),(0,0,.056),.186,CEDAR,.172,8)
            post.rod((0,0,-.054),(0,0,-.003),.189,DARK,n=8)


def _edge(g,stage,topo,wood=False,mole=False):
    rng=Random(23)
    for part in sh.get_parts(g):
        ring=list(part.exterior.segmentize(2.74).coords)
        for (x,y),(u,v) in zip(ring,ring[1:]):
            d=hypot(x-u,y-v)
            if d<.027:
                continue
            f=Frame(x,y,stage,atan2(v-y,u-x),'Timber' if wood else 'Stone')
            if wood:
                f.b(d*.5,0,-.209,d+.017,.153,.343,CEDAR)
                continue
            h1,h2=topo.z(x,y),topo.z(u,v)
            a,b=max(.0,h1+.05-stage),max(.0,h2+.05-stage)
            for lo,hi,tone in ((min(h1,h2,-.14)-stage-.464,.155-stage,'536e62'),
                               (.155-stage,-.189,'867f74')):
                if hi>lo:
                    f.b(d*.5,0,(lo+hi)*.5,d,.124,hi-lo,tone)
            f.q((0,0,-.222),(d,0,-.222),(d,0,b),(0,0,a),'afa18a')
            f.rod((0,0,a-.086),(d,0,b-.086),.103,'c5b8a0',n=5)
            if mole and d>1:
                for i in range(3):
                    t=rng.uniform(.36,.932)
                    f.ball((i+.5)*d/3,.139,.216-stage,t,rng.choice(('827971','777a78','b3a387')),1.194,1.12,6)


def _docks(D,topo):
    rng=Random(114)
    counts=Counter()
    for k,g in _plots(D):
        j=counts[k]
        counts[k]+=1
        deck=k in ('pier','boardwalk')
        timber=deck and (j!=3 or k=='boardwalk')
        c='a79d8d'
        stage=LANDING if _landing(k,g) else DECK
        if k=='mole':
            stage=2.09
        if k=='step':
            stage=LANDING-.429*j
            c='a59c89' if j<5 else '788b79' if j<7 else '5c7668'
        if k=='boardwalk':
            stage=2.393
        if timber:
            a=.84 if k=='boardwalk' else (1.681,2.097,2.587,2.367,.174)[j]
            tone='ad8158' if k=='boardwalk' else ('b5865b','928575','815b44','a98a66','a67c53')[j]
            _boards(g,a,tone,stage,topo,rng)
        else:
            _walk(g,k,topo.z,stage,c,.861 if k in ('step','quay') else 2.16)
            if k=='pier':
                # The cart lane bends with the solid freight pier.
                for a,b in [((6770.3,11641.5),(6741.6,11669.6)),((6741.6,11669.6),(6725.1,11653.4))]:
                    lane=Frame(*a,stage+.021,atan2(b[1]-a[1],b[0]-a[0]),'Paint')
                    for s in (-1,1):
                        lane.b(dist(a,b)/2,s*1.034,0,dist(a,b),.13,.016,'dea741')
        _edge(g,stage,topo,timber,k=='mole')
    return dict(counts)


def _coil(f,x,y,h,s):
    g=f.sub(x,y,h,key='Timber')
    def pt(j):
        a=j*tau/14
        r=(.145+.0069*j)*s
        return r*cos(a),r*.79*sin(a),.039*s
    for j in range(42):
        g.rod(pt(j),pt(j+1),.041*s,TWINE,n=5)


def _float(g,x,y,h,r,c):
    g.ball(x,y,h,r,c,1,.969,8)
    g.rod((x,y,h-.137*r),(x,y,h+.137*r),r*1.014,WHITE,n=8)


def _peeling_paint(f,lower,upper):
    """Small curls catch the light along the exposed edges of three older coats."""
    for side in (-1,1):
        for j in (1,2,3,4,6):
            a=j if side<0 else 16-j
            b=a+1
            def point(u,v,off):
                # Follow the actual facet split of the hull, including at the bow.
                if side>0:
                    u=1-u
                corner=lower[b] if u>v else upper[a]
                p=[x*(1-max(u,v))+y*abs(u-v)+z*min(u,v)
                   for x,y,z in zip(lower[a],corner,upper[b])]
                return p[0],p[1]+side*off,p[2]
            # Narrow scrapes follow the planks. A few spots expose the primer;
            # avoid a row of similar, concentric badges on every panel.
            rng=Random(7304+17*j+side)
            for scar in range(2 if j in (3,6) else 4):
                cx=rng.uniform(.17,.77)
                cy=rng.uniform(.13,.85)
                rx=min(cx,.999-cx,rng.uniform(.052,.256))
                ry=min(cy,.996-cy,rng.uniform(.023,.101))
                if j==2 and not scar:cx,cy,rx,ry=.43,.31,.4,.225
                jagged=[(.98*cos(t*tau/19),sin(t*tau/19)*rng.uniform(.45,1.07)) for t in range(19)]
                for idx in range(3 if j==2 and not scar else 1+int(rng.random()<.28)):
                    tone=('bb7250','cdac76','90b59e')[idx]
                    lift=.005+idx*.004
                    loop=[point(cx+x*rx,cy+y*ry,lift) for x,y in jagged]
                    mid=point(cx,cy,lift)
                    for i,p in enumerate(loop):f.tri(mid,loop[i-1],p,tone)
                    if not idx and rx>.15:
                        lip=point(cx-.33*rx,cy+.42*ry,.036)
                        f.tri(loop[6],loop[7],lip,'dfc196')
                        f.tri(loop[7],loop[8],lip,BLUE)
                    cx-=.19*rx
                    rx*=.52
                    ry*=.54


def _boat(f,k,length,width,c,roll=0,slope=0,up=False,repair=False):
    """Plank-built hull, laid over on its bilge on shore, or keel-up for play."""
    small=k in ('rowboat','dinghy')
    free=.684 if small else min(length*.093,2.525)
    keel=free*.453
    rail=WHITE if c!=WHITE else BLUE
    def transform(x,y,h):
        return (x,cos(roll)*y-sin(roll)*h,sin(roll)*y+cos(roll)*h+slope*x)
    def half(j):
        return (.689,.878,.983,1,.935,.793,.558,.279,.049)[j]
    # Width at the stern is retained for the transom. The bow narrows earlier.
    stations=(-.5,-.417,-.257,-.097,.074,.229,.356,.452,.5)
    def ring(scale,light,over):
        pts=[]
        for side in (-1,1):
            for j in (range(9) if side<0 else range(8,-1,-1)):
                u=stations[j]
                v=abs(u*2)**3
                h=light*free+over*free*v*(.268 if u>0 else .135)
                pts.append(transform(length*u*(.902+.098*scale),width*.5*side*scale*half(j),h))
        return pts
    h0=ring(.177,-.453,0)
    layers=[(.612,-.139,.33,'473f3c'),(.829,.116,.482,'3d5059'),
            (.928,.274,.65,rail),(1,.844,1,c),(.998,.959,1,rail),(1,1,1,CEDAR),
            (.921,.986,1,OAK),(.833,.283,.36,'92643f')]
    for sc,v,s,color in layers:
        h1=ring(sc,v,s)
        for i in range(18):
            f.q(h0[i-1],h0[i],h1[i],h1[i-1],color)
        if repair and color==c:
            _peeling_paint(f,h0,h1)
        h0=h1
    for pts,tone in ((ring(.177,-.453,0),CEDAR),(h0,'c0905c')):
        for i in range(8):
            f.q(pts[i],pts[i+1],pts[-2-i],pts[-1-i],tone)
    if up:
        f.rod(transform(-.421*length,0,-keel),transform(.428*length,0,-keel),.088,shade(c,.694),n=6)
        for u in (-.344,-.116,.117,.296):
            for s in (-1,1):
                f.rod(transform(u*length,0,-keel),transform(u*length,s*width*.271,-keel*.26),.033,CEDAR,n=5)
        return
    if small:
        for u in (-.263,.034,.263):
            y=width*(.407 if u<.2 else .333)
            f.rod(transform(length*u,-y,.619*free),transform(length*u,y,.619*free),.113,OAK,n=4)
        if k!='dinghy':
            f.rod(transform(-length*.328,width*.14,.651*free),transform(length*.282,width*.176,.787*free),.036,CEDAR,n=6)
            f.rod(transform(length*.237,width*.176,.787*free),transform(length*.393,width*.183,.801*free),.071,OAK,n=5)
        return
    # Coastal freight, ferry and fishing vessels have distinct superstructures.
    f.b(-.061*length,0,.762*free,.657*length,.688*width,.098,OAK)
    floor=.762*free+.049
    ferry=k=='ferryboat_s'
    cargo=k=='coaster'
    trawl=k=='trawler'
    cabin=f.sub(length*(-.317 if cargo else -.042 if ferry else .144),0,floor)
    w=length*(.144 if cargo else .54 if ferry else .25)
    d=width*(.678 if cargo else .633)
    h=2.38 if ferry or cargo else min(1.82,width*.496)
    cabin.b(0,0,h/2,w,d,h,WHITE)
    cabin.b(0,0,h*.288,w+.041,d+.046,.187,c)
    for s in (-1,1):
        for i in range(max(2,round(w/.997))):
            W=w/max(2,round(w/.997))
            cabin.b(W*(i+.5)-w/2,s*d/2,h*.68,W*.748,.065,h*.385,DARK)
        cabin.b(s*w/2,0,h*.686,.073,d*.768,h*.42,'365763')
        cabin.b(s*w/2,0,h*.686,.095,.081,h*.441,WHITE)
    cabin.b(0,0,h+.072,w+.423,d+.398,.184,c)
    cabin.b(0,0,h+.183,w+.301,d+.281,.062,WHITE)
    cabin.rod((-.26*w,0,h),(-.26*w,0,h+.779),.206,DARK,n=8)
    cabin.rod((-.26*w,0,h+.577),(-.26*w,0,h+.789),.228,RED,n=8)
    if ferry or cargo:
        cabin.b(0,0,h+.926,w*.584,d*.737,1.44,WHITE)
        cabin.b(0,0,h+1.358,w*.605,d*.764,.46,DARK)
        cabin.b(0,0,h+1.796,w*.686,d*.876,.205,c)
    if cargo:
        for i in range(5):
            for s in (-1,1):
                f.b(length*(i*.108-.131),s*1.306,floor+.849,3.947,2.417,1.698,
                    (RED,'58869a','d6ab64','49766b','bad1d7')[(i+s)%5])
    mast=length*(-.212 if trawl else -.267 if not cargo else .294)
    top=floor+(4.16 if length<10 else 6.269 if length<16 else 7.532)
    f.rod((mast,0,floor),(mast,0,top),.092,WHITE,.051,8)
    for side in (-1,1):
        f.rod((mast,0,top-.841),(mast,side*width*.423,top-.841),.063,CEDAR)
        f.rod((mast,side*width*.423,top-.841),(mast-.122*length,side*.31*width,free),.018,DARK,n=4)
        if not repair:
            for i in range(3):
                _float(f,-length*(.136+i*.087),side*width*.482,free*.676,min(.24,.052*width),GOLD if i==1 else RED)
    if trawl:
        for s in (-1,1):
            f.rod((-.368*length,s*.304*width,free),(-.456*length,s*.368*width,free+2.476),.102,BLUE)
            f.rod((mast,0,top-.242),(-.456*length,s*.368*width,free+2.476),.023,DARK)
        f.rod((-.456*length,-.368*width,free+2.476),(-.456*length,.368*width,free+2.476),.117,BLUE)
    elif not (cargo or repair):
        f.tri((mast,0,top-.681),(mast,0,top-.119),(mast+.948,.266,top-.367),RED)


def _repair_boat(z,anchor=None):
    # The chart marks the old boat approximately. Keep the brick path and
    # pier entrance clear, setting the keel level on three wooden cradles.
    x,y,angle=anchor or (6515.8,11451.5,-1.66)
    f=Frame(x,y,z(x,y)+1.216,angle,'Paint')
    _boat(f,'boat',10.8,3.3,BLUE,repair=True)
    for x in (-3.32,0,3.08):
        f.b(x,0,-.544,.321,3.574,.224,'95613e',True)
        for side in (-1,1):
            y=side*1.316
            base=z(*f.at(x,y)[:2])-f.h-.174
            f.b(x,y,(base-.59)*.5,.241,.264,-.59-base,CEDAR,True)
            f.rod((x,y,-.59),(x,side*(.85 if x else 1.09),-.044),.131,OAK,n=4)
    # Empty propeller flange. The six bolt holes and bare, keyed shaft face aft.
    for x1,x2,r,c in ((-4.79,-5.28,.127,DARK),(-5.28,-5.44,.214,'b17346'),
                      (-5.44,-5.47,.18,'d9af66'),(-5.47,-5.745,.059,'788a89')):
        f.rod((x1,0,-.264),(x2,0,-.264),r,c,n=12)
    f.b(-5.603,0,-.2,.184,.038,.028,DARK)
    for j in range(6):
        y=.129*cos(j*tau/6)
        h=-.264+.129*sin(j*tau/6)
        f.rod((-5.468,y,h),(-5.478,y,h),.029,DARK,n=6)
    return [f.x,f.y]


def _cut_net(f,z):
    # Diamond mesh is cut back right to the sand. Only the supporting posts
    # collide so that a person can pass through the gap under the top line.
    def base(x):
        return z(*f.at(x,0)[:2])-f.h
    def pt(i,j):
        x=(i-20)*.159
        t=j/15
        arch=1-(x/3.18)**2
        return (x,.114*sin(x*2.1)*t,
                2.964+.045*x-arch*.205-t*(2.404+.132*cos(4*x)+arch*.035))
    def cut(i,j):
        if j<3:
            return False
        center=20+round(.82*sin(j*.73))
        return abs(i-center)<(5 if j==3 else 7 if j<10 else 6)
    for x in (-3.18,3.18):
        f.rod((x,0,base(x)-.18),(x,0,3.17+.045*x),.094,CEDAR,.078,8,True)
        for j in range(4):
            h=2.893+.045*x+j*.042
            f.rod((x,0,h),(x,0,h+.032),.102,TWINE,n=8)
    for i in range(40):
        a,b=pt(i,0),pt(i+1,0)
        f.rod(a,b,.03,TWINE,n=6)
        if i%4==2:
            _float(f,*a,.096,(GOLD,WHITE,RED)[i%3])
    for j in range(15):
        for i in range(j%2,41,2):
            if cut(i,j):
                continue
            a=pt(i,j)
            for d in (-1,1):
                if not 0<=i+d<=40:
                    continue
                b=pt(i+d,j+1)
                if cut(i+d,j+1):
                    x,y,h=a
                    b=x+d*.042,y+.036,h-.081-.042*(i%3)
                    f.rod(a,b,.023,'b78856',n=4)
                    for sign in (-1,1):
                        f.rod(b,(b[0]+sign*.033,b[1],b[2]-.063),.009,TWINE,n=4)
                else:
                    f.rod(a,b,.013,'31545a' if d<0 else '40726b',n=3)
    _coil(f,2.72,0,base(2.72),1.07)


def _net(f,w,h,ground_z,rng,loose=False):
    # Thin strips keep the diamond net legible against sea and sand. Its lower
    # edge gathers more loosely than the weighted and tied upper rope.
    def above(x,y=0):
        return ground_z(*f.at(x,y)[:2])-f.h
    color=rng.choice(('456c6c','34727c','365865','566953'))
    tone=shade(color,1.28)
    rise=above(w/2)-above(-w/2)
    phase=rng.uniform(0,tau)
    def pt(u,v):
        x=w*(u-.5)
        if loose:
            return (x,(v-.5)*h,above(x,(v-.5)*h)+.047)
        sag=4*u*(1-u)
        return (x,.067*sin(phase+u*14)*v+.038*sag,h-.172-(h-.678)*v+
               x*rise/w-sag*(.093+.277*v)+.123*v*cos(12*u+phase))
    if not loose:
        for s in (-1,1):
            x=s*w/2
            f.rod((x,0,above(x)-.205),(x,0,h+s*rise/2),.081,CEDAR,.067,7,True)
            f.rod((x,0,h-.263+s*rise/2),(x,0,h-.179+s*rise/2),.092,TWINE,n=7)
        f.rod((-w/2-.097,0,h-.115-rise/2),(w/2+.097,0,h-.115+rise/2),.061,OAK,n=7)
    n,m=ceil(w/.16),ceil(h/.209)
    prev=[pt(i/n,0) for i in range(n+1)]
    for j in range(m+1):
        row=[pt(i/n,j/m) for i in range(n+1)]
        for i in range(n):
            a,b=row[i],row[i+1]
            def offset(p):
                x,y,z=p
                return (x,y+.018,z) if loose else (x,y,z+.018)
            f.q(a,b,offset(b),offset(a),color)
            if j==0:
                f.rod(a,b,.022,TWINE,n=5)
        if j:
            for a,b in zip(prev,row):
                f.q(a,b,(b[0]+.02,*b[1:]),(a[0]+.02,*a[1:]),tone)
        prev=row
    for i in range(5):
        x,y,z=pt((i+.5)/5,0)
        _float(f,x,y,z,.073,(WHITE,GOLD,RED)[i%3])
    if not loose:
        for i in range(3):
            x=w*.228+i*.225
            _float(f,x,.139,above(x,.139)+.107,.108,(GREEN,BLUE,WHITE)[i])


def _fixtures(f,k,s,topo,surface,rng):
    if k=='bollard':
        f.rod((0,0,-.153),(0,0,.396),.178,DARK,.146,9,True)
        f.rod((0,0,.34),(0,0,.453),.236,DARK,n=9)
        f.rod((0,0,.181),(0,0,.253),.182,GOLD,n=9)
    elif k=='ladder':
        marine=f.h-topo.z(f.x,f.y)>.41
        a,b=(-1.95,.782) if marine else (-.239,2.498*s)
        for sign in (-1,1):
            x=sign*.363*s
            f.rod((x,.334,a),(x,.334,b),.049,DARK if marine else CEDAR)
            if marine:
                f.rod((x,.334,b),(x,-.255,b),.045,DARK)
                f.rod((x,-.255,b),(x,-.255,-.055),.045,DARK)
        for i in range(1,9):
            h=a+(b-a)*i/9
            f.rod((-.364*s,.334,h),(.364*s,.334,h),.044,'648287' if marine else OAK)
    elif k=='lifering':
        f.b(0,0,.771,.124,.144,1.626,CEDAR)
        f.b(0,0,1.539,.58,.175,.096,WHITE)
        def pt(i):
            return .352*cos(i*pi/12),.142,1.086+.352*sin(i*pi/12)
        for j in range(24):
            f.rod(pt(j),pt(j+1),.086,WHITE if j%6<2 else 'd94f33',n=6)
    elif k=='ropecoil':
        _coil(f,0,0,0,s)
    elif k=='buoy':
        _float(f,0,0,.477,.51,RED)
        f.rod((0,0,.95),(0,0,1.375),.088,DARK)
    elif k=='netrack':
        _net(f,8.76,1.937,surface,rng)
    elif k=='net':
        _net(f,4.26*s,2.57*s,surface,rng,True)
    elif k=='drift':
        f.rod((-2.885,0,.314),(1.453,.215,.278),.296,'947550',.182,n=7,solid=True)
        for side in (-1,1):
            f.rod((1.3,.194,.267),(2.801,side*.721,.558),.167,'b5906c',.064,n=6)
    elif k=='climb':
        # The climbing frame straddles the keel of the park's largest old boat.
        for side in (-1,1):
            for x in (-2.52,2.52):
                u,v=f.at(x,side*1.867)[:2]
                f.rod((x,side*1.867,topo.z(u,v)-f.h-.126),(x,side*1.642,2.895),.117,CEDAR)
            f.rod((-2.52,side*1.642,2.895),(2.52,side*1.642,2.895),.109,OAK)
            for i in range(7):
                x=i*.713-2.151
                f.rod((x,side*1.642,2.895),(x,side*1.547,.531),.033,TWINE,n=5)
            for i in range(5):
                f.rod((-2.52,side*1.631,.641+.446*i),(2.52,side*1.631,.641+.446*i),.031,TWINE,n=5)
        for i in range(8):
            f.rod((i*.72-2.52,-1.642,2.904),(i*.72-2.52,1.642,2.904),.066,OAK,n=6)
    elif k in ('crane','hoist'):
        heavy=k=='crane'
        d=7.451*s if heavy else 3.546
        h=5.913*s if heavy else 2.754
        r=.306 if heavy else .132
        f.rod((0,0,-.169),(0,0,.436),r*2.901,DARK,n=10,solid=True)
        f.rod((0,0,.408),(0,0,h),r,GOLD if heavy else CEDAR,r*.816,8)
        tip=(d,0,h+d*.417)
        f.rod((-.17*d,0,h-.336),tip,r*.756,GOLD if heavy else OAK,n=5)
        f.rod((0,0,h*.314),(d*.581,0,h+.151*d),r*.477,DARK,n=5)
        f.rod(tip,(d,0,h*.597),.03,DARK,n=5)
        f.rod((d,0,h*.599),(d,0,h*.599-.249),.102,GOLD)
        if heavy:
            f.b(-.884,0,h*.728,1.91,1.73,1.742,GOLD)
            f.b(-.884,0,h*.728+.39,1.951,1.81,.671,DARK)
            f.b(-.884,0,h*.728+.925,2.137,1.921,.164,WHITE)
    elif k=='handcart':
        f.b(0,0,.427,1.453,.986,.155,OAK)
        for side in (-1,1):
            f.rod((0,.432*side,.304),(0,.626*side,.304),.308,DARK,n=12)
            f.b(.452,.436*side,.556,2.367,.073,.095,CEDAR)
            f.b(0,.47*side,.673,1.468,.065,.382,OAK)
    elif k=='fishbox':
        for i in range(3):
            _crate(f.sub((i-1)*1.158*s,0),s)
    elif k=='icebox':
        f.b(0,0,.561,2.383,1.416,1.122,WHITE,True)
        f.b(0,0,1.138,2.454,1.498,.133,BLUE)
        f.b(.371,.749,1.024,.462,.111,.092,DARK)
    elif k=='fishscale':
        f.b(0,0,.573,.122,.122,1.176,BLUE)
        f.b(0,0,.742,.649,.583,.104,WHITE)
        f.rod((0,0,1.193),(0,.116,1.193),.231,RED,n=14)
        f.rod((0,.117,1.193),(0,.138,1.193),.188,WHITE,n=14)
        f.rod((0,.147,1.193),(-.097,.147,1.298),.018,DARK)
    elif k in ('stall','rack2','fishtable'):
        w=3.498 if k=='fishtable' else 3.875
        extra=k=='stall'
        h=2.302 if extra else .868
        for side in (-1,1):
            for t in (-1,1):
                f.b(side*(w/2-.146),t*.476,h/2,.111,.111,h,CEDAR)
        f.b(0,0,.892,w,1.126,.163,OAK,True)
        if extra:
            for i in range(10):
                f.b((i-4.5)*.401,0,h,.401,2.776,.122,WHITE if i%2 else RED)
                f.b((i-4.5)*.401,1.363,h-.137,.401,.06,.277,WHITE if i%2 else RED)
        if k=='rack2':
            for i in range(11):
                f.b((i-5)*.296,0,1.028,.183,.906,.118,'d7ad65')
        else:
            for i in range(3):
                _crate(f.sub((i-1)*1.063,0,.974),.894)
    else:
        raise KeyError(k)


def _crate(f,s):
    f.b(0,0,.181*s,1.091*s,.755*s,.362*s,BLUE)
    f.b(0,0,.365*s,1.12*s,.786*s,.059*s,WHITE)
    f.b(0,0,.396*s,1.021*s,.671*s,.04*s,ICE)
    for i in range(4):
        x=(i-1.5)*.221*s
        f.ball(x,0,.443*s,.081*s,'708e9d',2.69,.951,7)
        f.tri((x,.167*s,.477*s),(x-.089*s,.318*s,.495*s),(x+.089*s,.318*s,.495*s),'476880')
        f.rod((x,-.127*s,.482*s),(x,-.127*s,.514*s),.021*s,DARK,n=6)


def _details(D,topo,rng):
    counts=Counter()
    for j,row in enumerate(_read(D,'街上的造型.json')['东西']):
        pts=row['边']
        poly=Polygon(pts)
        x,y=poly.centroid.coords[0]
        h=row['顶']-row['底']
        name=row['名字']
        counts[name]+=1
        if name=='歪在沙上的小船':
            stern=tuple((a+b)/2 for a,b in zip(pts[0],pts[-1]))
            bow=pts[2]
            x,y=(stern[0]+bow[0])/2,(stern[1]+bow[1])/2
            a=atan2(bow[1]-stern[1],bow[0]-stern[0])
            length=dist(stern,bow)
            grade=(topo.z(*bow)-topo.z(*stern))/length
            f=Frame(x,y,topo.z(x,y)+.213,a,'Paint')
            roll=(1 if j%2 else -1)*(.178+.028*(j%3))
            _boat(f,'rowboat',length,dist(pts[0],pts[-1]),row['颜色'],roll,grade)
        else:
            a=atan2(pts[1][1]-pts[0][1],pts[1][0]-pts[0][0])
            f=Frame(x,y,topo.z(x,y)+row['底'],a,'Timber')
            _net(f,dist(pts[0],pts[1])-.163,h,topo.z,rng)
    for x,y,a,c in ((6718,11263,-.374,BLUE),(6722,11270,.421,GOLD)):
        f=Frame(x,y,topo.z(x,y)+.714,a,'Paint')
        _boat(f,'rowboat',4.8,1.8,c,pi,0,True)
    return dict(counts)


def _moor(line,fleet,z):
    u,v=line.coords[0]
    x,y=line.coords[-1]
    f,free=min(fleet,key=lambda item:hypot(item[0].x-u,item[0].y-v))
    a=f.h+free*1.189
    b=z(x,y)+.266
    cleat=Frame(u,v,a,f.a,'Iron')
    # Both mooring eyes sit inside the gunwale. Carry each stem down to
    # the inner floor even when the bow rises above an open cargo hold.
    stem=free*.96
    cleat.b(0,0,-stem/2,.123,.104,stem+.056,DARK)
    cleat.b(0,0,0,.397,.095,.074,WHITE)
    def at(t):
        return u+(x-u)*t,v+(y-v)*t,a+(b-a)*t-.289*4*t*(1-t)
    rope=Frame(key='Timber')
    for j in range(7):
        rope.rod(at(j/7),at((j+1)/7),.032,TWINE,n=5)


def build(D,topo):
    import coast_homes
    D=Path(D)
    rng=Random(11467)
    water=topo.wet
    decks=_docks(D,topo)
    fixture_z=surface(D,topo)
    dims=json.loads((D.parent/'共用'/'小物件名称和大小.json').read_bytes())['物件']
    homes=[(p['id'],Point(p['door'])) for f in _read(D,'房子.geojson')['features']
           for p in [f['properties']] if p.get('door') and p['kind']=='house'
           and p.get('street')=='码头路']
    used=set()
    assigned=[]
    counts=Counter()
    fleet=[]
    damage={}
    catalog=D.parent/'共用'/'坏掉的东西.json'
    if catalog.exists():
        damage={row['地图上的种类']:row for row in json.loads(catalog.read_bytes())['东西']
                if row['地方']=='海边小镇' and row['地图上的种类'] in ('boat','boat_dry','net')}
    broken={}
    for f in _read(D,'小物件.geojson')['features']:
        p=f['properties']
        k=p['kind']
        if k not in KINDS:
            continue
        counts[k]+=1
        x,y=f['geometry']['coordinates']
        a,s=p.get('angle',0),p.get('scale',1)
        h=fixture_z(x,y)
        if k=='boat_dry':
            broken[k]=_repair_boat(topo.z,(x,y,a))
            continue
        if k=='net' and k in damage and (round(x,1),round(y,1))==(damage[k]['x'],damage[k]['y']):
            _cut_net(Frame(x,y,h,a,'Props'),fixture_z)
            broken[k]=[x,y]
            # Preserve the existing variations on the other net racks.
            rng.randrange(4)
            rng.random()
            continue
        if k not in BOATS:
            _fixtures(Frame(x,y,h,a,'Props'),k,s,topo,fixture_z,rng)
            continue
        w,d=[v*s for v in dims[k][2:4]]
        pt=Point(x,y)
        address=min((entry for entry in homes if entry[0] not in used),key=lambda r:r[1].distance(pt))[0]
        used.add(address)
        c=coast_homes.paint(address)
        assigned.append([x,y,address,c])
        if h<0 or water.covers(pt):
            level=topo.water(x,y) if h>=0 else 0.
            t=Frame(x,y,level,a,'Paint')
            _boat(t,k,w,d,c)
            fleet.append((t,.684 if k in ('rowboat','dinghy') else min(w*.093,2.525)))
        elif k=='boat' and (abs(x-6735.6)<.1 or abs(x-6245.6)<.1):
            # The old boat under the play frame and the one on the school sand.
            l=min(8.586,w)
            t=Frame(x,y,h+.82,a,'Paint')
            _boat(t,k,l,min(d,2.576),c,pi,0,True)
        else:
            # The engine shop and rescue service keep their boats on shore.
            t=Frame(x,y,h+.483,a,'Paint')
            for sign in (-1,1):
                t.b(sign*.242*w,0,-.421,.236,d,-min(-.641,topo.z(*t.at(sign*.242*w,0)[:2])-t.h-.452),CEDAR)
            _boat(t,k,w,d,c)
    lines=Counter()
    routes=[]
    for f in _read(D,'线状物.geojson')['features']:
        k=f['properties']['kind']
        if k not in ('moorl','ferry','cargo'):
            continue
        lines[k]+=1
        line=sh.geometry.shape(f['geometry'])
        if k=='moorl':
            _moor(line,fleet,fixture_z)
        else:
            # Navigation paths have no physical stroke on the water.
            routes.append(dict(kind=k,name=f['properties']['name'],
                               paths=[list(g.coords) for g in sh.get_parts(line.intersection(sh.box(*topo.bounds)))]))
    if 'boat' in damage:
        broken['boat']=_repair_boat(topo.z)
    assert broken.keys()==damage.keys()
    return dict(counts=dict(counts),lines=dict(lines),routes=routes,plots=decks,broken=broken,
                designs=_details(D,topo,rng),boat_paint=assigned,park_boats=3)
