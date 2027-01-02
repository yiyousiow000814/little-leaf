# 路面、人行道每 1 米一点的高度
import json,numpy as np,sys
from shapely import polygons,STRtree,points
def run(w):
  g=json.load(open(f'/tmp/g/v/geo_{w}.json'));A=[]
  for p in g['parts']:
    if p['name'] not in('road','pave','lane','laneJ','laneL','islpave','refuge','sq'):continue
    T=np.array(p['v']).reshape(-1,3,3);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A.append(T[np.abs(n[:,1])>1e-4])
  A=np.concatenate(A);tr=STRtree(polygons(A[:,:,[0,2]]))
  q=np.array([x[:3] for x in g['things']['ground'] if len(x)==3]);a,b=tr.query(points(q[:,:2]),predicate='within')
  T=A[b];P=q[a];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);y=T[:,0,1]-(n[:,0]*(P[:,0]-T[:,0,0])+n[:,2]*(P[:,1]-T[:,0,2]))/n[:,1]
  best={}
  for i,v in zip(a,y):best[i]=max(best.get(i,-1e9),v)
  return [[int(q[i,0]),int(q[i,1]),round(float(v),3)] for i,v in best.items()]
from multiprocessing import Pool
if __name__=='__main__':
  D={}
  for r in Pool(4).map(run,'abcdefghijkz'):
    for x,z,y in r:D[(x,z)]=max(y,D.get((x,z),-1e9))
  json.dump(dict(说明='新路面、人行道、巷子、等候岛表面的高度 [x,z,y]，1 米一格。人、车、灯、树站在这个高度上，不要用地形的高度。',点=[[x,z,y] for (x,z),y in sorted(D.items())]),open('/tmp/x/pk/out/数据/路面高度.json','w'),ensure_ascii=False);print(len(D))
