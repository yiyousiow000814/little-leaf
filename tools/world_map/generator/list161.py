# brooks grow slowly wider; a wall across the open mouth of a channel; signs off the bridges; the small green corner in 小叶镇 gets a seat
import math,numpy as np
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
_w=[a for a in AR if a['k']=='water' and a.get('brook')];_t=STRtree([a['g'] for a in _w]);nb=[]
for l in LN:
    if l['k']!='brook' or l['l'].length<30: continue
    L=l['l'];q=[_w[int(i)] for i in _t.query(L,predicate='intersects')]
    if not q: continue
    a=max(q,key=lambda a:a['g'].intersection(L).length);g=a['g'];n=int(L.length)+1;S_=[L.interpolate(i*L.length/(n-1)) for i in range(n)];ok=[g.contains(p) for p in S_]
    if sum(ok)<.8*n: continue
    r=np.array([min(p.distance(g.boundary),6) if o else np.nan for p,o in zip(S_,ok)]);i=np.nonzero(~np.isnan(r))[0];r=np.interp(np.arange(n),i,r[i]);m=np.array([np.median(r[max(0,j-2):j+3]) for j in range(n)])
    if n<20: continue
    j=[k for k in range(6,n-9) if m[min(n-1,k+5)]-m[k]>.55 and m[min(n-1,k+8)]-m[max(0,k-5)]>.6]
    if not j: continue
    _f=m.copy()
    for k in range(n-2,-1,-1): _f[k]=max(_f[k],_f[k+1]-.022)       # wider from farther upstream on
    _f=np.array([_f[max(0,k-6):k+7].mean() for k in range(n)]);P=unary_union([LineString([S_[k],S_[k+1]]).buffer((_f[k]+_f[k+1])/2,quad_segs=6) for k in range(n-1) if _f[k+1]>m[k+1]+.03]);G=unary_union([g,P.buffer(.02)]).buffer(.5).buffer(-.5)
    if G.geom_type=='Polygon': a['g']=G;nb.append((round(S_[j[0]].x),round(S_[j[0]].y),round(L.length)))
print('brooks that widened at once',len(nb));import json as _j;_j.dump([[a,b,6] for a,b,c in nb],open('/tmp/x/z161.json','w'))
o=[p for p in S['pa'] if p.distance(Point(13499,7750))<1.5];S['pa'][:]=[p for p in S['pa'] if not any(p is x for x in o)]+[LineString([(13493.9,7745.2),(13495.3,7747.0),(13498.9,7747.5),(13499.1,7752.8),(13500.2,7754.6)])];print('wall',len(o))
mv=0
for i,p in enumerate(PT):
    if not p[0].startswith('sp_'): continue
    q=Point(p[1:3]);r=next((r for r in RD if r.get('ovp') and any(u.distance(q)<4.5 for u in r['ovp'])),None)
    if not r or any(d.contains(q) for d in r['ovd']): continue
    L=r['l'];s=L.project(q);e=L.interpolate(s);z=unary_union(r['ovp']);d=q.distance(e)
    for t in [k*v for k in range(3,60,2) for v in(1,-1)]:
        s2=s+t
        if not 3<s2<L.length-3: continue
        a,b=L.interpolate(s2-1),L.interpolate(s2+1);h=math.atan2(b.y-a.y,b.x-a.x);c0,c1=L.interpolate(max(0,s-1)),L.interpolate(min(L.length,s+1));h0=math.atan2(c1.y-c0.y,c1.x-c0.x);side=1 if math.cos(h0)*(q.y-e.y)-math.sin(h0)*(q.x-e.x)>0 else -1
        m=L.interpolate(s2);c=Point(m.x-math.sin(h)*side*d,m.y+math.cos(h)*side*d)
        if z.distance(c)>5 and all(k['l'].distance(c)>k['w']/2+.5 for k in RD if not k.get('gone') and k['l'].distance(c)<9): PT[i]=(p[0],round(c.x,2),round(c.y,2),*p[3:]);mv+=1;break
print('signs moved off bridges',mv)
PT.extend([('round',8535.4,7306,0,.72),('blooms',8534.3,7311.3,1.3,.8),('blooms',8535.6,7302.2,.2,.8),('bench',8538.6,7303.6,-1.0,.85)])
