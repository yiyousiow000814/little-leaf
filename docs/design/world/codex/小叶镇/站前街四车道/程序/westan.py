import json,numpy as np
from shapely import polygons,STRtree,Point
exec(open('/tmp/x/base.py').read())
D=json.load(open('/tmp/g/v/west.json'));T=[];I=[]
for i,o in enumerate(D['m']):
  v=np.array(o['v']).reshape(-1,3,3);n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);l=np.linalg.norm(n,axis=1)+1e-12;m=abs(n[:,1])/l>.5;m&=l>1e-5;T.append(v[m]);I+=[i]*int(m.sum())
T=np.concatenate(T);tr=STRtree(polygons(T[:,:,[0,2]]));H={(a,b):c for a,b,c in D['h']}
def hit(x,z):
  r=[]
  for k in tr.query(Point(x,z),predicate='within'):
    t=T[k];n=np.cross(t[1]-t[0],t[2]-t[0]);r.append((round(float(t[0,1]-(n[0]*(x-t[0,0])+n[2]*(z-t[0,2]))/n[1]),2),I[k]))
  return sorted(r,reverse=True)
if __name__=='__main__':
  us=set()
  for v in(-10,-4,0,4,12):
    for s in(1060,1066,1069,1071,1074,1078,1082):
      p=at(s,v);h=hit(*p);us|={i for _,i in h};print(s,v,'地形',H.get((round(p[0]),round(p[1]))),h[:6])
  for i in sorted(us):o=D['m'][i];print(i,o['n'][-70:],o['m'][-50:],o['s'][-40:],len(o['v'])//9,o['rb'],o['re'])
