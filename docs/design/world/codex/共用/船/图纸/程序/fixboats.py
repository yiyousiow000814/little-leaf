# 船的小毛病：python3 fixboats.py 旧船夹 新船夹 [名字…]   （2027-01-01，用户说「都修好」）
# 没接住的零件接上：移一点、拉长一点，或者加小支架。加的零件记在 boatadds.json，画图纸时照它起名
import sys,os,json,struct,glob,pickle,numpy as np
_n0=__name__;A0=sys.argv[1:];sys.argv=['x',A0[0],'-'];exec(open('boats.py').read().split("if __name__=='__main__' and OUT=='-'")[0])
exec('from scipy.spatial import cKDTree\n'+'def smp'+open('gaps.py').read().split('def smp')[1].split('def one(f)')[0])
def save(f,g,prs):   # prs：动过的网格，照 g.prims 的顺序
  J=json.loads(json.dumps(g.j));bn=bytearray();views=[];acc=[]
  def put(d,**k):views.append(dict(buffer=0,byteOffset=len(bn),byteLength=len(d),**k));bn.extend(d);bn.extend(b'\0'*(-len(bn)%4));return len(views)-1
  def raw(i):
    a=g.j['accessors'][i];v=g.j['bufferViews'][a['bufferView']];assert 'byteStride' not in v;c=eng.NC[a['type']];dt=np.dtype('<'+eng.CT[a['componentType']]);o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(g.b,dt,a['count']*c,o).reshape(-1,c)
  ix={};root='近' if any(q.get('name')=='近' for q in g.j['nodes']) else None;od=[];ch={c for n in g.j['nodes'] for c in n.get('children',[])}
  def go(i,T):
    n=g.j['nodes'][i];T=T+np.array(n.get('translation',[0,0,0]),float)
    if 'mesh' in n:od.extend((n['mesh'],k,T) for k in range(len(g.j['meshes'][n['mesh']]['primitives'])))
    for c in n.get('children',[]):go(c,T)
  for i,n in enumerate(g.j['nodes']):
    if (root is None and i not in ch) or (root and n.get('name')==root):go(i,np.zeros(3))
  assert len(od)==len(prs)
  for (m,k,T),p in zip(od,prs):ix[m,k]=(T,p)
  for mi,m in enumerate(J['meshes']):
    for k,p in enumerate(m['primitives']):
      T,q=ix.get((mi,k),(0,{}))
      for key,i in list(p['attributes'].items())+[('I',p['indices'])]:
        a=dict(g.j['accessors'][i]);r=raw(i)
        if q.get('dirty'):
          if key=='POSITION':r=(q['P']-T).astype('<f4');a['min']=[float(x) for x in r.min(0)];a['max']=[float(x) for x in r.max(0)]
          elif key=='I':
            if len(q['P'])>65535:a['componentType']=5125
            r=q['I'].reshape(-1,1).astype('<'+eng.CT[a['componentType']])
          elif q.get('add'):
            e=np.concatenate([x[key] for x in q['add']])
            if a.get('normalized'):e=np.round(e*np.iinfo(r.dtype).max)
            r=np.r_[r,e[:,:r.shape[1]].astype(r.dtype)]
        a['count']=len(r);a.pop('byteOffset',0);tg=g.j['bufferViews'][a['bufferView']].get('target');a['bufferView']=put(r.tobytes(),**({'target':tg} if tg else {}));acc.append(a)
        if key=='I':p['indices']=len(acc)-1
        else:p['attributes'][key]=len(acc)-1
  for im in J.get('images',[]):v=g.j['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);im['bufferView']=put(bytes(g.b[o:o+v['byteLength']]))
  J.update(accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(bn))]);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bytes(bn))
def rays(Q,d,T,far):   # 一把点往同一个方向看，最近打到多远；没有就是 inf
  d=d/np.linalg.norm(d);u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u);X=np.stack([Q@u,Q@w,Q@d],1);Y=np.stack([T@u,T@w,T@d],-1);R=np.full(len(Q),np.inf)
  k=(Y[:,:,2].max(1)>X[:,2].min()-.01)&(Y[:,:,2].min(1)<X[:,2].max()+far)&(Y[:,:,0].max(1)>X[:,0].min())&(Y[:,:,0].min(1)<X[:,0].max())&(Y[:,:,1].max(1)>X[:,1].min())&(Y[:,:,1].min(1)<X[:,1].max());Y=Y[k]
  for s in range(0,len(Y),4000):
    y=Y[s:s+4000];a,b,c=y[:,0],y[:,1],y[:,2];D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);ok=abs(D)>1e-12;a,b,c,D=a[ok],b[ok],c[ok],D[ok]
    px=X[:,None,0]-a[:,0];py=X[:,None,1]-a[:,1];v=(px*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*py)/D;w_=((b[:,0]-a[:,0])*py-px*(b[:,1]-a[:,1]))/D;t=a[:,2]+v*(b[:,2]-a[:,2])+w_*(c[:,2]-a[:,2])-X[:,None,2];t=np.where((v>=-1e-9)&(w_>=-1e-9)&(v+w_<=1+1e-9)&(t>-1e-4)&(t<far),t,np.inf)
    if t.shape[1]:R=np.minimum(R,t.min(1))
  return R
class B:
  def __init__(s,n):
    s.n=n;s.f=f'{A0[0]}/模型/{n}.glb';s.all,s.g=load(s.f);s.prs=[];[s.prs.append(p.pr) for p in s.all if not any(p.pr is q for q in s.prs)];q=s.g.prims('近') or s.g.prims();P0=[q_['P'] for q_ in q];s.order=[next((r for r in s.prs if len(r['P'])==len(x) and np.array_equal(r['P'],x)),dict(P=x)) for x in P0]
    key=n+'+外' if n.endswith('_里面') else n;s.own=set(map(id,s.all));ps=[p for p in s.all if p.node!='过河的绳' and p.name not in('稻草丝','稻草')]
    if n.endswith('_里面'):ps=ps+[p for p in load(f"{A0[0]}/模型/{n.replace('_里面','')}.glb")[0] if p.node!='里面_简']
    s.ps=ps;out,s.comp,P=pickle.load(open(f'/tmp/gap/{key}.pkl','rb'));assert len(P)==len(ps),(n,len(P),len(ps));s.h=[];s.par={};s.names=[];s.log=[]
    for x in out:s.par[x[8]]=s.comp.get(x[7]);s.h.append(dict(d=x[0],j=x[6],i=x[7],nc=x[8],v=(np.array(x[10])-x[9]) if x[9] else None,q=np.array(x[9]) if x[9] else None))
    c=f'/tmp/gap/{key}.ok'
    if not os.path.exists(c):
      ok=[]
      for h in s.h:
        ids=s.mem(h,False)
        if len(ids)<60 and min(s.gap(ids,e,.12) for e in np.r_[np.eye(3),-np.eye(3)])<.004:ok.append(h['nc'])
      json.dump(ok,open(c,'w'))
    s.ok=json.load(open(c));s.h=[h for h in s.h if h['nc'] not in s.ok];s.done=set()
  def nm(s,c):return s.ps[c['j']].name,(s.ps[c['i']].name if c['i']>=0 else '?')
  def cl(s,a=None,b=None,c=None,n=None):   # 悬空的一组：零件名、靠着的零件名、条件
    r=[h for h in s.h if (a is None or s.nm(h)[0]==a) and (b is None or s.nm(h)[1]==b) and (c is None or c(s.ps[h['j']]))];assert r and (n is None or len(r)==n),(s.n,a,b,len(r));[s.done.add(h['nc']) for h in r];return r
  def sub(s,nc):
    k={nc};
    while True:
      e={a for a,b in s.par.items() if b in k}-k
      if not e:return k
      k|=e
  def mem(s,h,deep=True):
    k=s.sub(h['nc']) if deep else {h['nc']};return [i for i,c in s.comp.items() if c in k]
  def dr(s,h,v=None):
    v=np.array(h['v'] if v is None else v,float);a=np.abs(v);o=np.sort(a);e=np.zeros(3)
    if o[1]>.5*o[2]:return v/np.linalg.norm(v)
    e[a.argmax()]=np.sign(v[a.argmax()]);return e
  def tri(s,ids):return np.concatenate([s.ps[i].pr['P'][s.ps[i].I] for i in ids])
  def nb(s,lo,hi,no):return [i for i,p in enumerate(s.ps) if i not in no and (p.lo<hi).all() and (p.hi>lo).all() and getattr(p,'glass',0)==0]
  def pts(s,ids,m=2500):Q=np.concatenate([smp(s.ps[i],.008) for i in ids]);return Q if len(Q)<m else Q[np.random.default_rng(0).choice(len(Q),m,False)]
  def gap(s,ids,d,far,no=None):   # 往 d 走多远碰到别的
    lo=np.min([s.ps[i].lo for i in ids],0);hi=np.max([s.ps[i].hi for i in ids],0);e=d*far;t=s.nb(np.minimum(lo,lo+e)-.001,np.maximum(hi,hi+e)+.001,set(ids)|set(no or ()))
    if not t:return np.inf
    a=rays(s.pts(ids),d,s.tri(t),far);b=rays(s.pts(t,6000),-d,s.tri(ids),far);return min(a.min(),b.min())
  def mate(s,i):return [k for k,c in s.comp.items() if c==s.comp[i]]
  def upd(s,ids):
    for i in ids:p=s.ps[i];q=p.pr['P'][np.unique(p.I)];p.lo,p.hi=q.min(0),q.max(0);p.size=p.hi-p.lo;p.c=(p.lo+p.hi)/2;p.V=q
  def mv(s,ids,v):
    for i in ids:
      p=s.ps[i]
      if id(p) in s.own:k=np.unique(p.I);p.pr['P'][k]+=v;p.pr['dirty']=1
    s.upd(ids)
  def S(s,hs,v=None,far=None,more=.001):   # 整组移过去
    for h in hs:
      ids=s.mem(h);d=s.dr(h,v);dd=h['d']/1000 if not isinstance(h['d'],str) else 1;t=s.gap(ids,d,far or dd*1.7+.02);assert np.isfinite(t),(s.n,s.nm(h),'没打到',d,h['d']);s.mv(ids,d*(t+more));s.log.append(f'{s.nm(h)[0]} 移 {t*1000:.0f}')
  def E(s,ids,d,t,half=.5,join=.0015):   # 一头拉长 t
    d=np.array(d,float)
    for i in ids:
      p=s.ps[i];k=np.unique(p.I);X=p.pr['P'][k]@d;m=X>X.min()+(X.max()-X.min())*half;p.pr['P'][k[m]]+=d*(t+join);p.pr['dirty']=1;s.log.append(f'{p.name} 拉长 {t*1000:.0f}')
    s.upd(ids)
  def add(s,name,like,Q,node=None,near=False):
    pr=like.pr if node is None else next((r for r in s.order if r.get('node','').split('.')[0]==node and r.get('mat')==like.mat),None)
    if pr is None:pr=next(r for r in s.order if r.get('node','').split('.')[0]==node and r.get('mat')==('metal' if like.mat!='metal' else 'paint'))
    if not any(pr is r for r in s.prs):s.prs.append(pr)
    i=np.unique(like.I);C=np.median(like.pr['C'][i],0);C=np.r_[C,np.ones(4-len(C))] if len(C)<4 else C;ao=1.;P=[];N=[];U=[];I=[];o=len(pr['P']);cc=np.concatenate([np.array(q,float) for q in Q]).mean(0)
    for q in Q:
      q=np.array(q,float);v=np.cross(q[1]-q[0],q[2]-q[0]);v/=np.linalg.norm(v)
      if (q.mean(0)-cc)@v<0:q,v=q[::-1],-v
      a=int(abs(v).argmax());u=q[:,[2,1]] if a==0 else q[:,[0,2]] if a==1 else q[:,[0,1]];b=o+sum(map(len,P));P.append(q);N.append(np.tile(v,(len(q),1)));U.append(u);I+=[[b,b+k,b+k+1] for k in range(1,len(q)-1)]
    P=np.concatenate(P);U2=np.median(like.pr['UV2'][i],0) if like.pr['UV2'] is not None else np.zeros(2);U2=np.array([0.,U2[1]]);V0=pr['P'][i] if node is None else None
    if near:k=i[cKDTree(V0).query(P)[1]];C=like.pr['C'][k];C=C if C.shape[1]==4 else np.c_[C,np.ones(len(C))];U=[like.pr['UV'][k]]
    else:C=np.tile(C,(len(P),1))
    pr['P']=np.r_[pr['P'],P];pr['I']=np.r_[pr['I'],np.array(I)];pr.setdefault('add',[]).append(dict(NORMAL=np.concatenate(N),TEXCOORD_0=np.concatenate(U),TEXCOORD_1=np.tile(U2,(len(P),1)),COLOR_0=C));pr['dirty']=1;s.names.append([name,*[round(float(x),4) for x in P.min(0)],*[round(float(x),4) for x in P.max(0)]])
  def rod(s,name,like,a,b,r,n=8,node=None):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;u=np.cross(d,[0,1,0] if abs(d[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(d,u);c=[u*np.cos(t)*r+w*np.sin(t)*r for t in np.linspace(0,2*np.pi,n+1)[:-1]+np.pi/n];A=[a+x for x in c];Z=[b+x for x in c];s.add(name,like,[A,Z]+[[A[k],A[(k+1)%n],Z[(k+1)%n],Z[k]] for k in range(n)],node)
  def box(s,name,like,lo,hi,node=None):
    l,h=np.minimum(lo,hi),np.maximum(lo,hi);B=[(l[0],l[1],l[2]),(h[0],l[1],l[2]),(h[0],l[1],h[2]),(l[0],l[1],h[2])];T=[(x,h[1],z) for x,_,z in B];s.add(name,like,[B,T]+[[B[k],B[(k+1)%4],T[(k+1)%4],T[k]] for k in range(4)],node)
  def P(s,hs,n=1,r=None,v=None,far=None,name='小支架',node=None,mid=False,only=None,ends=.12,like=None,ins=.004):   # 加小支架
    for h in hs:
      ids=s.mem(h,False);d=s.dr(h,v);dd=h['d']/1000 if not isinstance(h['d'],str) else .5;fr=far or dd*1.8+.03;p=s.ps[h['j']];me=[h['j']] if only is None else only;no=set(s.mem(h));Q=s.pts(me,4000);lo,hi=Q.min(0),Q.max(0);e=d*fr
      t=s.nb(np.minimum(lo,lo+e)-.001,np.maximum(hi,hi+e)+.001,no);H=rays(Q,d,s.tri(t),fr);k=np.isfinite(H)&(H>dd*.3);assert k.any(),(s.n,s.nm(h),'没打到',d,h['d'])
      Q,H=Q[k],H[k];own=rays(Q+d*1e-4,d,s.tri(me),fr);g=own>H;Q,H=(Q[g],H[g]) if g.any() else (Q,H)
      sz=(hi-lo)*(np.abs(d)<.5);a=int(sz.argmax());b=int(np.argsort(sz)[1]);rr=r or float(np.clip(.38*sz[b],.005,.014))
      if mid:tg=[(lo+hi)/2];wt=np.where(np.abs(d)<.5,1,0)
      else:tg=[(lo+hi)/2+np.eye(3)[a]*(f-.5)*sz[a] for f in (np.linspace(ends,1-ends,n) if n>1 else [.5])];wt=np.ones(3)*.3;wt[a]=1
      for c in tg:
        m=int((((Q-c)*wt)**2).sum(1).argmin()) if n>1 or mid else int(np.lexsort((H,))[0]) if n==1 and not mid else 0
        if n==1 and not mid:
          q=np.flatnonzero(H<H.min()+.002);m=int(q[((Q[q]-Q[q].mean(0))**2).sum(1).argmin()])
        s.rod(name,like or p,Q[m]-d*ins,Q[m]+d*(H[m]+ins),rr,node=node)
      s.log.append(f'{s.nm(h)[0]} 加{name} {len(tg)}')
  def end(s):
    os.makedirs(A0[1]+'/模型',exist_ok=True);save(f'{A0[1]}/模型/{s.n}.glb',s.g,s.order);left=[h for h in s.h if h['nc'] not in s.done];return s.names,left
X,Y,Z=np.eye(3)
def closebow(b):   # 船头两边船壳中间有一条缝，从前面能看穿到船尾：补一条窄板
  from scipy.spatial import ConvexHull
  def hull(name,p,pts):
    h=ConvexHull(pts);b.add(name,p,[[pts[i] for i in t] for t in h.simplices],near=True)
  B0=[p for p in b.ps if p.node=='船身'];x1=max(p.hi[0] for p in B0);L=x1-min(p.lo[0] for p in B0);T=np.concatenate([p.pr['P'][p.I] for p in B0]);n=0
  for p in list(B0):
    if p.size[0]<.45*L or p.mat not in('paint','wood') or p.size[1]<.25 or p.size[2]<.3*(max(q.hi[2] for q in B0)):continue
    Tp=p.pr['P'][p.I]
    if p.lo[2]*p.hi[2]>=0:   # 左右各一件的船壳
      q=[x for x in B0 if x.name==p.name and x.mat==p.mat and np.abs(x.size-p.size).max()<.05 and np.abs(x.c*[1,1,-1]-p.c).max()<.05]
      if p.c[2]<0 or not q or p.name=='船边长木':continue
      Tp=np.r_[Tp,q[0].pr['P'][q[0].I]]
    E=[]
    for y in np.linspace(p.lo[1]+.01*p.size[1],p.hi[1]-5e-4,25):
      t=eng.cut(Tp,1,y).reshape(-1,2);l=t[t[:,1]>0];r=t[t[:,1]<0]
      if not len(l) or not len(r):E.append(None);continue
      i=l[l[:,0].argmax()];j=r[r[:,0].argmax()];g=i[1]-j[1]
      if not(.004<g<.26 and min(i[0],j[0])>x1-.3*L and abs(i[0]-j[0])<.06):E.append(None);continue
      c=np.array([max(i[0],j[0])+.3,y,0]);d=rays(c[None]+[[0,0,-.001],[0,0,.0015]],-X,T,40).min();E.append((i,j,y,d>.3+.08))
    K=[k for k in range(len(E)-1) if E[k] and E[k+1] and (E[k][3] or E[k+1][3])]
    m0=len(b.names)
    for k in K:
      P=[]
      for i,j,y,_ in(E[k],E[k+1]):
        x=min(i[0],j[0])
        for z in((i[1],j[1])):s_=np.sign(z);y_=y+(.018 if b.n=='小叶镇_划桨小船' and k==K[-1] and y==E[k+1][2] else 0);P+=[(x-.001,y_,z+s_*.002),(x-.012,y_,z+s_*.002)]
      hull('船头封板',p,np.array(P));n+=1
    u=b.names[m0:];del b.names[m0:];g_=[]
    for w in u:
      if g_ and abs(g_[-1][5]-w[2])<2e-3:g_[-1]=['船头封板',*np.minimum(g_[-1][1:4],w[1:4]).tolist(),*np.maximum(g_[-1][4:],w[4:]).tolist()]
      else:g_.append(w)
    b.names+=g_
  g=[p for p in B0 if p.name=='船边长木' and p.hi[0]>x1-.3];cap=[]
  for s in(-1,1):
    q=[p for p in g if np.sign(p.c[2])==s and p.size[0]>.6*L];
    if q:p=max(q,key=lambda p:p.hi[1]);V=p.V;e=V[V[:,0]>p.hi[0]-.16];cap.append((p,e[np.abs(e[:,2]).argsort()][:0] if 0 else e))
  if len(cap)==2 and n:
    (p,a),(q,c)=cap;za=a[:,2].max();zc=c[:,2].min();gap=zc-za
    if .03<gap<.3:
      ia=a[a[:,2]>za-.012];ic=c[c[:,2]<zc+.012];P=np.r_[ia,ic]
      if len(P)>=6 and np.ptp(P,axis=0).min()>.005:hull('船头封木',p,P)
  if n:b.log.append(f'船头缝补上 {n} 段')
def ring(b,a='漆件'):
  if b.n=='共用_救援船':b.S(b.cl('布和垫子'),far=.05)
  ring_(b,a)
def ring_(b,a='漆件'):b.S(b.cl(a,c=lambda p:.6<p.size[0]<.85 and .6<p.size[1]<.85 and p.size[2]<.2))   # 救生圈贴到栏杆
def radar(b):b.P(b.cl('漆板条',c=lambda p:p.size[2]>1.3),r=.022,name='雷达支臂')
def handle(b,n):b.P(b.cl(n,c=lambda p:p.size[1]>.25),2,r=.007,name='拉手脚',ends=.08)
def axle(b,node,c,r,zs,like):b.rod('轴',like,(c[0],c[1],zs[0]),(c[0],c[1],zs[1]),r,12,node)
def thru(b,h,r):   # 滚筒两头的轴，接到两边的座
  p=b.ps[h['j']];c=p.c;ids=set(b.mem(h));e=[]
  for s in(-1,1):
    k=b.nb(np.minimum(c,c+[0,0,s*1.2])-.02,np.maximum(c,c+[0,0,s*1.2])+.02,ids);e.append(rays(c[None],Z*s,b.tri(k),1.2)[0]);assert e[-1]<1.2,(b.n,s);like=b.ps[h['i']]
  b.rod('滚筒轴',like,c-[0,0,e[0]+.01],c+[0,0,e[1]+.01],r,12)
def dock(b,ids,d,far=.3,half=.5):   # 一头拉长到碰到别的
  for i in ids:
    t=b.gap([i],np.array(d,float),far);assert np.isfinite(t),(b.n,b.ps[i].name);b.E([i],d,t,half)
def panel(b):   # 门的下半块往上接到两边的竖框
  for p in [p for p in b.ps if p.node in('门_左','门_右','门_后','门_驾驶室') and p.mat=='paint' and .4<p.size[1]<1.3 and min(np.sort(p.size)[1:])>.5]:
    i=b.ps.index(p);t=b.gap([i],Y,.06)
    if .003<t<.06:b.E([i],Y,t)
def xdl(b):
  radar(b);ring(b)
  for n in('门_右','门_左'):   # 里面的把手压平，滑的时候才不插进墙
    for h in b.cl(n+'·金属件',n=2):
      p=b.ps[h['j']];d=max((q for q in b.ps if q.node==n and q.mat=='paint'),key=lambda q:q.size[1]);s=np.sign(p.c[2])
      if abs(p.c[2])<abs(d.c[2]):
        w=max((q for q in b.ps if q.node==n and q.mat=='paint' and q.lo[0]<p.c[0]<q.hi[0] and q.lo[1]<p.c[1]<q.hi[1]),key=lambda q:-q.size[0]);f=w.lo[2] if s>0 else w.hi[2];k=np.unique(p.I);z=p.pr['P'][k,2];t=(z-z.min())/(z.max()-z.min());p.pr['P'][k,2]=(f-.010+t*.0115) if s>0 else (f-.0015+t*.0115);p.pr['dirty']=1;b.log.append('里面把手压平')
      else:b.P([h],2,r=.007,name='拉手脚',ends=.08)
  for n in('门_后','门_驾驶室'):handle(b,n+'·金属件')
  legs=[i for i,p in enumerate(b.ps) if p.name=='漆立柱' and abs(p.size[1]-.37)<.005];seat=[i for i,p in enumerate(b.ps) if p.name=='平木板' and abs(p.size[0]-.4)<.01 and p.size[2]>1.2];back=[i for i,p in enumerate(b.ps) if p.name=='竖木板' and abs(p.size[1]-.411)<.01];assert (len(legs),len(seat),len(back))==(16,8,8),(len(legs),len(seat),len(back))
  for i in legs:b.E([i],Y,.005);b.E([i],-Y,.005)
  for i in back:
    p=b.ps[i];q=b.ps[min(seat,key=lambda j:np.abs(b.ps[j].c-p.c).sum())];s=np.sign(q.c[0]-p.c[0]);yb=q.c[1]
    for z in(p.lo[2]+.16,p.hi[2]-.16):b.box('靠背铁',b.ps[legs[0]],(p.c[0]-.008,yb-.012,z-.018),(p.c[0]+.008,p.lo[1]+.06,z+.018));e=q.lo[0] if s>0 else q.hi[0];b.box('靠背铁',b.ps[legs[0]],(p.c[0]-s*.008,yb-.012,z-.018),(e+s*.02,yb+.004,z+.018))
  for h in b.h:
    if b.nm(h)[0] in('竖木板','平木板') or b.nm(h)[0]=='漆立柱':b.done.add(h['nc'])
  for p in [p for p in b.ps if p.node.startswith('门_') and p.mat=='paint' and p.size[1]<.2 and p.c[1]>3.3]:
    i=b.ps.index(p);t=b.gap([i],-Y,.05)
    if .003<t<.05:b.E([i],-Y,t)
  panel(b)
  for h in b.h:
    if b.nm(h)[0][:2]=='门_':b.done.add(h['nc'])
  b.P(b.cl('金属横杆','舱室'),3,r=.012,name='门轨座')
  h=b.cl('里面·布和绳');dock(b,[x['j'] for x in h],-Y,.05)
def tug(b):
  radar(b);b.S(b.cl('漆件','船壳'),v=-Y,far=.06);b.S(b.cl('布和垫子'))
  for h in b.cl('漆件','漆件',lambda p:p.size[2]>1 or p.size[0]>1):thru(b,h,.07)
def fire(b):
  radar(b)
  for h in b.cl('金属立杆'):
    L=[i for i in b.mem(h,False) if b.ps[i].name=='金属立杆' and b.ps[i].size[1]>.5];y=min(b.ps[i].lo[1] for i in L)
    for i in L:
      t=b.gap([i],-Y,.09,no=b.mate(i))
      if .003<t<.09:b.E([i],-Y,t)
  for k in(0,1,2):
    h=b.cl(f'水炮_{k}·金属件')[0];p=b.ps[h['j']];q=next(x for x in b.ps if x.node==f'水炮_{k}' and x.mat=='paint');c=p.c;V=p.V-c;e=np.linalg.svd(V,full_matrices=False)[2];R=np.median(np.linalg.norm(V,axis=1));a=np.array([0,1,0]);a=a-(a@e[2])*e[2];a/=np.linalg.norm(a);w=np.cross(e[2],a)
    for t in(a,-a,w,-w):b.rod('手轮辐',p,c+t*R,c+t*.04,.009,6)
    for s in b.ps:
      pass
def gold(b):   # 没用
  pass
def cargo(b):
  radar(b);b.S(b.cl('漆件',c=lambda p:abs(p.size[1]-1.11)<.02 and p.size[0]<.7,n=8),v=-Y,far=1.2)
def barge(b):
  radar(b)
  for h in b.h:
    if b.nm(h)[0]=='竖木板':b.done.add(h['nc'])
  for p in [p for p in b.ps if p.name=='漆件' and p.c[0]<-12 and p.size[1]>1.5]:
    i=b.ps.index(p);t=b.gap([i],-Y,.05,no=b.mate(i))
    if .003<t<.05:b.E([i],-Y,t)
  like=None
  for p in [p for p in b.ps if p.name in('布和绳件',) and p.size[0]<.06 and p.size[1]>.2]:   # 轮胎的绳，上头接到甲板边
    V=p.V;top=V[V[:,1]>p.hi[1]-.03].mean(0);s=np.sign(p.c[2]);dk=max((q for q in b.ps if q.name=='甲板'),key=lambda q:q.size[0]);e=np.array([top[0],dk.hi[1]-.012,s*(dk.hi[2]-.02)]);b.rod('系绳',p,top,e,min(p.size[0]/2,.014),6)
def trawl(b):
  b.S(b.cl('漆件','长木板',lambda p:p.size[1]<.3));b.S(b.cl('漆件','平板',lambda p:p.size[1]<.3))
  b.S(b.cl('灯','肋骨和横撑'));b.S(b.cl('漆件','金属件'))
  dr=[p for p in b.ps if p.node=='网鼓' and p.name=='网鼓·漆件' and p.size[0]>1.2 and p.size[2]<.1];assert len(dr)==2;st=[i for i,p in enumerate(b.ps) if p.name=='漆件' and abs(p.size[0]-.382)<.01 and abs(p.size[1]-.785)<.01];assert len(st)==2;dock(b,st,-Y,.05);b.cl('漆件','长木板',lambda p:abs(p.size[1]-.785)<.02)
  c=dr[0].c;zs=sorted([b.ps[st[0]].c[2],b.ps[st[1]].c[2]]);axle(b,'网鼓',c,.045,zs,dr[0])
  h=b.cl('漆件','漆件',lambda p:.8<p.size[2]<1)[0];thru(b,h,.05)
  h=b.cl('竖木板',c=lambda p:p.size[0]<.06)[0];p=b.ps[h['j']];c=p.c;R=p.size[1]/2-.012;m=next(q for q in b.ps if q.mat=='metal' and q.node=='船身')
  for a in np.pi*np.array([.5,7/6,11/6]):b.rod('舵轮辐',p,c,c+np.array([0,np.sin(a)*R,np.cos(a)*R]),.009,6)
  for dy in np.arange(0,.25,.02):
    o=c-[0,dy,0];k=b.nb(o-.02,o+[.5,.02,.02],{h['j']});t=rays(o[None],X,b.tri(k),.5)[0] if k else np.inf
    if t<.5:break
  assert t<.5;b.rod('舵轮轴',m,c-[.012,0,0],o-[0,.02,0]+[t+.01,0,0],.018,10)
  for q in [q for q in b.ps if q.name=='金属件' and abs(q.size[1]-.285)<.01 and q.size[0]<.1]:
    i=b.ps.index(q);dock(b,[i],Y,.08,.6);dock(b,[i],-Y,.04,.6)
  for h in b.h:
    if b.nm(h)[0] in('金属件','布和垫子'):b.done.add(h['nc'])
  rp=[p for p in b.ps if p.name=='布和垫子' and p.size[1]>1];wh=[p for p in b.ps if p.name=='金属件' and abs(p.size[0]-.299)<.01 and abs(p.size[2]-.1)<.01]
  for p in rp:
    w=min(wh,key=lambda q:np.abs(q.c-p.c).sum());V=p.V;e=V[np.linalg.norm(V-w.c,axis=1)<np.linalg.norm(V-w.c,axis=1).min()+.01].mean(0);d=w.c-e;b.rod('网绳头',p,e,e+d*(1-.10/np.linalg.norm(d)),.011,6)
  b.S(b.cl('漆条','竖板'));[b.done.add(h['nc']) for h in b.h if b.nm(h)[0]=='漆条']
  for h in [h for h in b.h if b.nm(h)[0]=='网鼓·漆件']:b.done.add(h['nc'])
  for h in [h for h in b.h if b.nm(h)[0]=='竖板' and h['d']>50]:   # 雨刮贴到玻璃
    ids=b.mem(h);n=b.ps[h['i']];T=n.pr['P'][n.I];m=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);m=m[np.linalg.norm(m,axis=1).argmax()];m/=np.linalg.norm(m);m*=np.sign(m@h['v']);Q=b.pts(ids);o=T.reshape(-1,3);b.mv(ids,m*(((o@m).min()-Q@m).min()+.001));b.log.append('雨刮 移 %.0f'%(1000*((o@m).min()-Q@m).min()))
  for h in [h for h in b.h if b.nm(h)[0]=='平板']:b.P([h],r=.03,mid=True,name='雷达座')
  for h in [h for h in b.h if h['nc'] not in b.done and b.nm(h)[0]=='漆件']:b.S([h])
def ice(b):
  b.S(b.cl('肋骨和横撑'));b.S(b.cl('漆件','舱室',lambda p:p.c[1]<1.5))
  b.S(b.cl('漆件','长木板'));b.S(b.cl('漆件','漆件'));h=b.cl('漆件','舱室',lambda p:p.c[1]>1.5)[0];p=next(q for q in b.ps if q.name=='漆件' and q.size[1]>.9 and abs(q.size[0]-.279)<.01)
  for y in(p.lo[1]+.18,p.hi[1]-.35):
    b.rod('烟囱箍',p,(p.c[0]+.1,y,p.c[2]),(p.hi[0]+.06,y,p.c[2]),.016,8)
def sail(b):
  b.S(b.cl('木条'));b.S(b.cl('小金属件'),v=-Y,far=.12);b.S(b.cl('金属件'),v=-Y,far=.06);mast=next(p for p in b.ps if p.name=='桅杆' and p.size[1]>4)
  p=max((q for q in b.ps if q.node=='帆杆' and q.mat=='wood'),key=lambda q:q.size[0]);V=p.V;e=V[V[:,0]>p.hi[0]-.02].mean(0);b.rod('帆杆叉',p,e-[.02,0,0],(mast.c[0]-.02,e[1],mast.c[2]),.02,8);b.cl('帆杆·木件')
  s=max((q for q in b.ps if q.node=='主帆'),key=lambda q:q.size[1]);h=b.cl('主帆·布和绳')[0];V=s.V;lf=next((q for q in b.ps if q.node=='主帆' and q.size[1]>3 and q.size[0]<.05),s)
  for y in np.linspace(lf.lo[1]+.12,lf.hi[1]-.12,6):
    k=lf.V[np.abs(lf.V[:,1]-y).argmin()];b.rod('帆绳圈',lf,(lf.c[0],y,lf.c[2]),(mast.c[0]-.0,y,mast.c[2]),.008,6)
def lamp(b):
  b.S(b.cl('平木板'),v=-Y,far=.04)
  b.S(b.cl('平板'));b.S(b.cl('小金属件'),v=-Y,far=.03);b.S(b.cl('绳'));b.S(b.cl('挂灯的长杆·木件'),v=-Y,far=.03)
  for h in b.cl('金属件'):
    i=max(b.mem(h,False),key=lambda i:b.ps[i].size[1]);t=b.gap([i],-Y,.4,no=b.mem(h));print(b.n,'叉脚',t,b.ps[i].lo)
    if np.isfinite(t):b.E([i],-Y,t)
  h=b.cl('木条')[0];b.P([h],2,r=.014,name='横木座',ends=.2);r=next(q for q in b.ps if q.node=='舵' and q.size[1]>.6);like=next(q for q in b.ps if q.mat=='metal' and q.node=='船身')
  k=0;ok=[]
  for y in np.linspace(r.lo[1]+.05,r.hi[1]-.05,14):
    c=np.array([r.hi[0]-.03,y,r.c[2]]);n=[i for i in b.nb(c-.02,c+[.6,.02,.02],{b.ps.index(r)}) if b.ps[i].node!='舵'];d=rays(c[None],X,b.tri(n),.6)[0] if n else np.inf
    if d<.4:ok.append((c,d))
  print(b.n,'舵',[round(d,3) for _,d in ok])
  for c,d in (ok[0],ok[-1]):b.rod('舵扣',like,c,c+[d+.01,0,0],.014,8,'船身')
  b.cl('舵·漆件')
def swan(b):
  h=b.cl('方向把·金属件')[0];p=b.ps[h['j']];V=p.V;e=V[V[:,1]<p.lo[1]+.02].mean(0);t=b.nb(e-[.03,.4,.03],e+.03,set(b.mem(h)));d=rays(e[None],-Y,b.tri(t),.4)[0];b.rod('方向把脚',p,e+[0,.02,0],e-[0,d+.01,0],.016,8)
  for h in b.cl('小漆件'):
    s=np.sign(b.ps[h['j']].c[2]);c=np.array([.2,.3,0.]);m=[b.ps[i] for i in b.mem(h)];q=min(m,key=lambda q:np.linalg.norm((q.c-c)[:2])) ;ze=max(s*x for r in m for x in (r.lo[2],r.hi[2]));like=next(r for r in b.ps if r.node=='脚踏' and r.mat=='metal')
    zi=[r for r in b.ps if r.node=='脚踏' and r.mat=='metal' and np.linalg.norm((r.c-c)[:2])<.04];z0=max(s*x for r in zi for x in(r.lo[2],r.hi[2])) if zi else 0;print(b.n,'脚踏轴',z0,ze);t=b.tri(b.nb(c+[-.02,-.02,min(s*ze,s*(ze+.5))],c+[.02,.02,max(s*ze,s*(ze+.5))],set(b.mem(h))));d=rays(np.array([[c[0],c[1],s*z0]]),Z*s,t,.6)[0];print(d)
    b.rod('脚踏轴',like,[c[0],c[1],s*(z0-.02)],[c[0],c[1],s*(z0+d+.01)],.014,8)
def rowb(b):
  b.S(b.cl('布和绳件'),v=-Y,far=.1);b.S(b.cl('绳'),v=-Y,far=.06);h=b.cl('坐垫·布和绳')[0];print(b.n,h['v']*1000);b.S([h],v=h['v'],far=.1)
def hana(b):
  b.S(b.cl('布和垫子','长木板'));b.S(b.cl('布和垫子',c=lambda p:p.size[0]<.6),v=-Y,far=.12)
  L=[i for i,p in enumerate(b.ps) if p.node=='灯笼' and p.mat=='paint' and p.size[1]>.1 and p.size[0]<.03];assert len(L)==14,len(L)
  for i in L:
    t=b.gap([i],Y,.08)
    if .003<t<.08:b.E([i],Y,t,.5)
  for h in b.h:
    if b.nm(h)[0]=='灯笼·漆件':b.done.add(h['nc'])
  h=b.cl('橹·木件')[0];like=next(p for p in b.ps if p.node=='船身' and p.mat=='wood');b.P([h],r=.018,node='船身',name='橹桩',v=h['v'])
def raft(b):
  L=[i for i,p in enumerate(b.ps) if p.name=='木板条' and p.size[2]>3];assert len(L)>15,len(L)
  for i in L:b.E([i],-Y,.0052,join=.001)
  b.S(b.cl('木立柱'),v=-Y,far=.04)
  for h in b.h:
    if b.nm(h)[0]=='木板条':b.done.add(h['nc'])
  b.S(b.cl('扎竹的绳','木板条',lambda p:p.size[1]>.2),v=-Y,far=.03)
def tiller(b,node='舵柄'):   # 舵柄前头和舵接上
  h=b.cl('舵柄·木件')[0];t=[p for p in b.ps if p.node=='舵柄'];lo,hi=bb(t);r=[p for p in b.ps if p.node=='舵'];return h,t,r
def salt(b):
  h,t,r=tiller(b);p=max(t,key=lambda p:p.size[0]);q=max((x for x in t if x is not p),key=lambda x:x.size[1]);print(b.n,p.lo,p.hi,q.lo,q.hi);V=p.V;e=V[V[:,0]<p.lo[0]+.03].mean(0);W=q.V;f=W[W[:,1]>q.hi[1]-.03].mean(0);b.rod('舵柄销',p,e,f,.03,8)
  b.S(b.cl('木件'),v=-Y,far=.4)
def yard(b):
  b.S(b.cl('船边长木'),v=-Y,far=.02)
  for h in b.cl('竖木板','竖木板'):
    d=b.dr(h);b.S([h],far=.04)
  for h in b.h:
    if h['nc'] in b.done:continue
    a=b.nm(h)[0];p=b.ps[h['j']]
    if a=='撑木':b.done.add(h['nc']);continue
    if a=='竖木板':   # 斜撑，顺着自己的方向接到船身
      V=p.V;c=V.mean(0);e=np.linalg.svd(V-c,full_matrices=False)[2][0];e*=np.sign(e[1]);x=V@e;top=V[x>x.max()-.02].mean(0);t=b.nb(top-[.3,.1,.3],top+[.3,.5,.3],set(b.mem(h)));d=rays(top[None],e,b.tri(t),.5)[0]
      if not np.isfinite(d):d=min(rays(top[None]+k,e,b.tri(t),.5)[0] for k in np.r_[np.eye(3),-np.eye(3)]*.04)
      print(b.n,'斜撑',d);R=np.median(np.linalg.norm((V-c)-np.outer((V-c)@e,e),axis=1));b.done.add(h['nc'])
      if np.isfinite(d) and d<.35:b.rod('斜撑头',p,top-e*.05,top+e*(d+.01),R*.92,8)
      else:print('  没接',p.c)
    if a=='木板条':
      ids=b.mem(h);i=max(ids,key=lambda i:b.ps[i].hi[1]);t=b.gap([i],Y,.15,no=ids);b.E([i],Y,t);b.done.add(h['nc'])
def wind_(b):
  b.S(b.cl('布和垫子'),v=-Y,far=.04);hs=b.cl('绳');b.S(hs,far=.08)
  h,t,r=tiller(b);p=max(t,key=lambda p:p.size[0]);q=max(r,key=lambda x:x.size[1]);V=p.V;e=V[V[:,0]<p.lo[0]+.03].mean(0);b.rod('舵柄头',p,e+[.01,0,0],(q.hi[0]-.05,min(q.hi[1]-.02,e[1]),q.c[2]),.03,8);print(b.n,e,q.lo,q.hi)
  if e[1]>q.hi[1]:b.rod('舵柄头',p,(q.hi[0]-.05,q.hi[1]-.06,q.c[2]),(q.hi[0]-.05,e[1]+.03,q.c[2]),.03,8)
def lake(b):b.S(b.cl('木件'));b.S(b.cl('布和绳件',c=lambda p:p.size[1]<.1),v=-Y,far=.06);h=b.cl('桨·木件')[0];b.S([h],v=h['v'],far=.12);[b.done.add(h['nc']) for h in b.h if b.nm(h)[0][:2]=='抄网'];b.P(b.cl('灯·金属件'),r=.007,name='灯钩')
def sea(b):b.S(b.cl('漆件'));b.S(b.cl('布和绳件'),v=-Y,far=.1)
def ferry(b):
  panel(b)
  radar(b);ring(b);handle(b,'门_右·金属件');handle(b,'门_左·金属件')
  for p in [p for p in b.ps if p.name=='漆立柱' and p.size[1]>.8 and p.node=='船身']:
    i=b.ps.index(p);t=b.gap([i],-Y,.05,no=b.mate(i))
    if .003<t<.05:b.E([i],-Y,t)
  b.cl('漆立柱')
  for p in [p for p in b.ps if p.name=='竖板' and abs(p.size[1]-2.043)<.01]:z=np.sign(p.c[2])*3.05;b.rod('吊艇绳',p,(p.c[0],9.70,z),(p.c[0],9.35,z),.016,6)   # 吊艇架到救生艇
  like=next(p for p in b.ps if p.mat=='metal' and p.node=='船身') if any(p.mat=='metal' and p.node=='船身' for p in b.ps) else b.ps[[p.name for p in b.ps].index('漆立柱')]
  for z in(-2.1,0.,2.1):   # 跳板的铰链
    o=np.array([-16.74,2.59,z]);k=[i for i in b.nb(o-.03,o+[.6,.03,.03],set()) if b.ps[i].node=='船身'];d=rays(o[None],X,b.tri(k),.6)[0];print(b.n,'铰链',z,d);assert d<.6;b.rod('跳板铰链',like,o-[0,0,.16],o+[0,0,.16],.035,10);b.rod('跳板铰链座',like,o,o+[d+.01,0,0],.03,8)
  b.cl('门_跳板·漆件')
def t(b):pass
def own(b,a,c=None,pb=None):
  r=[h for h in b.h if id(b.ps[h['j']]) in b.own and b.nm(h)[0]==a and (pb is None or b.nm(h)[1]==pb) and (c is None or c(b.ps[h['j']]))];[b.done.add(h['nc']) for h in r]
  if not r:print('没找到',a)
  return r
def T(f,*a,**k):
  try:f(*a,**k)
  except AssertionError as e:print('没做成',e)
def shaft(b,h,r,far=.6):   # 舵轮的轴：顺着轮子的正中接到台子
  p=max((b.ps[i] for i in b.mem(h,False)),key=lambda q:q.size[1]);V=p.V;c=p.c;e=np.linalg.svd(V-V.mean(0),full_matrices=False)[2][2];g=[]
  for d in(e,-e):
    k=b.nb(np.minimum(c,c+d*far)-.03,np.maximum(c,c+d*far)+.03,set(b.mem(h)))
    for dy in(0,.04,.08,.12):g.append((rays((c-[0,dy,0])[None],d,b.tri(k),far)[0] if k else np.inf,dy,d))
  t,dy,d=min(g,key=lambda x:(x[0]==np.inf,x[1],x[0]));assert t<far,'舵轮';print(b.n,'舵轮轴',t,dy,d.round(2));b.rod('舵轮轴',p,c-d*.01,c-[0,dy,0]+d*(t+.01),r,10)
def xdn(b):
  for h in sorted(own(b,'布和垫子'),key=lambda h:h['d']):T(b.S,[h],v=-Y,far=.06)
  for h in own(b,'木件'):T(b.P,[h],r=.012,v=h['v'],name='扶手脚',far=.2)
  for h in own(b,'漆件',lambda p:p.size[1]>.3):T(b.P,[h],r=.012,v=h['v'],name='灭火器座',far=.2)
  for h in own(b,'木条'):T(b.S,[h])
  for h in own(b,'金属件',lambda p:p.c[1]>4):T(shaft,b,h,.03)
def bus_in(b):
  T(b.S,own(b,'灯',lambda p:p.size[0]>5),v=Y,far=.05)
  for h in own(b,'灯',lambda p:p.size[0]<.5)+own(b,'竖板')+own(b,'布和绳件'):T(b.S,[h],v=-Y,far=.06)
  for h in own(b,'布和垫子',lambda p:p.size[1]<.5):T(b.S,[h],v=-X,far=.06)
  for h in own(b,'布和垫子',lambda p:p.size[1]>=.5):T(b.S,[h],v=-Y,far=.06)
  for h in own(b,'动_舵轮·漆件'):T(shaft,b,h,.022)
def big(b):
  for h in own(b,'木板条'):
    i=h['j'];[b.E([i],s*Z,t) for s in(-1,1) for t in [b.gap([i],s*Z,.05)] if .003<t<.05]
  for h in own(b,'金属横杆',lambda p:p.size[0]>2):T(b.P,[h],4,r=.012,name='踏脚杆座')
  for h in own(b,'灯',lambda p:p.size[0]>.8):T(b.P,[h],2,r=.008,v=Y,name='灯吊杆',far=.12)
  for h in own(b,'漆件',lambda p:p.size[1]>.4):T(b.P,[h],r=.014,name='灭火器座',far=.25)
  for h in own(b,'金属横杆',lambda p:p.size[0]<1)+own(b,'橡胶件'):T(b.P,[h],r=.012,v=-Y,name='车把杆' if b.nm(h)[0]!='橡胶件' else '车座杆',far=.2)
  for h in own(b,'灯',lambda p:p.size[0]<.5 and p.c[1]>7):   # 灯笼上口横一根细铁，穿过吊线
    m=b.mem(h,False);c=b.ps[h['i']];y=c.lo[1]+.006;V=np.concatenate([b.ps[i].V for i in m]);hi=V[:,1].max();y=c.lo[1]+.001;r=V[abs(V[:,1]-hi)<.02];R=np.hypot(r[:,0]-c.c[0],r[:,2]-c.c[2]).min();print('灯笼',c.lo.round(3),round(hi,3),round(y,3),round(R,3));b.rod('灯笼架',c,(c.c[0]-R-.006,y,c.c[2]),(c.c[0]+R+.006,y,c.c[2]),.005,6)
  for h in own(b,'灯',lambda p:p.size[0]<.5 and p.c[1]<7):T(b.P,[h],r=.006,v=h['v'],far=.3,name='灯罩架')
  for h in own(b,'布和绳件')+own(b,'漆件',lambda p:p.size[1]<.1 and p.size[2]<.3):T(b.S,[h],v=-Y,far=.04)
def bus(b):
  T(b.S,own(b,'平板',lambda p:p.size[0]>1.6),v=-Y,far=.05)
  for h in own(b,'金属长条'):T(b.S,[h],v=h['v']*[0,0,1],far=.06)
  for h in own(b,'灯',lambda p:p.c[0]>8):T(b.P,[h],r=.02,v=Y,far=.3,name='灯座')
  for p in [p for p in b.ps if p.node.startswith('门_船尾') and p.mat=='paint' and p.size[2]>.5]:   # 上下横框接到竖框和玻璃
    i=b.ps.index(p);d=Y if p.c[1]<2.5 else -Y;t=b.gap([i],d,.05)
    if .003<t<.05:b.E([i],d,t)
  for h in b.h:
    a=b.nm(h)[0];p=b.ps[h['j']]
    if h['nc'] not in b.done:print(b.nm(h),h['d'],(h['v']*1000).round(),p.c.round(2),p.size.round(2))
JOB={'共用_小渡轮_里面':xdn,'星川_水上巴士_里面':bus_in,'共用_渡轮_里面':big,'星川_水上巴士':bus,'共用_小渡轮':xdl,'共用_拖船':tug,'共用_消防船':fire,'共用_救援船':ring,'共用_货轮':cargo,'共用_驳船':barge,'北角渔港_拖网渔船':trawl,'极光湾_冰海渔船':ice,'旧城区_木帆船':sail,'灯河港_点灯人的船':lamp,'小叶镇_天鹅船':swan,'小叶镇_划桨小船':rowb,'樱花小镇_赏花船':hana,'渡口村_竹排':raft,'盐湾_运盐帆船':salt,'西湾村_正在造的船':yard,'风渡村_帆船':wind_,'湖尾村_小渔船':lake,'海边小镇_小渔船':sea,'共用_渡轮':ferry}
def run(n):
  import io,contextlib,traceback
  b=B(n);f=io.StringIO()
  with contextlib.redirect_stdout(f):
    try:JOB.get(n,lambda b:0)(b);0 if n[-3:]=='_里面' or '竹排' in n or '正在造' in n or '赏花船' in n else closebow(b);nm,left=b.end()
    except Exception:return n,[],f.getvalue()+traceback.format_exc()[-900:],None,None
  return n,nm,f.getvalue(),b.log,[(b.nm(h),h['d'],b.ps[h['j']].c.round(2).tolist()) for h in left]
if _n0=='__main__':
  from multiprocessing import Pool
  ns=[n for n in [os.path.basename(f)[:-4] for f in sorted(glob.glob(A0[0]+'/模型/*.glb'),key=os.path.getsize)] if (n in JOB or n[-3:]!='_里面') and not A0[2:] or n in A0[2:]];D=json.load(open('boatadds.json')) if os.path.exists('boatadds.json') else {}
  with Pool(4) as Q:
    for n,nm,o,lg,left in Q.imap_unordered(run,ns):
      D[n]=nm;C={}
      for l in lg or []:C[l]=C.get(l,0)+1
      print('##',n,'加',len(nm),'；'.join(f'{k}×{v}' for k,v in C.items())[:700]);print(o[:1500],end='');print('   剩',left[:8] if left else left,flush=True)
  json.dump(D,open('boatadds.json','w'),ensure_ascii=False)
