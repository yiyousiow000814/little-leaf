"""Quays that overlap become one quay, so no edge runs across the paving where a breakwater leaves the harbour. World.pkl, between slices.py and export.py."""
import pickle,sys
from shapely.strtree import STRtree
from shapely.ops import unary_union
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));Q=[a for a in W['areas'] if a['k']=='quay' and not a.get('us')];T=STRtree([a['g'] for a in Q]);gone=set();n=0
for i in sorted(range(len(Q)),key=lambda i:-Q[i]['g'].area):
    if i in gone: continue
    J=[j for j in T.query(Q[i]['g'],predicate='intersects') if j!=i and j not in gone and Q[j]['g'].area<=Q[i]['g'].area and Q[j]['g'].intersection(Q[i]['g']).area>2]
    if J: Q[i]['g']=unary_union([Q[i]['g']]+[Q[j]['g'] for j in J]).buffer(.3).buffer(-.3);gone|=set(J);n+=len(J);print('one quay',[round(v) for v in Q[i]['g'].centroid.coords[0]],len(J))
B=[b['g'] for b in W['blds']];BT=STRtree(B);PR=STRtree([a['g'] for a in W['areas'] if a['k'] in('pier','riprap','dam')]);nc=nr=0
for a in W['areas']:                                     # a house beside the quay keeps a gap, and no notch or sharp tooth is left in its edge
    if a['k']!='quay': continue
    g=a['g'];near=[B[i] for i in BT.query(g,predicate='dwithin',distance=2.) if B[i].intersection(g).area<.12*B[i].area]
    if near: x=g.difference(unary_union([b.buffer(2.4,join_style=2) for b in near]));x=max((u for u in getattr(x,'geoms',[x]) if u.geom_type=='Polygon'),key=lambda u:u.area,default=g);g=x if x.area>.7*g.area else g;nc+=1
    h=g.buffer(4,join_style=2).buffer(-4,join_style=2) if a.get('shore') is None else g
    h=max((u for u in getattr(h,'geoms',[h]) if u.geom_type=='Polygon'),key=lambda u:u.area,default=g);w=h.difference(g)
    if h is not g and w.area>1 and w.area<.08*g.area and not any(b.intersects(w) for b in near): g=h;nr+=1
    a['g']=g
print('quays cut back beside a house',nc,'notches filled',nr)
d={id(Q[j]) for j in gone};W['areas']=[a for a in W['areas'] if id(a) not in d];pickle.dump(W,open(F,'wb'));print('quays joined',n)
