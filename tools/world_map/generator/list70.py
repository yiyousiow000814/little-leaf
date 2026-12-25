# field ditches begin and end in the water they belong to; no thin spit of land where a channel runs into a pond
import collections
_n70=collections.Counter();_K70=('canal','ditch','drain','rill','brook');_L70=[l for l in LN if l['k'] in _K70]
_wa70=[a for a in AR if a['k'] in('water','pond','lake','moat','canalw')];_t70=_T48([l['l'] for l in _L70]);_ta70=_T48([a['g'] for a in _wa70]);_b70=_T48([b['g'] for b in BL])
_f70=[a['g'] for a in AR if a['k'].startswith(('paddy','terr','rice','crop','field','fr_','date','veg'))];_tf70=_T48(_f70);_l70=[]
for i,l in enumerate(_L70):
    if l['k'] not in('ditch','drain','canal'): continue
    C=[tuple(z[:2]) for z in l['l'].coords]
    for e in(0,-1):
        p=Point(C[e]);best=None
        for j in _t70.query(p,predicate='dwithin',distance=11.5):
            m=_L70[int(j)]
            if int(j)==i: continue
            d=m['l'].distance(p)
            if d<=(m.get('w') or 1.5)/2+.3: best=None;break
            q=m['l'].interpolate(m['l'].project(p))
            if best is None or d<best[0]: best=(d,(q.x,q.y))
        else:
            for j in _ta70.query(p,predicate='dwithin',distance=9):
                g=_wa70[int(j)]['g'];d=g.distance(p)
                if d<.3: best=None;break
                q=g.boundary.interpolate(g.boundary.project(p));h=math.dist((q.x,q.y),C[e]) or 1
                if best is None or d<best[0]: best=(d,(q.x+(q.x-C[e][0])/h*1.2,q.y+(q.y-C[e][1])/h*1.2))
        if best is None: continue
        s=LineString([C[e],best[1]]);v=C[1] if e==0 else C[-2];a=(C[e][0]-v[0],C[e][1]-v[1]);b=(best[1][0]-C[e][0],best[1][1]-C[e][1]);c=(a[0]*b[0]+a[1]*b[1])/((math.hypot(*a)*math.hypot(*b)) or 1)
        if c<-.35: _n70['turns back, left']+=1;continue
        if len(_b70.query(s.buffer(1),predicate='intersects')): _n70['house']+=1;continue
        if sum(s.intersection(_f70[int(j)]).length for j in _tf70.query(s,predicate='intersects'))>1.6: _n70['field between']+=1;_l70.append((round(p.x),round(p.y)));continue
        C=[best[1]]+C if e==0 else C+[best[1]];_n70['joined']+=1
    l['l']=LineString(C)
_t70=_T48([l['l'] for l in _L70]);_isl=0
for a in _wa70:
    if a['g'].area<25: continue
    N=[_L70[int(j)]['l'].buffer((_L70[int(j)].get('w') or {'canal':3.2,'drain':1.7}.get(_L70[int(j)]['k'],1.25))/2) for j in _t70.query(a['g'],predicate='intersects') if _L70[int(j)]['k'] in('canal','ditch','drain')]
    if not N: continue
    u=unary_union(N+[a['g']]);w=u.buffer(2.2).buffer(-2.2).difference(u.buffer(.02))
    P=[q for q in getattr(w,'geoms',[w]) if q.geom_type=='Polygon' and 1.2<q.area<45 and a['g'].distance(q)<.3 and any(n.distance(q)<.3 for n in N)]
    if not P: continue
    # only the wedge itself, not what stands on it
    g=unary_union([a['g']]+[q.buffer(.12) for q in P]);g=g if g.geom_type=='Polygon' else max(g.geoms,key=lambda z:z.area)
    if g.area<a['g'].area: continue
    a['g']=g;_n70['spits cut']+=len(P);_l70.append(('spit',round(P[0].centroid.x),round(P[0].centroid.y)))
print('ditches and ponds',dict(_n70),_l70[:30])
