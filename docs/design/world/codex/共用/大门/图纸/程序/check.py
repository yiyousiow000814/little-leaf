# 核对：照 数.json 里的数重新算，跟 glb 比；再找没有接住的零件。python3 check.py 模型夹 图纸夹
import sys,os,json,glob,struct,importlib,numpy as np,eng
from scipy.spatial import cKDTree
SRC,OUT=sys.argv[1:3];KIND=sys.argv[3] if len(sys.argv)>3 else ''
def seg(P,A,B):
  d=B-A;t=np.clip(((P[:,None]-A)*d).sum(-1)/np.maximum((d*d).sum(-1),1e-12),0,1);return np.linalg.norm(P[:,None]-(A+t[...,None]*d),axis=-1).min(1)
def verify(ps,js):
  left=list(ps);worst=0;bad=[]
  for z in js['零件']:
    if '每一件' in z:   # 石块这些：一块一块对大小和中心
      t=cKDTree([p.c for p in left]);H=set()
      for q in z['每一件']:
        k=[i for i in t.query(q['中心'],min(6,len(left)))[1] if i not in H];k=min(k,key=lambda i:np.abs(left[i].size*1000-q['大小']).max()+1e3*np.abs(left[i].c-q['中心']).max());H.add(k);worst=max(worst,np.abs(left[k].size-np.array(q['大小'])/1000).max(),np.abs(left[k].c-q['中心']).max())
      left=[p for i,p in enumerate(left) if i not in H];continue
    s=z['形状'];
    for n,c in enumerate(z['中心']):
      c=np.array(c);k=min(range(len(left)),key=lambda i:np.abs(left[i].c-c).max()+10*(left[i].mat!=z['材质'])+np.abs(np.sort(left[i].size)-np.sort(np.array(z['大小'])/1000)).max());p=left.pop(k)
      e=max(np.abs(p.c-c).max(),np.abs(np.sort(p.size)-np.sort(np.array(z['大小'])/1000)).max());e0=e
      if n==0 and s:
        V=p.V;a='XYZ'.index(s.get('轴') or s.get('推的方向') or (s.get('长向') if s.get('长向') else 'X'));o=[i for i in range(3) if i!=a]
        if s['形']=='方块':e=max(e,(eng.rbox(V[:,o]-c[o],np.array(z['大小'])[o]/2000,s['角圆']/1000)).max())
        elif s['形']=='旋转体':q=np.array(s['剖线'])/1000;e=max(e,np.sort(seg(np.c_[V[:,a],np.hypot(*(V[:,o]-c[o]).T)],q[:-1],q[1:]))[-1])
        elif s['形']=='斜条':
          f,g=np.array(s['从']),np.array(s['到']);u=(g-f)/np.linalg.norm(g-f);h=(p.V-f)@u;e=max(e,abs(h.min()),abs(h.max()-s['长']/1000),np.linalg.norm(p.V-f-h[:,None]*u,axis=1).max()-np.hypot(*s['截面'])/2000)
        elif s['形']=='弯的' and s['各处']:
          for h,x,y,w,d in s['各处']:
            q=eng.cut(p.pr['P'][p.I],a,h/1000).reshape(-1,2)
            if len(q):e=max(e,np.abs((q.max(0)-q.min(0))*1000-(w,d)).max()/1000)
      if e>.0025+.0001:bad.append((z['名字'],round(e*1000,2),p.size.round(3).tolist()))
      worst=max(worst,e)
  return worst*1000,bad,len(left),ps
def samples(p,st):
  T=p.pr['P'][p.I];out=[T.reshape(-1,3)];a=np.linalg.norm(T[:,1]-T[:,0],axis=1);b=np.linalg.norm(T[:,2]-T[:,0],axis=1);c=np.linalg.norm(T[:,2]-T[:,1],axis=1);n=np.clip(np.ceil(np.maximum(np.maximum(a,b),c)/st),1,400).astype(int)
  for k in np.unique(n):
    if k==1:continue
    i,j=np.meshgrid(np.arange(k+1),np.arange(k+1));m=i+j<=k;u,v=i[m]/k,j[m]/k;t=T[n==k]
    if len(t)*len(u)>4e6:continue
    out.append((t[:,0,None]+(t[:,1]-t[:,0])[:,None]*u[None,:,None]+(t[:,2]-t[:,0])[:,None]*v[None,:,None]).reshape(-1,3))
  return np.concatenate(out)
def wind(Q,p):   # 点在不在零件里面（立体角）
  T=p.pr['P'][p.I];
  if len(T)>20000:T=T[::len(T)//20000+1]*1.
  w=[]
  for q in Q:
    a,b,c=(T-q).transpose(1,0,2);A,B,C=[np.linalg.norm(x,axis=1) for x in(a,b,c)];n=(a*np.cross(b,c)).sum(1);d=A*B*C+(a*b).sum(1)*C+(b*c).sum(1)*A+(c*a).sum(1)*B;w.append(abs(np.arctan2(n,d).sum()/(2*np.pi)))
  return np.array(w)
def loose(ps,ground=.01,tol=.0015,base=None):
  # 从碰到地的零件开始，一件接一件；接不上的列出来
  tr=[cKDTree(samples(p,max(.004,min(.02,p.size.max()/60)))) for p in ps];n=len(ps);st=[max(.004,min(.02,p.size.max()/60)) for p in ps]
  lo=np.array([p.lo for p in ps]);hi=np.array([p.hi for p in ps]);D={}
  def dist(i,j):
    k=(min(i,j),max(i,j))
    if k not in D:
      g=np.maximum(np.maximum(lo[i]-hi[j],lo[j]-hi[i]),0).max()
      if g>.03:D[k]=9.
      else:
        a,b=(i,j) if tr[i].n<tr[j].n else (j,i);d,_=tr[b].query(tr[a].data);d=d.min();
        if d>tol and d<st[i]+st[j]:   # 加密再量一次
          A,B=tr[a].data,tr[b].data;da,ia=tr[b].query(A);q=A[np.argsort(da)[:400]];P=samples_near(ps[a],q);Q=samples_near(ps[b],q);d=cKDTree(Q).query(P)[0].min() if len(P) and len(Q) else d
        if d>tol:   # 一件插在另一件里面，也算接住
          for x,y in((i,j),(j,i)):
            q=ps[x].V[((ps[x].V>lo[y]-1e-4)&(ps[x].V<hi[y]+1e-4)).all(1)]
            if len(q) and wind(q[::max(1,len(q)//24)],ps[y]).max()>.45:d=0.;break
        D[k]=d
    return D[k]
  ok=set(i for i in range(n) if (base(ps[i]) if base else lo[i][1]<ground));fr=list(ok)
  while fr:
    i=fr.pop()
    for j in range(n):
      if j not in ok and dist(i,j)<tol:ok.add(j);fr.append(j)
  out=[]
  for j in range(n):
    if j not in ok:out.append((ps[j],min(dist(i,j) for i in ok) if ok else 9))
  return out
def samples_near(p,q,st=.0012):
  T=p.pr['P'][p.I];c=q.mean(0);r=.03;t=cKDTree(q);lo,hi=T.min(1),T.max(1);L=[]
  for k in np.where(((lo<q.max(0)+.01)&(hi>q.min(0)-.01)).all(1))[0][:3000]:
    a,b,c=T[k];n=int(min(160,max(np.linalg.norm(b-a),np.linalg.norm(c-a),np.linalg.norm(c-b))/st+1));i,j=np.meshgrid(np.arange(n+1),np.arange(n+1));m=i+j<=n;P=a+(b-a)*(i[m]/n)[:,None]+(c-a)*(j[m]/n)[:,None];d,_=t.query(P);P=P[d<.012]
    if len(P):L.append(P)
  return np.concatenate(L) if L else np.zeros((0,3))
def parts_of(f):
  if KIND:
    import importlib;m=importlib.import_module(KIND);return m.load(f)
  return eng.parts(eng.Glb(f).prims())
def job(f):
  n=os.path.basename(f)[:-4];j=json.load(open(f'{OUT}/{n}/数.json'));ps=parts_of(f);w,bad,left,ps=verify(ps,j)
  lo=np.min([p.lo for p in ps],0);hi=np.max([p.hi for p in ps],0)
  if not KIND:J=eng.Glb(f).j;v=[J['accessors'][p['attributes']['POSITION']] for m in J['meshes'] for p in m['primitives']];lo=np.min([a['min'] for a in v],0);hi=np.max([a['max'] for a in v],0)
  d=j['数'];e=round(max(abs(hi[1]-d['总高']),abs(hi[0]-lo[0]-d['全宽']),abs(hi[2]-lo[2]-d['前后']))*1000,2) if '总高' in d else None
  if KIND:q=[p for p in ps if p.name not in importlib.import_module(KIND).MANY];bs=importlib.import_module(KIND).base
  else:q=ps;bs=None
  nm={tuple(np.round(c,3)):z['名字'] for z in j['零件'] if '中心' in z for c in z['中心']};L={}
  for p,g in ([] if KIND else loose(q,base=bs)):k=getattr(p,'name','') or nm.get(tuple(np.round(p.c,3)),p.mat);L.setdefault(k,[]).append(round(float(g)*1000,1))
  return n,round(w,2),bad,left,e,L
if __name__=='__main__':
  from multiprocessing import Pool
  with Pool(4) as P:
    for n,w,bad,left,e,L in P.imap_unordered(job,sorted(glob.glob(SRC+'/*.glb'))):print(n,'最大差',w,'总尺寸差',e,'漏',left,bad[:3] or '','没接住',{k:(len(v),min(v)) for k,v in L.items()} or ('看 comp.py' if KIND else '没有'),flush=True)
