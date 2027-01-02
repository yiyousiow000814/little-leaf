# where ships and ferries pass under a bridge: the place, the direction of the bridge and half its width, so that the page can set the piers wide apart and hang the lamps
import math
from shapely import STRtree
from shapely.geometry import Point
from shapely.ops import substring
def navspans(W,LAND):
    B=[]
    for r in W['rails']:
        for b in r.get('br') or []: B.append((b,2.4))
    h=W.get('hwy')
    if h: B+=[(substring(h['l'],b[0] if isinstance(b,(list,tuple)) else b['a'],b[1] if isinstance(b,(list,tuple)) else b['b']),13.4) for b in h['seg'] if b[2]=='v']
    for r in W['roads']:
        for b in r.get('br') or []:
            if hasattr(b,'coords') and b.length>60: B.append((b,r['w']/2+.6))
        if LAND is not None and r['c'] in('hw','main','rural') and not r.get('hwy') and r['l'].length>200:
            g=r['l'].difference(LAND)
            B+=[(u,r['w']/2+.6) for u in getattr(g,'geoms',[g]) if u.length>120]
    T=STRtree([b[0] for b in B]);o=[];PL=STRtree([Point(p[1],p[2]) for p in W['pts'] if p[0]=='landstage'])
    for l in [l['l'] for l in W['lines'] if l['k'] in('ferry','cargo')]+[s['l'] for s in W.get('seaways',[])]:
        for i in T.query(l,predicate='crosses'):
            b,w=B[i];x=l.intersection(b)
            for p in getattr(x,'geoms',[x]):
                p=p.centroid
                if any(math.hypot(q[0]-p.x,q[1]-p.y)<70 and abs(q[3]-w)<4 for q in o): continue
                s=b.project(p)
                if s<20 or s>b.length-20: continue
                for d in(0,12,-12,24,-24,36,-36,48,-48):        # the lamps keep clear of a landing stage at the bridge
                    if 20<s+d<b.length-20 and not any(b.interpolate(s+d+e).distance(PL.geometries[j])<24 for e in(33,-33) for j in PL.query(b.interpolate(s+d+e),predicate='dwithin',distance=24)): s+=d;p=b.interpolate(s);break
                u,v=b.interpolate(s-6),b.interpolate(s+6);o.append((round(p.x,1),round(p.y,1),round(math.atan2(v.y-u.y,v.x-u.x),3),round(w,1)))
    return o
