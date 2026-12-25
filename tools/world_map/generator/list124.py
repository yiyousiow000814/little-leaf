# a brook and its mouth are two pieces of water: they overlap where they meet, without a waist
import math
from shapely.geometry import Point,LineString
from shapely.ops import unary_union,substring,nearest_points
from shapely.strtree import STRtree
wa=[a for a in AR if a['k']=='water' and a.get('brook') and not a['g'].is_empty];T=STRtree([a['g'] for a in wa]);BL_=[l['l'] for l in LN if l['k']=='brook'];BT=STRtree(BL_);n=0;w9=[]
for a in wa:
    if not a.get('m'): continue
    for j in T.query(a['g'],predicate='dwithin',distance=1.5):
        b=wa[int(j)]
        if b is a or b.get('m'): continue
        z=a['g'].buffer(1.).intersection(b['g'].buffer(1.))
        for u in getattr(z,'geoms',[z]):
            if u.is_empty: continue
            p=u.centroid;k=BT.nearest(p);l=BL_[int(k)]
            if l.distance(p)>4: continue
            s=l.project(p);U=unary_union([a['g'],b['g']]);W_=[]
            for d in(-6,-5,5,6):
                t=s+d
                if not 1<t<l.length-1: continue
                q,x,y=l.interpolate(t),l.interpolate(t-1),l.interpolate(t+1);m=math.dist(x.coords[0],y.coords[0]);nx,ny=-(y.y-x.y)/m,(y.x-x.x)/m;c=LineString([(q.x-nx*9,q.y-ny*9),(q.x+nx*9,q.y+ny*9)]).intersection(U);c=[v for v in getattr(c,'geoms',[c]) if v.distance(q)<.6]
                if c: W_.append((d,c[0].length))
            if len(W_)<2: continue
            w0=min(v for d,v in W_ if d<0) if any(d<0 for d,_ in W_) else W_[0][1];w1=min(v for d,v in W_ if d>0) if any(d>0 for d,_ in W_) else W_[-1][1];N=10;B=[]
            for i in range(N): e0,e1=l.interpolate(max(0,s-5+i)),l.interpolate(min(l.length,s-4+i));B.append(LineString([e0,e1]).buffer((w0+(w1-w0)*(i+.5)/N)/2) if e0.distance(e1)>.01 else Point(e0).buffer(.1))
            b['g']=unary_union([b['g']]+B).buffer(.05).buffer(-.05);n+=1;w9.append((round(w0,1),round(w1,1)))
print('waists filled',n,'of mouths',sum(bool(a.get('m')) for a in wa),w9[:12])
# crumbs that carry the note of a mouth hand it to the water that really runs out there
_wt=[a for a in AR if a['k']=='water' and not a['g'].is_empty]
for a in [a for a in _wt if a.get('m')]:
    e=Point(a['m'][2:4])
    if a['g'].distance(e)<12: continue
    o=[b for b in _wt if b is not a and b['g'].distance(e)<12]
    if any(b.get('m') for b in o): a.pop('m');print('crumb',round(e.x),round(e.y));continue
    if o: b=min(o,key=lambda b:b['g'].distance(e));b['m']=a.pop('m');b['brook']=1;print('mouth handed on',round(e.x),round(e.y),round(b['g'].area))
AR[:]=[a for a in AR if not(a['k']=='water' and a.get('brook') and a['g'].area<8)]
# rushes on the shore, not out in the sea
from shapely.prepared import prep
_c9=pickle.load(open('/tmp/h/coast9.pkl','rb'));_ln=[g for g in getattr(_c9['LAND'],'geoms',[_c9['LAND']])];_lt=STRtree(_ln);_mm=STRtree([Point(a['m'][2:4]) for a in AR if a.get('m')]);n=len(PT)
PT[:]=[p for p in PT if not(p[0] in('reeds','reed','tuft','cattail','rush','grass','flowers','stick') and len(_mm.query(Point(p[1:3]),predicate='dwithin',distance=60)) and not len(_lt.query(Point(p[1:3]),predicate='dwithin',distance=.6)))];print('rushes out of the sea',n-len(PT))
