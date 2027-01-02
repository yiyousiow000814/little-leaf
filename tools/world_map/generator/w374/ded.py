import pickle,math
from shapely.geometry import Point;from shapely.strtree import STRtree
d=pickle.load(open('g2.pkl','rb'));P=d['W']['pts'];gi=[k for k,p in enumerate(P) if p[0][:6]=='cgate_'];t=STRtree([Point(P[k][1:3]) for k in gi]);dead=set()
for a,k in enumerate(gi):
    for b in t.query(Point(P[k][1:3]),'dwithin',distance=1.2):
        if b>a and gi[b] not in dead and k not in dead:dead.add(gi[b]);print(P[k],P[gi[b]])
P[:]=[p for k,p in enumerate(P) if k not in dead];print(len(dead));pickle.dump(d,open('g3.pkl','wb'))
