# 哪些零件（一组）没接到脚或墙上：python3 gaps.py 款式夹 [地方…]
import sys,os,glob,numpy as np
A=sys.argv[1:];sys.argv=['x',A[0]];import lamps
from scipy.spatial import cKDTree
from multiprocessing import Pool
def smp(p,st=.003):
  T=p.pr['P'][p.I];a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;n=int(np.clip(a.sum()/st**2*2,200,9000));r=np.random.default_rng(0);k=r.choice(len(T),n,p=a/a.sum());u,v=r.random((2,n));m=u+v>1;u[m],v[m]=1-u[m],1-v[m];return np.r_[T.reshape(-1,3),T[k,0]+u[:,None]*(T[k,1]-T[k,0])+v[:,None]*(T[k,2]-T[k,0])]
def pt(Q,T):   # 点到三角形
  a,b,c=T[:,0],T[:,1],T[:,2];best=None
  ab,ac=b-a,c-a;n=np.cross(ab,ac);nn=(n*n).sum(1)+1e-18;out=[]
  for q in Q:
    ap=q-a;t=(ap*n).sum(1)/nn;pr=q-t[:,None]*n;w=pr-a;d00=(ab*ab).sum(1);d01=(ab*ac).sum(1);d11=(ac*ac).sum(1);d20=(w*ab).sum(1);d21=(w*ac).sum(1);D=d00*d11-d01*d01+1e-24;v=(d11*d20-d01*d21)/D;u=(d00*d21-d01*d20)/D;ins=(nn>1e-15)&(v>=0)&(u>=0)&(v+u<=1);C=[(np.where(ins,np.linalg.norm(q-pr,axis=1),9),pr)]
    for s,e in((a,b),(b,c),(c,a)):
      d=e-s;k=np.clip(((q-s)*d).sum(1)/((d*d).sum(1)+1e-18),0,1);x=s+k[:,None]*d;C.append((np.linalg.norm(q-x,axis=1),x))
    i,j=min(((i,int(c[0].argmin())) for i,c in enumerate(C)),key=lambda z:C[z[0]][0][z[1]]);out.append((C[i][0][j],C[i][1][j]))
  return out
def one(f):
  n=os.path.basename(f)[:-4];ps=lamps.load(f)[0];S=[smp(p) for p in ps];K=[cKDTree(s) for s in S];N=len(ps);D={};F={}
  def raw(i,j):
    i,j=min(i,j),max(i,j)
    if (i,j) not in D:
      if (ps[i].lo-ps[j].hi>.14).any() or (ps[j].lo-ps[i].hi>.14).any():D[i,j]=(9.,0,0)
      else:
        a,b=(i,j) if len(S[i])<len(S[j]) else (j,i);d,k=K[b].query(S[a],distance_upper_bound=.2);o=int(d.argmin());D[i,j]=(d[o] if d[o]<1 else 9.,S[a][o] if d[o]<1 else 0,S[b][k[o]] if d[o]<1 else 0)
    return D[i,j]
  def C(i,j):   # 第一格是 j 的点，第二格是 i 的点
    r=raw(i,j)
    if r[0]<.0008 or r[0]>.03:return (r[0],r[2],r[1]) if (len(S[min(i,j)])<len(S[max(i,j)]))==(i<j) else r
    if (i,j) not in F:
      z=[]
      for a,b in((i,j),(j,i)):
        d,_=K[b].query(S[a],distance_upper_bound=r[0]+.004);o=np.argsort(d)[:5];q=min(zip(pt(S[a][o],ps[b].pr['P'][ps[b].I]),S[a][o]),key=lambda z:z[0][0]);z.append((q[0][0],q[0][1],q[1]) if a==i else (q[0][0],q[1],q[0][1]))
      F[i,j]=min(z,key=lambda z:z[0])
    return F[i,j]
  wall=n.endswith('高')==n.endswith('低');R={i for i,p in enumerate(ps) if (p.lo[2]<.006 if wall else p.lo[1]<.02)};out=[]
  def grow(R):
    while 1:
      a={j for j in range(N) if j not in R and any(C(i,j)[0]<.0012 for i in R)}
      if not a:return
      R|=a
  grow(R)
  while len(R)<N:
    d,i,j=min((C(i,j)[0],i,j) for i in R for j in range(N) if j not in R)
    if d>8:out.append('？'+ps[next(j for j in range(N) if j not in R)].name);break
    B=set(R);R.add(j);grow(R);z=C(i,j);out.append(f'{ps[j].name}({len(R-B)}件)←{ps[i].name} {d*1000:.1f} {np.round(z[1],3).tolist()}→{np.round(z[2],3).tolist()}')
  return n,out
if __name__=='__main__':
  fs=[f for f in sorted(glob.glob(A[0]+'/模型/*.glb')) if not A[1:] or os.path.basename(f).split('_')[0] in A[1:]];fs=[f for f in fs if not f.endswith('低.glb')]
  with Pool(4) as P:
    for n,o in P.imap_unordered(one,fs):print(n,*o,sep='\n   ',flush=True)
