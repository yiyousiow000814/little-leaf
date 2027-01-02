# 盲道有没有陷进石板：每 0.1 米量三点
import json,numpy as np,sys
from shapely import STRtree,polygons,points
ns={};exec(open('/tmp/x/base.py').read(),ns);at=ns['at']
from multiprocessing import Pool
R=dict(a=(15,102),b=(103,261),c=(263,371),d=(373,489),e=(491,599),f=(601,699),g=(701,779),h=(781,849),i=(851,924),j=(926,999),k=(1001,1069))
def run(w):
  g=json.load(open(f'/tmp/g/v/geo_{w}.json'));P={'t':[],'o':[]}
  for p in g['parts']:
    n=p['name'].split('_')[0]
    if n=='tact':P['t'].append(np.array(p['v']).reshape(-1,3,3))
    elif n in('pave','kerb','edge','sq','islpave'):P['o'].append(np.array(p['v']).reshape(-1,3,3))
  S=np.arange(*R[w],.1);Q=np.array([at(s,v) for s in S for v in(9.8,9.9,10.0,-9.8,-9.9,-10.0)]);L=[(s,v) for s in S for v in(9.8,9.9,10.0,-9.8,-9.9,-10.0)];Y={}
  for n,v in P.items():
    T=np.concatenate(v);a,b=STRtree(polygons(T[:,:,[0,2]])).query(points(Q),predicate='within');t=T[b];m=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ok=abs(m[:,1])>1e-6;a,t,m=a[ok],t[ok],m[ok]
    y=t[:,0,1]-(m[:,0]*(Q[a,0]-t[:,0,0])+m[:,2]*(Q[a,1]-t[:,0,2]))/m[:,1];z=np.full(len(Q),-1e9);np.maximum.at(z,a,y);Y[n]=z
  d=Y['t']-Y['o'];ok=(Y['t']>-1e8)&(Y['o']>-1e8);bad=[(round(float(L[i][0]),1),L[i][1],round(float(d[i]),3)) for i in np.where(ok&(d<.003))[0]]
  return w,int(ok.sum()),len(bad),bad[::max(1,len(bad)//8)]
if __name__=='__main__':
  for r in Pool(4).map(run,sys.argv[1] if len(sys.argv)>1 else 'abcdefghijk'):print(*r)
