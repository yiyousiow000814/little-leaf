# 大门四样修理：python3 fixgates.py 旧模型夹 新模型夹 [名字…]   （2027-01-01，用户说「全部修好」）
# 1 颜色从 COLOR_1 搬到 COLOR_0；2 四个瓦顶下面加一块托；3 铁件往门板移到贴住；4 轮子落在轨面上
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
def one(f,out,log=True):
  n=os.path.basename(f)[:-4];g,M=read(f);ps=gates.load(f)
  # 零件里的点回到原来的网格：同一种节点接在一起的次序跟 eng.merge 一样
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
    i=next(i for i,m in enumerate(M) if m['node'].split('.')[0]==node and m['mat']==mat);m=M[i];P=[];N=[];U=[];I=[];o=len(m['P'])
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
  L=[p for p in ps if p.part!='post'];P=[p for p in ps if p.part=='post'];did=[]
  # 3 铁件
  for s in('left','right','slide'):
    q=[p for p in L if p.part==s]
    if not q or n in('白鹤城','沙漠绿洲','竹里村','风渡村','盐湾'):continue
    W=[p for p in L if p.k!='iron' or p.name in('竖铁框','直铁条','横铁条','铁管边框','斜拉铁条')];zc=np.median([p.c[2] for p in W]);by=lambda *a:[p for p in q if p.name in a]
    for G in [by('门环座','门环'),by('门闩'),by('落地插销'),by('把手')]+[[a]+[b for b in by('铰链轴') if abs(b.c[1]-a.c[1])<.06] for a in by('铰链铁带')]:
      if not G:continue
      if n=='灯河港':
        t=by('把手底片');e=min(p.lo[0] for p in by('竖铁框','直铁条') if p.c[0]-min(x.c[0] for x in t)<.2);d=max(0,e-max(p.hi[0] for p in t))
        for p in t:
          if d>0:move(p,np.array([d+IN,0,0]));did.append(('把手底片',0,d))
      sg=np.sign(np.mean([p.c[2] for p in G])-zc)
      if G[0].name=='把手':   # 把手根在竖框外面的，先横着移到竖框上
        h=G[0];V=h.V;r=V[(V[:,2]-V[:,2].min() if sg>0 else V[:,2].max()-V[:,2])<.006][:,0];fr=min([p for p in by('竖铁框','直铁条','铁管边框') if p.size[1]>.6],key=lambda p:abs(p.c[0]-r.mean()) if p.size[0]>.03 and p.size[0]<.1 else 9);x0,x1=fr.lo[0]+.004,fr.hi[0]-.004
        g0=gap(h,W,sg)
        if (g0 is None or g0>.02) and fr.size[0]<.1 and not(r.min()>fr.lo[0]-.001 and r.max()<fr.hi[0]+.001):dx=fr.c[0]-(r.min()+r.max())/2;move(h,np.array([dx,0,0]));did.append(('把手横移',0,abs(dx)))
      v={p.name:gap(p,W,sg) for p in G};d=min([x for x in v.values() if x is not None],default=None)
      if d is not None and d>.0012:
        for p in G:move(p,np.array([0,0,-sg*(d+IN)]))
        did.append((G[0].name,int(sg),d))
      for p in G:
        if p.name=='门环座':
          e=gap(p,W,sg)
          if e and e>.0012:shape_z(p,sg,e+IN);did.append(('门环座加厚',int(sg),e))
  if n=='渡口村':   # 铰链轴那几处石头缺一块，轴往柱心拉长
    for p in L:
      if p.name=='铰链轴':
        sx=np.sign(p.c[0]);co=[q for q in P if q.name=='柱心' and q.c[0]*sx>0][0];d=(co.lo[0]-p.hi[0]) if sx>0 else (p.lo[0]-co.hi[0])
        if d>.0012:
          for i,k in verts(p):x=M[i]['P'][k,0]+M[i]['t'][0];m=(x-p.c[0])*sx>0;M[i]['P'][k[m],0]+=sx*(d+.003)
          did.append(('铰链轴加长',int(sx),d))
  # 4 轨放到地面上，轮子落在轨面
  wh=[p for p in L if p.name=='轮子'];ra=[p for p in P if p.name=='地上的轨']
  if ra:
    top=ra[0].hi[1];move(ra[0],np.array([0,.105-top,0]));did.append(('轨',0,top-.105));W=[p for p in L if p.part=='slide' and p.name not in('轮子',)]
    for p in wh:
      d=p.lo[1]-.105;bot=min(x.lo[1] for x in L if x.part=='slide' and x.name not in('轮子','落地插销') and x.lo[0]<p.c[0]<x.hi[0] and x.lo[1]>.1)
      if d>.01:
        move(p,np.array([0,-d+.0,0]));x,z=p.c[0],p.c[2];ht=p.hi[1];C=colour(p);node='slide_iron'
        zo=min((x.lo[2] for x in L if x.part=='slide' and x.k!='iron' and x.lo[1]<bot+.01),default=z-.02);z1=max((x.hi[2] for x in L if x.part=='slide' and x.k!='iron' and x.lo[1]<bot+.01),default=z+.02)
        zs=np.clip(z,zo+.016,z1-.016)
        Q=box((x-.018,ht+.005,zs-.015),(x+.018,bot+.004,zs+.015))+box((x-.024,ht+.005,z-.0275),(x+.024,ht+.017,z+.0275))
        for s in(-1,1):a,b=sorted((z+s*.0205,z+s*.0275));Q+=box((x-.015,p.c[1]-.018,a),(x+.015,ht+.006,b))
        add(node,'gs_iron',Q,C,1.);did.append(('轮子落下',0,d))
      else:
        gp=max(max((max(q.lo[i]-p.hi[i],p.lo[i]-q.hi[i]) for i in range(3))) if 1 else 9 for q in [min(W,key=lambda q:np.maximum(np.maximum(q.lo-p.hi,p.lo-q.hi),0).max())])
        if gp>.0012:
          q=min(W,key=lambda q:np.maximum(np.maximum(q.lo-p.hi,p.lo-q.hi),0).max());i=int(np.argmax(np.maximum(q.lo-p.hi,p.lo-q.hi)));e=np.zeros(3);e[i]=(gp+IN)*(1 if q.c[i]>p.c[i] else -1);move(p,e);did.append(('轮子贴门',i,gp))
  # 2 瓦顶下面的托
  if n in('东岔口','枫林城','白鹤城','茶坡'):
    for sd in(-1,1):
      R=[p for p in P if p.c[0]*sd>0];col=max([p for p in R if p.name in('柱身','木柱','柱头灰泥板') and min(p.size[0],p.size[2])>.12],key=lambda p:p.hi[1]);cap=[p for p in R if p.name in('瓦片','屋脊灰泥条')];T=np.concatenate([tri(p) for p in cap]);w=dict(枫林城=.055,白鹤城=.15).get(n,.12);x=col.c[0];top=col.hi[1]
      Z=zmap(T[:,:,[0,2,1]],(x-w,x+w,-w-.02,w+.02),.004,False);zz=-w-.02+(np.arange(len(Z))+.5)*.004;env=np.where(Z<5,Z,9).min(1);gs=np.linspace(0,w,7 if w>.1 else 4)
      u=[min(env[(np.abs(np.abs(zz)-a)<.006)].min(),9)+(.005 if a<.02 else -.001) for a in gs]
      for k in range(1,len(u)):u[k]=min(u[k],u[k-1])
      pts=[(top-.02,-w),(top-.02,w)]+[(u[k],gs[k]) for k in range(len(gs)-1,0,-1)]+[(u[0],0.)]+[(u[k],-gs[k]) for k in range(1,len(gs))]
      add(col.node.split('.')[0],col.mat,prism(pts,0,x-w,x+w),colour(col),1.);did.append(('瓦顶托',sd,u[0]-top))
  os.makedirs(out,exist_ok=True);write(f'{out}/{n}.glb',g,M);print(n,[(a,b,round(float(c)*1000,1)) for a,b,c in did],flush=True);return n,[(a,int(b),float(c)) for a,b,c in did]
if __name__=='__main__':
  from multiprocessing import Pool
  from functools import partial
  SRC,OUT=sys.argv[1:3];fs=[f for f in sorted(glob.glob(SRC+'/*.glb')) if not sys.argv[3:] or os.path.basename(f)[:-4] in sys.argv[3:]]
  with Pool(4) as q:json.dump(dict(q.map(partial(one,out=OUT),fs)),open('fix.json','w'),ensure_ascii=False)
