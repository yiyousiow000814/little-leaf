# 某处有哪些三角：what.py 段 s0 s1 v0 v1
import sys,json,numpy as np
_s=open('/tmp/x/v6/poke2.py').read().split("if __name__")[0];exec(_s)
w=sys.argv[1];a=list(map(float,sys.argv[2:6]))
g=json.load(open(f'/tmp/g/v/geo_{w}.json'));g2=[(p['name'],np.array(p['v']).reshape(-1,3,3)) for p in g['parts'] if len(p['v'])]
run(w)
def inb(C):
  r=np.array([[float(t[0]),float(t[1])] for t in svA(C[:,[0,2]])]);return (r[:,0]>a[0])&(r[:,0]<a[1])&(r[:,1]>a[2])&(r[:,1]<a[3]),r
import shapely
L=np.array([c for c in C]);nr=np.zeros(len(C),bool)
c0=np.concatenate([v.mean(1)[inb(v.mean(1))[0]] for n,v in g2]);b0=c0.min(0)-1;b1=c0.max(0)+1
for n,v in g2:
  m,_=inb(v.mean(1))
  if m.any():print('新',n,m.sum(),'高',(v[m][:,:,1].min().round(2),v[m][:,:,1].max().round(2)))
ix=np.where((T.min(1)[:,0]<b1[0])&(T.max(1)[:,0]>b0[0])&(T.min(1)[:,2]<b1[2])&(T.max(1)[:,2]>b0[2])&~DEAD)[0]
for i in ix[:40]:print('旧',I[i],D['m'][I[i]]['n'][-20:],'高',T[i][:,1].round(2).tolist(),'面',round(A[i]/2,2),[tuple(np.round([float(x) for x in t[:2]],1)) for t in svA(T[i][:,[0,2]])])
