# 盲道（和路面记号）每块三角取 10 个点，跟下面的面比高低，低了就抬到高 6 毫米
import json,numpy as np,sys
from shapely import STRtree,polygons,points
from multiprocessing import Pool
ns={};exec(open('/tmp/x/base.py').read(),ns)
W=np.array([(1,0,0),(0,1,0),(0,0,1),(.5,.5,0),(0,.5,.5),(.5,0,.5),(.34,.33,.33),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)])
W=W*.985+.005
UP=('tact','line','paint','zebra','bus','stop')
def fix(w):
  f=f'/tmp/g/v/geo_{w}.json';g=json.load(open(f));S=[];M=[]
  for p in g['parts']:
    k=p['name'].split('_')[0]
    if k.startswith(('pave','lane','road','isl','refuge','sq','edge')) and 'side' not in k:S.append(np.array(p['v']).reshape(-1,3,3))
    if k in UP:M.append(p)
  S=np.concatenate(S);n=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]);m=abs(n[:,1])>1e-6;S=S[m];n=n[m];tr=STRtree(polygons(S[:,:,[0,2]]));out={}
  for p in M:
    V=np.array(p['v']).reshape(-1,3,3);lim=.006 if p['name'].startswith('tact') else .004;c0=None
    for it in range(4):
      q=np.einsum('ij,njk->nik',W,V).reshape(-1,3);a,b=tr.query(points(q[:,[0,2]]),predicate='intersects')
      y=S[b,0,1]-(n[b,0]*(q[a,0]-S[b,0,0])+n[b,2]*(q[a,2]-S[b,0,2]))/n[b,1];d=y-q[a,1]
      ok=(d<.12);need=np.zeros(len(q));np.maximum.at(need,a[ok],d[ok]+lim);need=np.where(need>0,need,0).reshape(len(V),-1).max(1)
      if c0 is None:c0=(int((need>lim).sum()),round(float(need.max()),3))
      if need.max()<1e-4:break
      K=np.round(V.reshape(-1,3)[:,[0,2]],2);u,iv=np.unique(K,axis=0,return_inverse=True);iv=iv.ravel();r=np.zeros(len(u));np.maximum.at(r,iv,np.repeat(need,3));V=V.reshape(-1,3).copy();V[:,1]+=r[iv];V=V.reshape(-1,3,3)
    p['v']=V.round(4).ravel().tolist()
    if c0[0]:out[p['name']]=c0
  json.dump(g,open(f,'w'));return w,out
if __name__=='__main__':
  for r in Pool(4).imap(fix,sys.argv[1]):print(*r)
