# small bridges with nothing under them go
from shapely.geometry import Point
n=0
for x,y in((11008,8357),(11806,7891),(14440,2167),(14325,2613),(23179,5761),(9356,8832),(6237,2349),(2559,3295),(2578,3242)):
    p=Point(x,y)
    for r in RD:
        if r.get('gone') or r['c'] not in('path','trail') or not r.get('br'): continue
        k=[i for i,b in enumerate(r['br']) if b.interpolate(.5,normalized=True).distance(p)>2];m=len(r['br'])
        if len(k)<m: [r.__setitem__(q,[r[q][i] for i in k]) for q in('bt','bh','br') if r.get(q) and len(r[q])==m];n+=1
print('dry bridges gone',n)
# the end of a brook that was left over beyond the road in the tea garden
from shapely.geometry import box
z=box(10978,8335,11004,8356)
rd=min((r for r in RD if not r.get('gone') and r['c'] not in('ghost','path','trail','track') and r['l'].distance(Point(10985,8344))<25),key=lambda r:r['l'].distance(Point(10985,8344)));z=z.difference(rd['l'].buffer(rd['w']/2+.2))
for a in AR:
    if a['k']=='water' and a.get('brook') and a['g'].intersects(z):
        g=a['g'].difference(z);v=[u for u in getattr(g,'geoms',[g]) if u.area>2.5];print('stub',round(a['g'].area-g.area,1),[round(u.area) for u in v]);from shapely.ops import unary_union;a['g']=unary_union(v) if v else Point(0,0).buffer(.1)
n=len(PT);PT[:]=[p for p in PT if not(p[0] in('rock','rocks') and z.contains(Point(p[1:3])))]
# no tree before the mouths of tunnels
from shapely.geometry import LineString
from shapely.strtree import STRtree
ends=[]
for r in W['rails']:
    if r.get('gone'): continue
    for u in r.get('tn') or []:
        for e in(0,-1):
            p=Point(u.coords[e][:2]);s=r['l'].project(p)
            for d in(-9,9):
                q=r['l'].interpolate(s+d)
                if 0<s+d<r['l'].length and u.distance(q)>5: ends.append(LineString([p,q]).buffer(4.6))
ET=STRtree(ends);_trk=STRtree([r['l'] for r in W['rails'] if not r.get('gone')]);TREE=('oak','birch','pine','fir','maple','olive','jpine','palm','round','redmaple','ginkgo','cedar','sakura','bamboo_t','orange_t','tree','bush','shrub','cloudtree','rock','rocks');n=len(PT)
PT[:]=[p for p in PT if p[0] not in TREE or not len(ET.query(Point(p[1:3]),predicate='intersects'))];print('trees before tunnels',n-len(PT),'mouths',len(ends))
