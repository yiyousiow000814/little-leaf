# 旧铺面没拿掉、又高过新面的：找出来，加进「拿掉」
import json,numpy as np,sys,shapely
from shapely import STRtree,polygons,points,Polygon
ns={};exec(open('/tmp/x/base.py').read(),ns);svA=ns['svA']
D=json.load(open('/tmp/g/v/side2.json'));H={(a,b):c for a,b,c in D['h']}
T=np.concatenate([np.array(o['v']).reshape(-1,3,3) for o in D['m']]);I=np.concatenate([[i]*(len(o['v'])//9) for i,o in enumerate(D['m'])])
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(N,axis=1);C=T.mean(1)
def hg(x,z):
  i,j=int(np.floor(x)),int(np.floor(z));a,b=x-i,z-j;g=lambda p:H.get(p,np.nan)
  return (g((i,j))*(1-a)+g((i+1,j))*a)*(1-b)+(g((i,j+1))*(1-a)+g((i+1,j+1))*a)*b
HC=np.array([hg(c[0],c[2]) for c in C]);FL=abs(N[:,1])/(A+1e-12)>.9
W=np.array([(.34,.33,.33),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8),(.45,.45,.1),(.1,.45,.45),(.45,.1,.45)])
def run(ws,add=False):
  E=[];S=[];K=[]
  for w in ws:
    g=json.load(open(f'/tmp/g/v/geo_{w}.json'));E+=[e for e in g['things']['er'] if not e.get('poke')]
    for p in g['parts']:
      k=p['name'].split('_')[0]
      if k.startswith(('pave','lane','road','edge','isl','sq')) and 'side' not in k:
        v=np.array(p['v']).reshape(-1,3,3);S.append(v);K+=[k]*len(v)
  P=[Polygon(e['p']).buffer(0) for e in E];et=STRtree(P);dead=np.zeros(len(T),bool)
  for a,b in et.query(points(C[:,[0,2]]),predicate='within').T:
    e=E[b];y=C[a,1]-HC[a]
    if e['y1']<.5 and e['y0']<0 and y>-.4 and T[a,:,1].max()<HC[a]+(.5 if FL[a] else .3):dead[a]=True
    if e['y0']<y<e['y1'] and ((e['y1'] not in(.45,1.01) and 'flat2' not in e) or FL[a]) and ('small' not in e or A[a]<.9) and ('big' not in e or 'van' in e or A[a]>e['big']):dead[a]=True
  global DEAD;DEAD=dead
  S=np.concatenate(S);n=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]);m=abs(n[:,1])>1e-6;S=S[m];n=n[m];K=np.array(K)[m];tr=STRtree(polygons(S[:,:,[0,2]]))
  ix=np.where(~dead&(A>.03)&(abs(N[:,1])/(A+1e-12)>.5))[0];q=np.einsum('ij,njk->nik',W,T[ix]).reshape(-1,3);a,b=tr.query(points(q[:,[0,2]]),predicate='intersects')
  y=S[b,0,1]-(n[b,0]*(q[a,0]-S[b,0,0])+n[b,2]*(q[a,2]-S[b,0,2]))/n[b,1];top=np.full(len(q),-1e9);np.maximum.at(top,a,y);kn=np.empty(len(q),object)
  for i,j in zip(a,b):kn[i]=K[j]
  top=top.reshape(-1,7);d=q[:,1].reshape(-1,7)-top;inn=top>-1e8;up=inn&(d>.002)&(d<.5)
  R=[]
  for r in np.where(up.any(1))[0]:
    i=ix[r];s,v=svA([C[i][[0,2]]])[0];R.append((int(i),round(float(s),1),round(float(v),1),round(float(A[i]/2),2),round(float(d[r][up[r]].max()),3),int(inn[r].sum()),int(up[r].sum()),next(k for k in kn[r*7:r*7+7] if k is not None)))
  return R
if __name__=='__main__':
  R=run('abcdefghijkz');print(len(R));import collections
  print(collections.Counter((r[7],'大' if r[3]>.5 else '小','<6厘米' if r[4]<.06 else '高','里' if r[5]==7 else '边') for r in R).most_common())
  for r in [r for r in R if r[3]>.3 and r[4]<.12][:60]:print(r[1:],end=' ')
  # 哪些网格是铺面：倾倒的面积里大半已经拿掉
  print()
  G=DEAD
  ar=np.zeros(len(D['m']));de=np.zeros(len(D['m']));m=FL&(abs(C[:,1]-HC)<.45);np.add.at(ar,I[m],A[m]);np.add.at(de,I[m&G],A[m&G])
  rat=de/(ar+1e-9);R2=collections.defaultdict(list)
  for r in R:
    if r[5]>=5 and r[4]<.3 and FL[r[0]]:R2[int(I[r[0]])].append(r)
  for k,l in sorted(R2.items(),key=lambda t:-sum(r[3] for r in t[1]))[:40]:print(k,D['m'][k]['n'][-36:],'总',round(ar[k]/2),'已拿',round(rat[k],2),'冒',len(l),round(sum(r[3] for r in l),1),[(r[1],r[2],r[4]) for r in l[:3]])
