# 船：哪些零件没接住（大于 4 毫米）。python3 boatgap.py 船夹 [名字…]
import sys,os,glob,numpy as np
A=sys.argv[1:];sys.argv=['x',A[0],'-'];_n=__name__;exec(open('boats.py').read().split("if __name__=='__main__' and OUT=='-'")[0]);SRC=A[0]
from scipy.spatial import cKDTree
exec(open('gaps.py').read().split("def one(f)")[0].split("from multiprocessing import Pool")[1])
def one_(f):
  n=os.path.basename(f)[:-4];ps,g=load(f);ps=[p for p in ps if p.node!='过河的绳' and p.name not in('稻草丝','稻草')];L=max(p.size.max() for p in ps);st=max(.006,L/1500);S=[smp(p,st) for p in ps];K=[cKDTree(s) for s in S];sp=[float(np.sqrt(np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2/len(s))) for s,t in ((s,p.pr['P'][p.I]) for s,p in zip(S,ps))];N=len(ps);lo=np.array([p.lo for p in ps]);hi=np.array([p.hi for p in ps]);D={};tol=.004;out=[];PR={}
  def dist(i,j):
    e=(min(i,j),max(i,j))
    if e not in D:
      i,j=e;a,b=(i,j) if len(S[i])<len(S[j]) else (j,i);d,_=K[b].query(S[a],distance_upper_bound=.6);o=np.argsort(d);o=np.r_[o[:8],o[8:80:4]];r=d[o[0]]
      if tol<r<max(st*4,3.5*(sp[i]+sp[j]))+.01:
        r=min(r,min(x[0] for x in pt(S[a][o],ps[b].pr['P'][ps[b].I])));d2,_=K[a].query(S[b],distance_upper_bound=.6);o=np.argsort(d2)[:8]
        if r>tol:r=min(r,min(x[0] for x in pt(S[b][o],ps[a].pr['P'][ps[a].I])))
      D[e]=r;PR[e]=(a,S[a][o[0]] if 0 else None)
    return D[e]
  r0=int(np.argmax([p.size.prod()+p.size.max()*.01 for p in ps]));R={r0};rest=set(range(N))-R;fr=[r0];best={j:(9.,-1) for j in rest};comp={r0:0};nc=0
  def relax(i):
    for j in list(rest):
      g_=np.maximum(np.maximum(lo[i]-hi[j],lo[j]-hi[i]),0).max()
      if g_>=best[j][0] or g_>.5:continue
      d=dist(i,j)
      if d<best[j][0]:best[j]=(d,i)
  relax(r0)
  while rest:
    j=min(rest,key=lambda j:best[j][0]);d,i=best[j];rest.discard(j)
    comp[j]=comp.get(i,0)
    if d>tol:
      nc+=1;comp[j]=nc;q0=q1=None
      if i>=0:
        dd,kk=K[i].query(S[j]);t=dd<dd.min()+.002;u=int(np.argmin(dd));q0=S[j][u].tolist();q1=S[i][kk[u]].tolist()
      out.append((round(d*1000,1) if d<9 else '>500',ps[j].name,'←',ps[i].name if i>=0 else '?',ps[j].c.round(2).tolist(),(ps[j].size*1000).round().astype(int).tolist(),j,i,nc,q0,q1))
    relax(j)
  import pickle;pickle.dump((out,comp,[(p.name,p.node,p.mat,p.lo.tolist(),p.hi.tolist(),p.hex) for p in ps]),open(f'/tmp/gap/{n}.pkl','wb'));return n,out
if _n=='__main__':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(SRC+'/模型/*.glb'),key=lambda f:-os.path.getsize(f)) if not A[1:] or os.path.basename(f)[:-4] in A[1:]]
  with Pool(4) as P:
    for n,o in P.imap_unordered(one_,fs):
      print('##',n,len(o));C={}
      for x in o:C.setdefault((x[1],x[3]),[]).append(x)
      for k,v in sorted(C.items(),key=lambda u:-len(u[1]))[:14]:print('   ',k[0],'←',k[1],len(v),'处',[x[0] for x in v][:6],v[0][4],v[0][5],flush=True)
