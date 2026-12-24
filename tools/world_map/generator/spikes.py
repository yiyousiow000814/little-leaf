# pavements end in needle-sharp corners where two outlines were cut against each other: every outer tip narrower than about 2 m that has grass on both sides is rounded off. Areas k='walk' and surf['w'] change together.
import pickle,collections
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
W=pickle.load(open('/tmp/h/world.pkl','rb'));S=W['surf'];poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
WG=S['w'];WT=STRtree(WG);RD=[g for u in S['m'].values() for g in u];RT=STRtree(RD);BT=STRtree([b['g'] for b in W['blds']]);tips=[]
near=lambda q:unary_union([WG[int(i)] for i in WT.query(q.buffer(6),predicate='intersects')]+[RD[int(i)] for i in RT.query(q.buffer(6),predicate='intersects')])
for g in WG:
    for q in poly(g.difference(g.buffer(-1.05,quad_segs=4).buffer(1.08,quad_segs=4))):
        if not 1.2<q.area<40: continue
        if len(BT.query(q,predicate='dwithin',distance=1.2)) or len(RT.query(q,predicate='dwithin',distance=.35)): continue   # narrow pavement along a wall or a kerb stays
        U=near(q);v=q.intersection(U.buffer(-1.05,quad_segs=4).buffer(1.1,quad_segs=4))
        if v.area>.4*q.area: continue                      # with its neighbours it is no tip at all
        q=q.difference(v.buffer(.05));q=max(poly(q),key=lambda u:u.area,default=None)
        if q is None or q.area<1.2: continue
        if q.buffer(.3).intersection(U.difference(q)).area/max(.1,q.length)>.16: continue   # it hangs on by one short side only
        tips.append(q)
T=unary_union([q.buffer(.03) for q in tips]);TT=STRtree(tips);n=0
def cut(g):
    if not len(TT.query(g,predicate='intersects')): return None
    d=poly(g.difference(T));return [u for u in d if u.area>2]
for k in('w',):
    o=[]
    for g in S[k]: d=cut(g);o+=[g] if d is None else d;n+=d is not None
    S[k]=o
A=[]
for a in W['areas']:
    d=cut(a['g']) if a['k']=='walk' else None
    A+=[a] if d is None else [{**a,'g':u} for u in d]
W['areas'][:]=A
# garden things that ended up on a roof go
_G={'flowerbed','blooms','bench','planter','pottedtree','bush','table','parasol','bike','stone','toro'};_h=[b['g'].buffer(-.4) for b in W['blds']];_ht=STRtree(_h);_n=len(W['pts']);W['pts'][:]=[p for p in W['pts'] if p[0] not in _G or not len(_ht.query(Point(p[1],p[2]),predicate='intersects'))];print('garden things off the roofs',_n-len(W['pts']))
pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('tips rounded off',len(tips),'pavements',n,[tuple(round(v) for v in q.centroid.coords[0]) for q in tips[:60]])
