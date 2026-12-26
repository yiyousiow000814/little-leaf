# single spots: a bump in a boardwalk, a sharp tip of pavement
import shapely
_c=Point(6247,14857).buffer(6);_j=[i for i,g in enumerate(S['f']) if g.intersects(_c)];_u=unary_union([S['f'][i] for i in _j]).buffer(.05).buffer(-.05)
_in=_u.intersection(_c);_op=_in.buffer(-.7).buffer(.7).buffer(3,join_style=1).buffer(-3,join_style=1);_u=_u.difference(Point(6247,14857).buffer(4.5)).union(_op.intersection(Point(6247,14857).buffer(4.7))).buffer(.05).buffer(-.05)
S['f']=[g for i,g in enumerate(S['f']) if i not in set(_j)]+[q for q in getattr(_u,'geoms',[_u]) if q.area>.3];print('boardwalk',len(_j),round(_u.area))
_c=Point(10366.5,10138.8).buffer(1.6);_z=[]
_k=[i for i,g in enumerate(S['w']) if g.intersects(_c)]
for i in _k:
    g=S['w'][i];o=g.buffer(-.7).buffer(.7);t=g.difference(o).intersection(_c);t=[q for q in getattr(t,'geoms',[t]) if q.geom_type=='Polygon' and q.area>.02 and any(m.distance(q)<.05 for v in S['m'].values() for m in v)]
    if t: _z+=t;S['w'][i]=max(getattr(g.difference(unary_union(t)),'geoms',[g.difference(unary_union(t))]),key=lambda q:q.area)
if _z:
    zz=unary_union(_z);kk=max(S['m'],key=lambda k:sum(m.intersection(zz.buffer(.3)).area for m in S['m'][k] if m.distance(zz)<.3));S['m'][kk]+=_z;z=zz.buffer(.12)
    ed=[]
    for q in S['ed']:
        if q.intersects(z): d=q.difference(z);ed+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>.25]
        else: ed.append(q)
    u=unary_union([g.buffer(.05,join_style=2) for v in S['m'].values() for g in v if g.distance(z)<.1]);q=u.boundary.intersection(z.buffer(.05));q=shapely.line_merge(q) if q.geom_type=='MultiLineString' else q;S['ed']=ed+[v for v in getattr(q,'geoms',[q]) if v.geom_type=='LineString' and v.length>.4]
n0=len(PT);PT[:]=[t for t in PT if not(t[0] in('round','treepit','grate') and Point(t[1],t[2]).distance(Point(10371,10141))<3.5)];print('tip',[round(q.area,1) for q in _z],'tree',n0-len(PT))
