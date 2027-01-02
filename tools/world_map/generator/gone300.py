# parking places at homes that newer houses took away: live state against the new one -> gone300.json
import pickle,json,shapely,sys
from shapely.ops import unary_union
from shapely.geometry import Point
A=pickle.load(open('/tmp/bt/w262.pkl','rb'));B=pickle.load(open(sys.argv[1],'rb'))
D=lambda W:[a['g'] for a in W['areas'] if a['k'][:2]=='dv'];a=D(A);b=D(B);u=unary_union([g.buffer(.4) for g in a]);cl=[g for g in getattr(u,'geoms',[u])];T=shapely.STRtree(b)
C=lambda W:[Point(p[1],p[2]) for p in W['pts'] if p[0] in('car','car2','car_r','car_g','car_y','car_w','car_v','van')];ca,cb=C(A),C(B);TB=shapely.STRtree(cb);TA=shapely.STRtree(ca);H=[x['g'] for x in B['blds']];HT=shapely.STRtree(H)
gone=[]
for g in cl:
    left=sum(b[int(j)].intersection(g).area for j in T.query(g,'intersects'))
    hit=sum(H[int(j)].intersection(g).area for j in HT.query(g,'intersects'))
    if left<.45*g.area and g.area>6: gone.append((round(g.centroid.x,1),round(g.centroid.y,1)))
lost=[p for p in ca if not len(TB.query(p,'dwithin',distance=7))];G=shapely.STRtree([Point(q) for q in gone]);ex=[p for p in lost if not len(G.query(p,'dwithin',distance=9))]
print('drives',len(cl),'gone',len(gone),'cars lost',len(lost),'cars lost with no drive gone',len(ex));json.dump([list(q) for q in gone]+[[round(p.x,1),round(p.y,1)] for p in ex],open('/tmp/bt/gone300.json','w'))
