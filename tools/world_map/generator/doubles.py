import math,collections,shapely,numpy as np
from shapely.geometry import *;from shapely.ops import unary_union,substring,nearest_points
from shapely import STRtree
# two ways laid one over the other: the smaller one gives up the shared stretch and joins the larger in one clean turn; where it only ran along inside it, it is gone. exec'd in joints.py after netjoin.py, before surf.py
def _doubles():
    K=('main','street','rural','lane','alley','ped','path','track','trail');RK=dict(hw=0,main=1,street=2,rural=2,lane=3,alley=4,ped=4,path=5,track=5,trail=6);C=collections.Counter();out=[]
    RBTS=[(q.get('x'),q.get('y'),q.get('r',20)) if isinstance(q,dict) else tuple(q[:3]) for q in W.get('rbt',[])]
    def key(r): return (RK[r['c']],-r['w'],0 if r.get('n') else 1,-r['l'].length)
    for turn in range(3):
        R=[r for r in RD if r['c'] in RK and r['l'].length>4 and not r.get('tn')];T=STRtree([r['l'] for r in R]);todo=[]
        for i,r in enumerate(R):
            if r['c'] not in K: continue
            for j in T.query(r['l'],predicate='dwithin',distance=9):
                o=R[int(j)]
                if o is r or not (key(o),int(j))<(key(r),i) or r.get('_d') or o.get('_d'): continue
                if r['c']=='trail' and o['c'] in('path','track','trail') and r.get('br'): continue
                h=(r['w']+o['w'])/2*.92;z=r['l'].intersection(o['l'].buffer(h,cap_style=2));L=r['l'];iv=[]
                for g in getattr(z,'geoms',[z]):
                    if g.geom_type!='LineString' or g.length<=h*2.4+4: continue
                    p=g.interpolate(.5,normalized=True)
                    if any(math.hypot(p.x-a,p.y-b)<c+16 for a,b,c in RBTS) or W.get('hwy') and W['hwy']['l'].distance(p)<20: continue
                    if any(b.distance(p)<g.length/2+2 for b in list(r.get('br') or [])+list(o.get('br') or [])): C['bridge, left']+=1;continue
                    a,b=sorted((L.project(Point(g.coords[0])),L.project(Point(g.coords[-1]))))
                    if b-a<g.length*.8: continue
                    iv.append((a,b,p))
                if iv: todo.append((r,o,sorted(iv,key=lambda t:t[0]),h));r['_d']=1
        for r,o,iv,h in todo:
            L=r['l'];n=L.length;cut=[];s=0.
            for a,b,p in iv: cut.append((s,a));s=b;out.append((round(p.x),round(p.y),r['c'],round(b-a)))
            cut.append((s,n));new=[]
            for k,(a,b) in enumerate(cut):
                la,lb=k>0,k<len(iv)                      # ends that now have to meet the larger way
                if b-a<(9 if la!=lb else 14)+h: continue
                x,y=(a+5 if la else a),(b-5 if lb else b);g=list(substring(L,x,y).coords)
                for f,at in((la,0),(lb,-1)):
                    if not f: continue
                    q=Point(g[at]);e=L.interpolate(a if at==0 else b);u=o['l'].project(e);v=o['l'].project(L.interpolate(min(n,a-4) if at==0 else min(n,b+4)));t=max(0,min(o['l'].length,u+(3.5 if v>=u else -3.5)));m=o['l'].interpolate(t)
                    if at==0: g=[(m.x,m.y)]+g
                    else: g.append((m.x,m.y))
                g=LineString(g)
                if g.length<75 and all(o['l'].distance(Point(c))<h+1 for c in(g.coords[0],g.coords[-1])) and max(o['l'].distance(g.interpolate(t,normalized=True)) for t in(.2,.35,.5,.65,.8))<h+9: C['hooks gone']+=1;continue
                new.append(g)
            gone=[substring(L,a,b) for a,b,_ in iv]
            for q in RD:                                  # whatever hung on the stretch that is gone reaches over to the larger way
                if q is r or q is o or q['l'].distance(L)>4: continue
                for e in(0,-1):
                    p=Point(q['l'].coords[e])
                    if any(g.distance(p)<2.2 for g in gone) and o['l'].distance(p)>.8 and not any(w.distance(p)<1.5 for w in new):
                        m=o['l'].interpolate(o['l'].project(p));c=list(q['l'].coords);c=[(m.x,m.y)]+c if e==0 else c+[(m.x,m.y)];q['l']=LineString(c);C['hung over']+=1
            RD[:]=[q for q in RD if q is not r]
            for l in new: RD.append(dict(r,l=l,br=[b for b in r.get('br') or [] if b.distance(l)<.5]))
            C['shared stretches gone']+=len(iv);C['whole ways gone']+=not new
        for r in RD: r.pop('_d',0)
        if not todo: break
    print('ways laid double',dict(C),out[:30])
_doubles()

exec(open('/tmp/h/run19.py').read(),dict(globals()))
