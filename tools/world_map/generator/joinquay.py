"""Quays that overlap become one quay, so no edge runs across the paving where a breakwater leaves the harbour. World.pkl, between slices.py and export.py."""
import pickle,sys
from shapely.strtree import STRtree
from shapely.ops import unary_union
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));Q=[a for a in W['areas'] if a['k']=='quay' and not a.get('us')];T=STRtree([a['g'] for a in Q]);gone=set();n=0
for i in sorted(range(len(Q)),key=lambda i:-Q[i]['g'].area):
    if i in gone: continue
    J=[j for j in T.query(Q[i]['g'],predicate='intersects') if j!=i and j not in gone and Q[j]['g'].area<=Q[i]['g'].area and Q[j]['g'].intersection(Q[i]['g']).area>2]
    if J: Q[i]['g']=unary_union([Q[i]['g']]+[Q[j]['g'] for j in J]).buffer(.3).buffer(-.3);gone|=set(J);n+=len(J);print('one quay',[round(v) for v in Q[i]['g'].centroid.coords[0]],len(J))
d={id(Q[j]) for j in gone};W['areas']=[a for a in W['areas'] if id(a) not in d];pickle.dump(W,open(F,'wb'));print('quays joined',n)
