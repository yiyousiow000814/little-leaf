# doors: the door stands in a wall, square to it, away from corners; step(s) by the room in front; a straight path to the kerb instead of a bell-shaped mouth
import collections,random,math
import shapely
from shapely.strtree import STRtree as _S10
from shapely.ops import unary_union as _u10
from shapely.geometry import MultiPolygon as _MP
_bg=[b['g'] for b in BL];_bt=_S10(_bg);_hard=[(k,g) for k in S['m'] for g in S['m'][k]];_mt=_S10([g for _,g in _hard]);_ft=[g for g in S['f']];_fT=_S10(_ft);_wt=_S10(S['w'])
_n=collections.Counter();_doors=[]
def _edges(g):
    q=list(shapely.geometry.polygon.orient(g.buffer(0).simplify(.05) if g.is_valid else g,1).exterior.coords)
    for a,b in zip(q,q[1:]):
        L=math.dist(a,b)
        if L>=1.9: yield a,b,L,((b[1]-a[1])/L,-(b[0]-a[0])/L)            # outward normal of a ring that turns left
for i,b in enumerate(BL):
    if not b.get('door') or b['g'].geom_type!='Polygon' or b['k'] in('pdeck','tower_b') and not b.get('a'): continue
    p=Point(b['door'][:2]);best=None
    for a,c,L,n in _edges(b['g']):
        m=min(1.0,L/2-.02);s=max(m,min(L-m,((p.x-a[0])*(c[0]-a[0])+(p.y-a[1])*(c[1]-a[1]))/L));q=(a[0]+(c[0]-a[0])*s/L,a[1]+(c[1]-a[1])*s/L);d=math.dist(q,(p.x,p.y))
        if d>9: continue
        o=(q[0]+n[0]*1.1,q[1]+n[1]*1.1);O=Point(o)
        if any(int(j)!=i and _bg[int(j)].distance(O)<.75 for j in _bt.query(O.buffer(.75),predicate='intersects')): d+=6
        if b['g'].contains(O): d+=20
        else:                                                    # the wall that looks to where the door was meant to look
            v=(p.x-b['g'].centroid.x,p.y-b['g'].centroid.y);d+=.8*(1-(v[0]*n[0]+v[1]*n[1])/(math.hypot(*v) or 1))
        if best is None or d<best[0]: best=(d,q,n,L)
    if best is None: _n['no wall']+=1;continue
    d,q,n,L=best;old=(p.x,p.y);_n['moved>.5']+=math.dist(old,q)>.5
    ray=LineString([(q[0]+n[0]*.05,q[1]+n[1]*.05),(q[0]+n[0]*2.6,q[1]+n[1]*2.6)]);St=[]
    for T,G in((_mt,[g for _,g in _hard]),(_wt,S['w'])):
        for j in T.query(ray,predicate='intersects'): St.append(Point(q).distance(G[int(j)].intersection(ray)))
    room=min(St) if St else 9.
    _doors.append([i,old,q,n,room])
print('doors',len(_doors),dict(_n))
# where the street itself swells toward a door it goes back to a straight kerb
_rep={};_paths=[];_st=collections.Counter()
_ha=[a for a in AR if a.get('g') is not None and a['k'] in('court','court_d','yard','plaza','plaza_d','deck','gravelc','terrace','platform','quay','boardwalk','sandlot','asphalt','parking','pier','step','slab','snowlot','jcourt')];_haT=_S10([a['g'] for a in _ha])
_op={}
def _open(j):
    if j not in _op: g=_hard[j][1];_op[j]=g.buffer(-2.2).buffer(2.25)
    return _op[j]
_z=collections.defaultdict(list)
for D in _doors:
    i,old,q,n,room=D;P=Point(old);z=P.buffer(4.6)
    js=[int(j) for j in _mt.query(z,predicate='intersects')];sw=False
    for j in js:
        if _hard[j][1].distance(P)>2.4: continue
        sw=True;_z[j].append(z)
    D.append(sw)
_cut=0
for j,Z in _z.items():
    k,g=_hard[j];zz=_u10(Z)
    if g.area>250000: pass
    loc=g.intersection(zz.buffer(9));op=loc.buffer(-1.75).buffer(1.75,join_style=1).intersection(loc);sp=loc.difference(op.buffer(.03)).intersection(zz)
    sp=[u for u in getattr(sp,'geoms',[sp]) if u.geom_type=='Polygon' and u.area>.25]
    # only the swellings that reach a door; lanes narrower than 3.5 m stay
    dp=_S10([Point(D[1]) for D in _doors]);keep=[]
    for u in sp:
        near=dp.query(u,predicate='dwithin',distance=2.2)
        if len(near) and u.area<34: keep.append(u)
    if keep: _rep[j]=g.difference(_u10(keep).buffer(.02));_cut+=len(keep)
_new=collections.defaultdict(list)
for j,(k,g) in enumerate(_hard):
    g=_rep.get(j,g)
    _new[k]+=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>.5]
for k in S['m']: S['m'][k]=_new[k]
print('swellings of the street taken back',_cut)
_hard=[g for k in S['m'] for g in S['m'][k]];_mt=_S10(_hard)
for D in _doors:
    i,old,q,n,room,sw=D;b=BL[i];ray=LineString([(q[0]+n[0]*.05,q[1]+n[1]*.05),(q[0]+n[0]*9,q[1]+n[1]*9)]);O=Point(q);dm=min([O.distance(_hard[int(j)].intersection(ray)) for j in _mt.query(ray,predicate='intersects')]+[99]);dw=min([O.distance(S['w'][int(j)].intersection(ray)) for j in _wt.query(ray,predicate='intersects')]+[99]);dd=min(dm,dw)
    if dd<.45: t=3                                                      # no room: the step lies inside the wall
    elif dd<1.05: t=1
    else:
        r=random.Random(round(q[0]*7)^round(q[1]*13)).random();flat=b['k'] in('machiya','adobe','hut','shop_b') or any(True for _ in _haT.query(Point(q[0]+n[0]*.8,q[1]+n[1]*.8),predicate='intersects'))
        t=(0 if r<.55 else 1) if flat else(2 if r<.5 and dd>1.6 else 1)
    b['door']=(q[0],q[1]);b['dr']=(math.atan2(n[1],n[0]),t);_st[t]+=1
    if sw and .6<dd<14:
        w=.65;c=(-n[1]*w,n[0]*w);e=dd+.12;h=Polygon([(q[0]+c[0],q[1]+c[1]),(q[0]+n[0]*e+c[0],q[1]+n[1]*e+c[1]),(q[0]+n[0]*e-c[0],q[1]+n[1]*e-c[1]),(q[0]-c[0],q[1]-c[1])])
        bad=[_bg[int(j)] for j in _bt.query(h,predicate='intersects')];h=h.difference(_u10(bad)) if bad else h
        if h.area>.3 and h.geom_type=='Polygon': _paths.append(h)
# paths that led to the old door places
_od=_S10([Point(D[1]) for D in _doors]);_F=[]
for g in S['f']:
    _F.append(g)
_ex=_u10([]) 
S['f']=_F+_paths
print('kinds of steps',dict(_st),'straight paths',len(_paths))
