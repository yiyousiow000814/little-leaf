# the great roots of the ancient tree: wherever a path meets one it goes over it by wooden steps; no tree or plant bed grows on a root
import collections
exec(open('/tmp/h/roots.py').read())
_U67=unary_union([root_poly(q) for i,q in enumerate(tree_roots(2970,3870)) if i not in(16,17,21)]);_n67=collections.Counter()
for r in RD:
    if r['c'] not in('path','trail','track','alley','lane','ped') or r['l'].distance(_U67)>0: continue
    l=r['l'];B=[b for b in(r.get('br') or []) if hasattr(b,'length')];x=l.intersection(_U67);iv=[]
    for s in getattr(x,'geoms',[x]):
        if s.length<1.2 or s.geom_type!='LineString' or s.distance(Point(2970,3870))<62: continue
        if any(s.difference(b.buffer(1.5)).length<s.length*.4 for b in B): continue
        a,b=sorted((l.project(Point(s.coords[0][:2])),l.project(Point(s.coords[-1][:2]))));iv.append([max(0,a-1.8),min(l.length,b+1.8)])
    iv.sort();o=[]
    for a in iv:
        if o and a[0]-o[-1][1]<3: o[-1][1]=max(o[-1][1],a[1])
        else: o.append(a)
    if o: r['br']=B+[__import__('shapely.ops',fromlist=['x']).substring(l,*a) for a in o if a[1]-a[0]>2];r['deck']=1;_n67['steps over a root']+=len(o)
_b67=len(PT);PT[:]=[p for p in PT if not(p[0] in('round','oak','pine','birch','hedge','hen') and _U67.contains(Point(p[1:3])))];_n67['trees off']=_b67-len(PT)
print('great roots',dict(_n67))
