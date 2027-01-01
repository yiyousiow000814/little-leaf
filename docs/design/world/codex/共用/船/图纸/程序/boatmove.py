# 船：会动的零件走一遍，看碰到什么。python3 boatmove.py 船夹 [名字…]
import sys,os,glob,json,numpy as np
A=sys.argv[1:];sys.argv=['x',A[0],'-'];_n=__name__;exec(open('boats.py').read().split("if __name__=='__main__' and OUT=='-'")[0]);SRC=A[0]
from scipy.spatial import cKDTree
exec(open('gaps.py').read().split("def one(f)")[0].split("from multiprocessing import Pool")[1])
exec('def wind'+open('check.py').read().split('def wind')[1].split('\ndef ')[0])
R=lambda a,b,n=13:np.linspace(a,b,n)
# 名字：[(一起动的节点, 转轴节点, 轴, 角度或米)]
def spec(n,org,ps):
  o=[];nd=set(org)
  def sgn(k):   # 门往外开：离船中间远的那边
    c=np.mean([p.c for p in ps if p.node==k],0);return c-org[k]
  if {'舵','舵柄'}<=nd:o.append((('舵','舵柄'),'舵','Y',np.r_[R(0,35),R(0,-35)]))
  if n=='旧城区_木帆船':o.append((('主帆','斜桁','帆杆'),'帆杆','Y',np.r_[R(0,80,17),R(0,-80,17)]))
  if '帆' in nd:o.append((tuple(k for k in('帆','帆桁') if k in nd),'帆','Y',np.r_[R(0,60,13),R(0,-60,13)]))
  for k in nd:
    if k[:3]=='水炮_':o.append(((k,),k,'Y',np.r_[R(0,180,19),R(0,-180,19)]))
    if k[:3]=='吊臂_' or k=='吊杆':o.append(((k,),k,'Y',np.r_[R(0,180,19),R(0,-180,19)]))
    if k=='脚踏':o.append(((k,),k,'Z',np.r_[R(0,180,19),R(0,-180,19)]))
    if k=='电机':o.append(((k,),k,'Y',np.r_[R(0,40),R(0,-40)]))
    if k=='动_转盘':o.append(((k,),k,'Y',np.r_[R(0,180,19),R(0,-180,19)]))
  if n=='共用_小渡轮':o+=[(('门_左',),'门_左','x',R(0,1.07)),(('门_右',),'门_右','x',R(0,1.07)),(('门_后',),'门_后','Y',('out',-1)),(('门_驾驶室',),'门_驾驶室','Y',('out',-1))]
  if n=='共用_渡轮':o+=[(('门_跳板',),'门_跳板','Z',R(0,95,20)),(('门_左',),'门_左','Y',('outz',-1)),(('门_右',),'门_右','Y',('outz',1))]
  if n=='星川_水上巴士':
    for k in('门_左后','门_右后'):o.append(((k,),k,'x',R(0,-.62)))
    for k in('门_左前','门_右前'):o.append(((k,),k,'x',R(0,.62)))
    o+=[(('门_船尾左',),'门_船尾左','z',R(0,-.5)),(('门_船尾右',),'门_船尾右','z',R(0,.5))]
  if n=='北角渔港_拖网渔船':o+=[(('门_右',),'门_右','Y',R(0,-120,25)),(('门_左',),'门_左','Y',R(0,120,25))]
  q=[]
  for k,c,a,t in o:
    if isinstance(t,tuple):   # 两个方向试，哪边门心往外
      v=sgn(c);ax=0 if t[0]=='out' else 2
      def f(s):r=np.radians(75*s);return (v[0]*np.cos(r)+v[2]*np.sin(r)) if ax==0 else (-v[0]*np.sin(r)+v[2]*np.cos(r))
      s=1 if f(1)*t[1]>f(-1)*t[1] else -1;t=R(0,75*s,16)
    q.append((k,c,a,t))
  return q
def one_(f):
  n=os.path.basename(f)[:-4];ps,g=load(f);J=g.j;org={}
  for q in J['nodes']:org.setdefault(q['name'].split('.')[0],np.array(q.get('translation',[0,0,0]),float))
  out=[];S={};K={}
  for k,c,a,T in spec(n,org,ps):
    me=[i for i,p in enumerate(ps) if p.node in k and p.mat!='glass'];fr=[i for i,p in enumerate(ps) if p.node not in k and p.node!='过河的绳'];h=org[c];hits={}
    for t in T:
      for i in me:
        if i not in S:S[i]=smp(ps[i],.008 if ps[i].size.max()<3 else .02)
        q=S[i]
        if a in 'xz':q=q+(np.array([t,0,0]) if a=='x' else np.array([0,0,t]))
        else:
          r=np.radians(t);v=q-h;C,s=np.cos(r),np.sin(r);q=(np.c_[v[:,0]*C+v[:,2]*s,v[:,1],-v[:,0]*s+v[:,2]*C] if a=='Y' else np.c_[v[:,0]*C-v[:,1]*s,v[:,0]*s+v[:,1]*C,v[:,2]])+h
        l0,h0=q.min(0),q.max(0)
        for j in fr:
          z=ps[j]
          if (l0>z.hi-.002).any() or (h0<z.lo+.002).any():continue
          m=((q>z.lo+.001)&(q<z.hi-.001)).all(1)
          if not m.any():continue
          if j not in K:K[j]=cKDTree(smp(z,.006 if z.size.max()<2 else .03))
          x=q[m];d,_=K[j].query(x);o=np.argsort(-d)[:30];x,d=x[o],d[o];u=wind(x,z)>.5
          if u.any():
            e=hits.setdefault((ps[i].name,z.name),{});w=abs(t);e[w if t>=0 else -w]=max(e.get(t,0),d[u].max()*1000)
    for (x,y),e in hits.items():
      b=e.get(0.0,0);w=[(abs(t),t,v) for t,v in e.items() if v>b+4]
      for sg in(1,-1):
        u=[q for q in w if q[1]*sg>0]
        if u:out.append((c,a,x,y,'%+.3g 开始'%min(u)[1],'最深 %.0f'%max(v for _,_,v in u)))
  return n,[(k,a) for k,c,a,T in spec(n,org,ps)],out
if _n=='__main__':
  from multiprocessing import Pool
  fs=[f for f in sorted(glob.glob(SRC+'/模型/*.glb'),key=lambda f:-os.path.getsize(f)) if not A[1:] or os.path.basename(f)[:-4] in A[1:]]
  with Pool(4) as P:
    for n,k,o in P.imap_unordered(one_,fs):
      if k:print('##',n,*['/'.join(a) for a,_ in k],*[' '.join(map(str,x)) for x in o][:14],sep='\n  ' if o else ' ',flush=True)
