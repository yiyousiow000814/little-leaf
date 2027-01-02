# 每段：巷子/路面有没有高过人行道（同一处）
import json,sys,numpy as np
from shapely import STRtree,polygons,points
for w in sys.argv[1]:
  g=json.load(open(f'/tmp/g/v/geo_{w}.json'));S=[];K=[]
  for p in g['parts']:
    k=p['name'].split('_')[0]
    if k in('pave','lane','road') and 'side' not in p['name']:
      v=np.array(p['v']).reshape(-1,3,3);S.append(v);K+=[k=='pave']*len(v)
  S=np.concatenate(S);K=np.array(K);n=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]);m=abs(n[:,1])>.6*np.linalg.norm(n,axis=1)+1e-7;S=S[m];n=n[m];K=K[m]
  P=S[K];nP=n[K];tr=STRtree(polygons(P[:,:,[0,2]]));L=S[~K];W=np.array([(1/3,)*3,(.9,.05,.05),(.05,.9,.05),(.05,.05,.9)])
  q=np.einsum('ij,njk->nik',W,L).reshape(-1,3);a,b=tr.query(points(q[:,[0,2]]),predicate='within')
  y=P[b,0,1]-(nP[b,0]*(q[a,0]-P[b,0,0])+nP[b,2]*(q[a,2]-P[b,0,2]))/nP[b,1];T=np.full(len(q),-1e9);np.maximum.at(T,a,y);a=np.where(T>-1e8)[0];d=q[a,1]-T[a];i=d>.002
  print(w,len(d),'高过',i.sum(),round(float(d.max()),3) if len(d) else 0,[tuple(np.round(q[t,[0,2]],1)) for t in a[i][:4]])
  ns={};exec(open('/tmp/x/base.py').read(),ns);r=ns['svA'](q[a[i]][:,[0,2]]);import collections;c=collections.defaultdict(list)
  for (s,v,*_),e in zip(r,d[i]):c[(int(s//5*5),int(v//2*2))].append(round(float(e),2))
  for k in sorted(c):print(k,len(c[k]),max(c[k]),end=' | ')
