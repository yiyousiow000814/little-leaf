# homes said to have their own parking place where neither a drive nor a car is drawn -> own300.json: garage door in the house, or none
import json,pickle,shapely,sys
from shapely.geometry import Point
W=pickle.load(open(sys.argv[1],'rb'));H=json.load(open('/tmp/h/homepark.json'))['每户']
B=[Point(p[1],p[2]) for p in W['pts'] if p[0] in('car','car2','car_r','car_g','car_y','car_w','car_v','van')]+[a['g'] for a in W['areas'] if a['k'][:2]=='dv'];T=shapely.STRtree(B);G=shapely.STRtree([Point(p[1],p[2]) for p in W['pts'] if p[0]=='gdoor'])
z=[(h['x'],h['y']) for h in H if h['停在']=='自己的车位' and not len(T.query(Point(h['x'],h['y']),'dwithin',distance=20))];g=[q for q in z if len(G.query(Point(q),'dwithin',distance=11))]
json.dump(dict(garage=g,none=[q for q in z if q not in g]),open('/tmp/bt/own300.json','w'));print('garage',len(g),'none',len(z)-len(g))
