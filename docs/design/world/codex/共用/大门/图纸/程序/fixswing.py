# 大门第二轮：python3 fixswing.py 旧模型夹 新模型夹 [名字…]   （2027-01-01，用户说「都修好」）
# 1 对开的门：木门的合页换到院子这面（门往院子里开），轴放在柱子外面；铁门、竹门、帆布门的轴套留在柱子上，门绕自己的边杆转
# 2 石柱顶中间补平；3 灯河港推拉门的把手收浅
import sys,os,json,glob,struct,eng,numpy as np
A0=sys.argv[1:];sys.argv=[sys.argv[0]];import gates;sys.argv+=A0
IN=.0008   # 贴住：压进去不到一毫米
def read(f):
  g=eng.Glb(f);M=[]
  for n in g.j['nodes']:
    assert set(n)<={'mesh','name','translation'}
    for p in(g.j['meshes'][n['mesh']]['primitives'] if 'mesh' in n else []):
     a=p['attributes'];C=a['COLOR_1'] if 'COLOR_1' in a else a['COLOR_0']
     M.append(dict(node=n['name'],t=np.array(n.get('translation',[0,0,0]),float),mi=p['material'],mat=g.j['materials'][p['material']]['name'],P=g.acc(a['POSITION']).astype(float),N=g.acc(a['NORMAL']).copy(),UV=g.acc(a['TEXCOORD_0']).copy(),C=np.round(g.acc(C)*65535).astype('<u2'),I=g.acc(p['indices']).ravel().astype(int),it=g.j['accessors'][p['indices']]['componentType']))
  return g,M
def write(f,g,M):
  bn=bytearray();acc=[];views=[];J=json.loads(json.dumps(g.j))
  def put(d,ct,n,t,tg,ex={}):
    views.append(dict(buffer=0,byteOffset=len(bn),byteLength=len(d),target=tg));bn.extend(d);bn.extend(b'\0'*(-len(bn)%4));acc.append(dict(bufferView=len(views)-1,componentType=ct,count=n,type=t,**ex));return len(acc)-1
  k=0
  for n in J['nodes']:
   for q in(J['meshes'][n['mesh']]['primitives'] if 'mesh' in n else []):
    m=M[k];k+=1;P=m['P'].astype('<f4');it=5125 if len(P)>65535 else m['it']
    q['attributes']=dict(POSITION=put(P.tobytes(),5126,len(P),'VEC3',34962,dict(min=[float(x) for x in P.min(0)],max=[float(x) for x in P.max(0)])),NORMAL=put(m['N'].astype('<f4').tobytes(),5126,len(P),'VEC3',34962),TEXCOORD_0=put(m['UV'].astype('<f4').tobytes(),5126,len(P),'VEC2',34962),COLOR_0=put(m['C'].astype('<u2').tobytes(),5123,len(P),'VEC4',34962,dict(normalized=True)))
    q['indices']=put(m['I'].astype('<'+eng.CT[it]).tobytes(),it,len(m['I']),'SCALAR',34963)
  J['accessors']=acc;J['bufferViews']=views;J['buffers']=[dict(byteLength=len(bn))];j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
  open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bytes(bn))
def zmap(T,box,st,top):   # 一格一格看：这一点上最前（或最后）的面在哪里
  x0,x1,y0,y1=box;nx,ny=int((x1-x0)/st)+1,int((y1-y0)/st)+1;Z=np.full((ny,nx),-9. if top else 9.);X=x0+(np.arange(nx)+.5)*st;Y=y0+(np.arange(ny)+.5)*st
  lo,hi=T.min(1),T.max(1);T=T[(lo[:,0]<x1)&(hi[:,0]>x0)&(lo[:,1]<y1)&(hi[:,1]>y0)]
  for a,b,c in T:
    d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-12:continue
    i0,i1=[int(np.clip(v,0,nx)) for v in((min(a[0],b[0],c[0])-x0)/st-1,(max(a[0],b[0],c[0])-x0)/st+1)];j0,j1=[int(np.clip(v,0,ny)) for v in((min(a[1],b[1],c[1])-y0)/st-1,(max(a[1],b[1],c[1])-y0)/st+1)]
    if i1<=i0 or j1<=j0:continue
    x,y=np.meshgrid(X[i0:i1],Y[j0:j1]);u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d;v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d;k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);S=Z[j0:j1,i0:i1];S[k]=np.maximum(S[k],z[k]) if top else np.minimum(S[k],z[k])
  return Z
tri=lambda p:p.pr['P'][p.I]
def gap(p,W,sg):   # 沿 Z 往门板走多远碰到（sg=1：铁件在街这面）
  b=(p.lo[0],p.hi[0],p.lo[1],p.hi[1]);T=tri(p);w=np.concatenate([tri(q) for q in W]);st=max(.0015,min(.004,min(p.size[:2])/6))
  a=zmap(T,b,st,sg<0);c=zmap(w,b,st,sg>0);k=(abs(a)<5)&(abs(c)<5)
  return ((a-c)*sg)[k].min() if k.any() else None

R=.013
def one(f,out):
  n=os.path.basename(f)[:-4];g,M=read(f);ps=gates.load(f);did=[]
  K={};n0_=[len(m['P']) for m in M]
  for i,m in enumerate(M):K.setdefault((m['node'].split('.')[0],m['mat']),[]).append(i)
  def verts(p):
    L=K[p.node.split('.')[0],'gs_iron' if p.mat=='rail' else p.mat];I=np.unique(p.I);o=0;R=[]
    for i in L:
      c=n0_[i];k=I[(I>=o)&(I<o+c)]-o
      if len(k):assert np.abs(M[i]['P'][k]+M[i]['t']-p.pr['P'][k+o]).max()<1e-5;R.append((i,k))
      o+=c
    return R
  def move(p,d):
    for i,k in verts(p):M[i]['P'][k]+=d
    p.pr['P'][np.unique(p.I)]+=d;p.V=p.V+d;p.lo=p.lo+d;p.hi=p.hi+d;p.c=p.c+d
  def shape_z(p,sg,d):   # 背面往门板拉长 d，前面不动
    for i,k in verts(p):
      z=M[i]['P'][k,2];m=(z-p.c[2])*sg<0;M[i]['P'][k[m],2]-=sg*d
    I=np.unique(p.I);z=p.pr['P'][I,2];m=(z-p.c[2])*sg<0;p.pr['P'][I[m],2]-=sg*d
    if sg>0:p.lo[2]-=d
    else:p.hi[2]+=d
  def add(node,mat,Q,C,uvs):   # 平面多边形一片一片加进去
    i=slot(node,mat);m=M[i];P=[];N=[];U=[];I=[];o=len(m['P'])
    for q in Q:
      q=np.array(q,float);v=np.cross(q[1]-q[0],q[2]-q[0]);v/=np.linalg.norm(v);a=int(np.abs(v).argmax());u=q[:,[2,1]] if a==0 else q[:,[0,2]] if a==1 else q[:,[0,1]];n0=o+sum(len(x) for x in P);P.append(q-m['t']);N.append(np.tile(v,(len(q),1)));U.append(u*uvs);I+=[n0+x for k in range(1,len(q)-1) for x in(0,k,k+1)]
    c=sum(len(x) for x in P);m['P']=np.r_[m['P'],np.concatenate(P)];m['N']=np.r_[m['N'],np.concatenate(N)];m['UV']=np.r_[m['UV'],np.concatenate(U)];m['C']=np.r_[m['C'],np.tile(C,(c,1)).astype('<u2')];m['I']=np.r_[m['I'],I]
  def prism(pts,ax,a,b):   # 一条边线（逆时针）沿一个方向推出来，六面朝外
    def at(q,h):return np.insert(np.array(q,float),ax,h)
    Q=[[at(q,a) for q in pts][::-1],[at(q,b) for q in pts]];n=len(pts)
    for k in range(n):p0,p1=pts[k],pts[(k+1)%n];Q.append([at(p0,a),at(p1,a),at(p1,b),at(p0,b)])
    c=np.mean([x for q in Q for x in q],0);R=[]
    for q in Q:
      q=np.array(q);v=np.cross(q[1]-q[0],q[2]-q[0]);R.append(q if (q.mean(0)-c)@v>0 else q[::-1])
    return R
  box=lambda lo,hi:prism([(lo[1],lo[2]),(hi[1],lo[2]),(hi[1],hi[2]),(lo[1],hi[2])],0,lo[0],hi[0])
  def colour(p):
    i,k=verts(p)[0];return np.median(M[i]['C'][k],0)
  def slot(node,mat):   # 找放零件的网格；没有就加一个节点
    for i,m in enumerate(M):
      if m['node'].split('.')[0]==node and m['mat']==mat:return i
    J=g.j;src=next(m for m in M if m['mat']==mat);q=next(q for a in J['meshes'] for q in a['primitives'] if J['materials'][q['material']]['name']==mat);nm=node if node not in [x['name'] for x in J['nodes']] else node+'.001'
    J['meshes'].append(dict(name=nm,primitives=[dict(json.loads(json.dumps(q)))]));J['nodes'].append(dict(name=nm,mesh=len(J['meshes'])-1));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    M.append(dict(node=nm,t=np.zeros(3),mi=src['mi'],mat=mat,P=np.zeros((0,3)),N=src['N'][:0],UV=src['UV'][:0],C=src['C'][:0],I=np.zeros(0,int),it=5123));return len(M)-1
  def take(p):   # 从原来的网格拿出来
    r=[]
    for i,k in verts(p):
      m=M[i];s=np.isin(m['I'],k).reshape(-1,3).all(1);T=m['I'].reshape(-1,3);r.append((i,k,T[s]));m['gone']=np.r_[m.get('gone',np.zeros(0,int)),k]
    return r
  def give(p,node):   # 换到柱子的节点
    j=slot(node,p.mat);d=M[j]
    for i,k,T in take(p):
      m=M[i];o=len(d['P']);mp=np.full(len(m['P']),-1);mp[k]=o+np.arange(len(k));d['P']=np.r_[d['P'],m['P'][k]+m['t']-d['t']]
      for a in('N','UV','C'):d[a]=np.r_[d[a],m[a][k]]
      d['I']=np.r_[d['I'],mp[T].ravel()]
  def clampx(p,x,sx):   # 伸进柱子的一头切到柱面外
    for i,k in verts(p):
      X=M[i]['P'][k,0]+M[i]['t'][0];b=X*sx>x;M[i]['P'][k[b],0]=x*sx-M[i]['t'][0]
    I=np.unique(p.I);b=p.pr['P'][I,0]*sx>x;p.pr['P'][I[b],0]=x*sx
  cyl=lambda x,z,r,y0,y1:prism([(y0,0)],0,0,0) if 0 else [[(x+r*np.cos(a),y,z+r*np.sin(a)) for a in np.linspace(0,2*np.pi,13)[:-1]][::d] for y,d in((y0,1),(y1,-1))]+[[(x+r*np.cos(a),y0,z+r*np.sin(a)),(x+r*np.cos(a),y1,z+r*np.sin(a)),(x+r*np.cos(b),y1,z+r*np.sin(b)),(x+r*np.cos(b),y0,z+r*np.sin(b))] for a,b in zip(np.linspace(0,2*np.pi,13)[:-1],np.linspace(0,2*np.pi,13)[1:])]
  L=[p for p in ps if p.part!='post'];P=[p for p in ps if p.part=='post'];piv={}
  for s in('left','right'):
    q=[p for p in L if p.part==s]
    if not q:continue
    sx=-1 if s=='left' else 1;X=lambda p:max(p.lo[0]*sx,p.hi[0]*sx);near=lambda p:min(p.lo[0]*sx,p.hi[0]*sx);old=next(m['t'] for m in M if m['node'].startswith(s));y0,y1=min(p.lo[1] for p in q),max(p.hi[1] for p in q)
    W=[p for p in P if p.c[0]*sx>0 and p.name!='地上的轨' and p.hi[1]>y0+.003 and p.lo[1]<y1 and p.lo[2]<.06];fc=min(near(p) for p in W)
    ax=[p for p in q if p.name=='铰链轴'];bd=[p for p in q if p.name=='铰链铁带'] or ([p for p in q if p.name=='小木件' and X(p)>1.5] if n=='盐湾' else []);ear=[p for p in q if p.name=='把手底片' and X(p)>1.4]
    ring=[p for p in q if (n=='竹里村' and p.name=='绳圈' and X(p)>1.75) or (n=='风渡村' and p.name in('小木件','绳圈') and X(p)>1.75)]
    if ear or ring:
      bar=max([p for p in q if p.name in('直铁条','竖条','竹片') and p.size[1]>.7 and p.size[0]<.09],key=X);hx,hz=abs(bar.c[0]),bar.c[2]
      for p in ear+ring+(ax if ear else []):give(p,'post_iron' if ear else 'post_wood')
      did.append(('轴套留在柱子上',s,len(ear+ring+(ax if ear else []))))
    else:
      cut=fc-.003;zb=[]
      for p in q:
        if p not in ax and X(p)>cut:
          if p not in bd:did.append((p.name+'切短',s,round((X(p)-cut)*1000,1)))
          clampx(p,cut,sx)
      hx=fc-R-.001;B=[p for p in q if p.k!='iron' and p not in bd]
      for b in bd:   # 每条铁带后面：门背面在哪里
        T=np.concatenate([tri(p) for p in B]);T=T*[sx,1,1];Z=zmap(T,(hx-.5,cut,b.lo[1],b.hi[1]),.002,False);z=np.where(abs(Z)<5,Z,9).min(0)[::-1];zb.append((b,z))
      z0=min(z[2:60].min() for b,z in zb);hz=z0-R-.001;lim=min([p.lo[2] for p in q if X(p)>hx-.3 and p not in ax]);hz=min(hz,lim+.0) if lim<hz-R else hz
      for b,z in zb:
        k=int(np.argmax(abs(z-z0)<.0015));assert abs(z[k]-z0)<.0015,n
        while k<len(z) and abs(z[k]-z0)<.0015:k+=1
        ln=min(k*.002-.004,b.size[0]-.04,.32);h=b.size[1];cy=b.c[1];a=[p for p in ax if abs(p.c[1]-cy)<.06];yb,yt=(a[0].lo[1],a[0].hi[1]) if a else (cy-.045,cy+.045);C=colour(a[0]) if a else colour(b);nd=b.node.split('.')[0]
        x0,x1=sorted((sx*hx,sx*(cut-ln)));Q=[]
        for c in box((x0,cy-h/2,z0-.007),(x1,cy+h/2,z0+.0005))+cyl(sx*hx,hz,R,yb,yt):Q.append(c)
        # 面都朝外
        add(nd,b.mat,[fix(c,m) for c,m in zip(Q,[np.array([(x0+x1)/2,cy,z0-.003])]*6+[np.array([sx*hx,(yb+yt)/2,hz])]*14)],C,1.)
        loc=[near(p) for p in W if p.lo[1]<yb-.002 and p.hi[1]>yb-.01 and p.lo[2]<hz and p.hi[2]>hz];lf=min(loc) if loc else fc
        u0,u1=sorted((sx*(hx-.010),sx*(lf+.025)));add('post_iron' if b.k=='iron' else 'post_wood',b.mat,box((u0,yb-.012,hz-.011),(u1,yb,hz+.011)),C,1.)
      for p in ax:take(p)
      did.append(('合页换到里面',s,round(hx,4),round(hz,4),'原来',round(abs(old[0]),4)))
    new=np.array([sx*hx,0,hz]);piv[s]=new
    for m in M:
      if m['node'].startswith(s):m['P']=m['P']+m['t']-new;m['t']=new
    for q_ in g.j['nodes']:
      if q_['name'].startswith(s):q_['translation']=[round(float(v),4) for v in new]
    for m in M:
      if m['node'].startswith(s):t=np.array([round(float(v),4) for v in new]);m['P']+=m['t']-t;m['t']=t
  # 石柱顶
  for c in P:
    if c.name!='柱心':continue
    B=[p for p in P if p.name=='石块' and abs(p.c[0]-c.c[0])<.4];top=max(p.hi[1] for p in B);cap=[p for p in P if p.lo[1]>c.hi[1]-.06 and p.name not in('石块','柱心') and abs(p.c[0]-c.c[0])<.2]
    if not cap and .003<top-c.hi[1]<.05:
      d=top-.001-c.hi[1];did.append(('柱顶补平',round(float(c.c[0]),1),round(d*1000,1)))
      for i,k in verts(c):m=M[i]['P'][k,1]>c.hi[1]-.002;M[i]['P'][k[m],1]+=d
  if n=='竹里村':   # 石脚顶低一点，竹子不擦到
    for c in P:
      if c.name=='石脚':
        for i,k in verts(c):m=M[i]['P'][k,1]>c.hi[1]-.002;M[i]['P'][k[m],1]-=.005
        did.append(('石脚顶低',round(float(c.c[0]),1),5))
  if n=='灯河港':
    G=[p for p in L if p.name in('把手','把手底片')];z0=min(p.lo[2] for p in G);z1=max(p.hi[2] for p in G);w=min(q.lo[2] for q in P if q.c[0]>0 and q.name in('石块','柱心'))-.004;f=(w-z0)/(z1-z0)
    for p in G:
      for i,k in verts(p):t=M[i]['t'][2];M[i]['P'][k,2]=(M[i]['P'][k,2]+t-z0)*f+z0-t
    did.append(('把手收浅',0,round((z1-w)*1000,1),'深',round((w-z0)*1000)))
  for m in M:   # 拿走的点真的去掉
    if 'gone' in m:
      keep=np.ones(len(m['P']),bool);keep[m.pop('gone')]=0;mp=np.cumsum(keep)-1;T=m['I'].reshape(-1,3);T=T[keep[T].all(1)];m['I']=mp[T].ravel()
      for a in('P','N','UV','C'):m[a]=m[a][keep]
  dead=[i for i,m in enumerate(M) if not len(m['I'])]
  assert not dead,(n,[M[i]['node'] for i in dead])
  os.makedirs(out,exist_ok=True);write(f'{out}/{n}.glb',g,M);print(n,did,flush=True);return n,json.loads(json.dumps(did,default=float))
def fix(c,m):
  c=np.array(c,float);v=np.cross(c[1]-c[0],c[2]-c[0]);return c if (c.mean(0)-m)@v>0 else c[::-1]
if __name__=='__main__':
  from multiprocessing import Pool
  from functools import partial
  SRC,OUT=sys.argv[1:3];fs=[f for f in sorted(glob.glob(SRC+'/*.glb')) if not sys.argv[3:] or os.path.basename(f)[:-4] in sys.argv[3:]]
  with Pool(4) as q:json.dump(dict(q.map(partial(one,out=OUT),fs)),open('fix2.json','w'),ensure_ascii=False)
