# 减面：把平的地方多出来的点并掉。每个去掉的点都记着，并完以后它离新的面不超过 eps 米，贴图位置、法线、颜色也差不多，才准并。python3 slim.py 进 出
import sys,heapq,numpy as np
from fixlook import G
from multiprocessing import Pool
TOL={'近':(.0007,.0035,.985),'中':(.005,.012,.92),'远':(.04,.12,.3)}   # 米，贴图，法线
def slim(a):
  A,T,lod=a;eps,uvt,nt=TOL[lod];P=A['POSITION'].astype(float);n=len(P)
  N=A['NORMAL'].astype(float);ex=[];sc=[]
  if 'TEXCOORD_0' in A:ex.append(A['TEXCOORD_0'].astype(float)/uvt)
  if 'COLOR_0' in A:c=A['COLOR_0'].astype(float);ex.append(c/(65535 if A['COLOR_0'].dtype==np.uint16 else 255 if A['COLOR_0'].dtype==np.uint8 else 1)/(.02 if lod=='近' else .05))
  X=np.concatenate(ex,1) if ex else np.zeros((n,1))
  # 同一个位置、法线和贴图几乎一样的点，先合成一个
  _,pos=np.unique(P.round(5),axis=0,return_inverse=True);pos=pos.ravel();by={};rep=np.arange(n);wt={'近':.996,'中':.985,'远':.95}[lod]
  for i in range(n):
    L=by.setdefault(pos[i],[])
    for j in L:
      if N[i]@N[j]>wt and np.abs(X[i]-X[j]).max()<.15:rep[i]=j;break
    else:L.append(i)
  T=rep[T]
  _,pos=np.unique(P.round(5),axis=0,return_inverse=True);pos=pos.ravel();m=pos.max()+1;Q=np.zeros((m,3));Q[pos]=P
  F=[list(t) for t in T if len({pos[t[0]],pos[t[1]],pos[t[2]]})==3];V=[set() for _ in range(m)];cop=[set() for _ in range(m)]
  for i,t in enumerate(F):
    for v in t:V[pos[v]].add(i);cop[pos[v]].add(v)
  pts=[[] for _ in F];alive=np.ones(len(F),bool);stamp=[0]*m
  def nb(u):return {pos[v] for i in V[u] for v in F[i]}-{u}
  def edgecount(u,v):return len(V[u]&V[v])
  def tryc(u,v):
    sh=V[u]&V[v]
    if not sh or len(sh)>2:return None
    bu=[w for w in nb(u) if edgecount(u,w)!=2]
    if bu and (len(bu)!=2 or v not in bu):return None
    mp={}
    for i in sh:
      a=[x for x in F[i] if pos[x]==u][0];b=[x for x in F[i] if pos[x]==v][0]
      if mp.get(a,b)!=b:return None
      mp[a]=b
    rest=V[u]-sh
    if not rest:return None
    for i in rest:
      a=[x for x in F[i] if pos[x]==u][0]
      if a not in mp:return None
    # 连通：共同的邻居只能是这两个面上的那两个点
    if len(nb(u)&nb(v))!=len(sh):return None
    new=[];old=P[[F[i] for i in rest]];no=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0])
    nt_=[[mp.get(x,x) for x in F[i]] for i in rest];tp=P[nt_];nn=np.cross(tp[:,1]-tp[:,0],tp[:,2]-tp[:,0]);l0=np.linalg.norm(no,axis=1);l1=np.linalg.norm(nn,axis=1)
    if (l1<1e-9).any() or ((no*nn).sum(1)<.75*l0*l1).any():return None
    nu=nn/l1[:,None]
    # 太细长的不要
    el=np.linalg.norm(tp-np.roll(tp,1,1),axis=2).max(1)
    if (l1/el<.0015).any():return None
    lst=[p for i in V[u] for p in pts[i]]+[x for x in mp]
    ids=np.array(lst);K=P[ids];res=[[] for _ in rest]
    a=tp[:,0];e1=tp[:,1]-a;e2=tp[:,2]-a;d11=(e1*e1).sum(1);d12=(e1*e2).sum(1);d22=(e2*e2).sum(1);den=d11*d22-d12*d12
    r=K[:,None]-a[None];w1=(r*e1).sum(2);w2=(r*e2).sum(2);s=(d22*w1-d12*w2)/den;t=(d11*w2-d12*w1)/den
    s=np.clip(s,0,1);t=np.clip(t,0,1);k=s+t;f=np.where(k>1,1/np.maximum(k,1e-9),1);s=s*f;t=t*f
    pr=a+s[...,None]*e1+t[...,None]*e2;D=np.linalg.norm(K[:,None]-pr,axis=2)
    ta=np.array(nt_);W=np.stack([1-s-t,s,t],2);xi=(W[...,None]*X[ta][None]).sum(2);ni=(W[...,None]*N[ta][None]).sum(2);ni/=np.linalg.norm(ni,axis=2,keepdims=True)+1e-9
    ok=(D<eps)&(np.abs(xi-X[ids][:,None]).max(2)<1)&((ni*N[ids][:,None]).sum(2)>nt)
    if not ok.any(1).all():return None
    if bu:
      w=[x for x in bu if x!=v][0];q0,q1=Q[v],Q[w];h=np.clip(((Q[u]-q0)@(q1-q0))/((q1-q0)@(q1-q0)+1e-12),0,1)
      if np.linalg.norm(Q[u]-q0-h*(q1-q0))>eps:return None
    c=np.where(ok,D,9).argmin(1)
    for x,z in zip(lst,c):res[z].append(x)
    return sh,list(rest),nt_,res
  H=[]
  def push(u):
    for v in nb(u):heapq.heappush(H,(np.linalg.norm(Q[u]-Q[v]),u,v,stamp[u]))
  for u in range(m):push(u)
  while H:
    _,u,v,s=heapq.heappop(H)
    if stamp[u]!=s or not V[u] or v not in nb(u):continue
    r=tryc(u,v)
    if r is None:continue
    sh,rest,nf,res=r;ar=nb(u)
    for i in sh:
      alive[i]=False
      for x in F[i]:V[pos[x]].discard(i)
    for i,f,p in zip(rest,nf,res):
      F[i]=f;pts[i]=p;V[v].add(i)
    V[u]=set()
    for w in ar:
      if V[w]:stamp[w]+=1;push(w)
  return np.array([F[i] for i in range(len(F)) if alive[i]])
def run(f,out):
  g=G(f);J=[];K=[]
  for l,i,nm,t in g.nodes():
    for q in g.M[g.j['nodes'][i]['mesh']]:
      T=g.T(q)
      if len(T)>23:J.append(({a:r for a,(r,_) in q.items() if a!='I'},T,l));K.append((l,q))
  with Pool(4) as p:R=p.map(slim,J,1)
  c={}
  for (l,q),(_,T,_),n in zip(K,J,R):g.setT(q,n.astype(T.dtype));c.setdefault(l,[0,0]);c[l][0]+=len(T);c[l][1]+=len(n)
  g.tidy();g.save(out);print(f.split('/')[-1],c)
if __name__=='__main__':run(*sys.argv[1:])
