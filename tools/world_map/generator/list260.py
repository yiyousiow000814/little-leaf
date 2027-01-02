def _pp(g,a=0): return [q for q in getattr(g,"geoms",[g]) if q.geom_type=="Polygon" and q.area>a]
# little grass gaps between the end of a lane and the pavement round it are paved over
import shapely
_M=[g.buffer(.001) for v in S['m'].values() for g in v]+[g.buffer(.001) for g in S['w']]+[g.buffer(.001) for g in S['f']];_T=shapely.STRtree(_M);_c=0
_BT=shapely.STRtree([b['g'] for b in BL]);_add=[]
for l in S['bo']:
    for e in(l.coords[0],l.coords[-1]):
        p=Point(e[:2]);c=p.buffer(5);u=unary_union([_M[i].intersection(c) for i in _T.query(c,'intersects')])
        n=u.buffer(.75).buffer(-.75).buffer(0).difference(u);n=[q.buffer(.03) for q in getattr(n,'geoms',[n]) if q.geom_type=='Polygon' and .05<q.area<3 and q.distance(p)<2.3 and not _BT.query(q,'intersects').size]
        _add+=n
_w=shapely.STRtree(S['w']);G={}
for q in _add:
    k=[i for i in _w.query(q.buffer(.05),'intersects')]
    if not k: continue
    i=max(k,key=lambda i:S['w'][i].intersection(q.buffer(.3)).area);G.setdefault(i,[]).append(q)
_mt=shapely.STRtree([g for v in S['m'].values() for g in v]);_mg=list(_mt.geometries)
for i,z in G.items():
    z=unary_union(z);z=z.difference(unary_union([_mg[j] for j in _mt.query(z,'intersects')]+[S['w'][j] for j in _w.query(z,'intersects') if j!=i]))
    _q=sorted(_pp(unary_union([S['w'][i],z]).buffer(.015).buffer(-.015),.3),key=lambda v:-v.area);S['w'][i]=_q[0];S['w']+=_q[1:];_c+=1
print('gaps',len(_add),'pavements',_c)
