# footbridges over the railway: the deck lies 6.6 m above the rails (6 m free under it, a train is 4 m high), earth ramps lead up to it from both sides
import math,json,shapely
import numpy as np
from shapely.geometry import Point,LineString,box
from shapely.ops import substring
RL=W['rails']
for x,y,h,la,lb in((4055.4,10198.5,11.5,21,21),(8511.8,5571.1,13,38,24)):
    for r in RD:
        if r.get('gone') or r['c'] not in('trail','path') or r['l'].distance(Point(x,y))>1.5: continue
        l=r['l'];s=l.project(Point(x,y));r['ov']=[substring(l,s-h,s+h)];r['oa']=[o for o in r.get('oa') or [] if o.distance(Point(x,y))>60]+[substring(l,max(0,s-h-la),s-h+.6),substring(l,s+h-.6,min(l.length,s+h+lb))];print('footbridge raised',r['c'],[round(o.length) for o in r['ov']+r['oa']])
# trees off the ramps are left to the export; big things on the ramps go
_o=[o.buffer(4.2) for r in RD if not r.get('gone') and r['c'] in('trail','path') for o in r.get('oa') or [] if min(o.distance(Point(4055,10199)),o.distance(Point(8512,5571)))<30]
n0=len(PT);PT[:]=[p for p in PT if not any(o.contains(Point(p[1],p[2])) for o in _o)];print('things off the ramps',n0-len(PT))
# 枫林中央站: the three open tracks stay under ground until they are past the footpath east of the hall
for q in RL:
    if q['l'].distance(Point(24892,7220))>17 or 'vs' not in q: continue
    c=q['l'].intersection(box(24870,7200,24900.5,7240))
    for c in getattr(c,'geoms',[c]):
        if c.geom_type!='LineString' or c.length<5 or any(t.distance(Point(24892,c.centroid.y))<.6 and t.buffer(.5).contains(c) for t in q.get('tn') or []): continue
        a,b=sorted((q['l'].project(Point(c.coords[0])),q['l'].project(Point(c.coords[-1]))))
        for t in list(q.get('tn') or []):
            if t.distance(c)<.5: u=sorted((q['l'].project(Point(t.coords[0])),q['l'].project(Point(t.coords[-1]))));a=min(a,u[0]);b=max(b,u[1]);q['tn'].remove(t)
        t=substring(q['l'],a,b);q['tn']=list(q.get('tn') or [])+[t]
        for k in('cu','bk'): q[k]=[v for o in q.get(k) or [] for v in getattr(o.difference(t.buffer(1)),'geoms',[o.difference(t.buffer(1))]) if v.length>3]
        if 'vk' in q: vk=np.asarray(q['vk']).copy();vk[(np.asarray(q['vs'])>=a)&(np.asarray(q['vs'])<=b)]=6;q['vk']=vk
        print('under the footpath',round(c.centroid.y),round(t.length))
