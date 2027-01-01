# 船的四处改样：船头、救生艇、栏杆、舱门（2027-01-01，用户说「四处都改」）：python3 fixlook.py 旧船夹 新船夹
# 近、中、远三档一起改，同一条船远看近看才一样
import sys,json,struct,numpy as np
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
class G:
  def __init__(s,f):
    b=open(f,'rb').read();L=struct.unpack('<I',b[12:16])[0];s.j=J=json.loads(b[20:20+L]);B=b[28+L:];s.im=[]
    def raw(i):
      a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];assert 'byteStride' not in v;c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(B,CT[a['componentType']],a['count']*c,o).reshape(-1,c).copy(),dict(a,tg=v.get('target'))
    for im in J.get('images',[]):v=J['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);s.im.append(B[o:o+v['byteLength']])
    s.M=[[{**{k:raw(i) for k,i in p['attributes'].items()},'I':raw(p['indices'])} for p in m['primitives']] for m in J['meshes']]
  def nodes(s):   # (档, 节点号, 名字, 位移)
    J=s.j;out=[]
    for l in J['nodes']:
      if l.get('name') in('近','中','远'):
        for i in l['children']:n=J['nodes'][i];out.append((l['name'],i,n['name'],np.array(n.get('translation',[0,0,0]),float)))
    return out
  def save(s,f):
    J=s.j;bn=bytearray();V=[];A=[]
    def put(d,tg=None):V.append(dict(buffer=0,byteOffset=len(bn),byteLength=len(d),**({'target':tg} if tg else {})));bn.extend(d);bn.extend(b'\0'*(-len(bn)%4));return len(V)-1
    for m,M in zip(J['meshes'],s.M):
      m['primitives']=[p for p,q in zip(m['primitives'],M) if len(q['I'][0])];M=[q for q in M if len(q['I'][0])]
      for p,q in zip(m['primitives'],M):
        for k,(r,a) in q.items():
          a=dict(a);tg=a.pop('tg');a.pop('byteOffset',0)
          if k=='I':
            a['componentType']=5125 if len(q['POSITION'][0])>65535 else a['componentType'];r=r.reshape(-1,1)
          if 'min' in a and k=='POSITION':a['min']=[float(x) for x in r.min(0)];a['max']=[float(x) for x in r.max(0)]
          elif 'min' in a:a['min']=[float(x) for x in r.min(0)] if k!='I' else [int(r.min())];a['max']=[float(x) for x in r.max(0)] if k!='I' else [int(r.max())]
          a.update(count=len(r),bufferView=put(r.astype(CT[a['componentType']]).tobytes(),tg));A.append(a)
          if k=='I':p['indices']=len(A)-1
          else:p['attributes'][k]=len(A)-1
    for im,d in zip(J.get('images',[]),s.im):im['bufferView']=put(d)
    J.update(accessors=A,bufferViews=V,buffers=[dict(byteLength=len(bn))]);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bn)
  # ── 改几何 ──
  def T(s,q):return q['I'][0].reshape(-1,3)
  def setT(s,q,t):q['I']=(t.reshape(-1,1).astype('u4'),q['I'][1])
  def rgb(s,m,k):   # 每个点的颜色（没贴图的才准）
    q=s.M[m][k];n=len(q['POSITION'][0]);C=q['COLOR_0'][0].astype(float) if 'COLOR_0' in q else np.ones((n,3))
    if 'COLOR_0' in q and q['COLOR_0'][1].get('normalized'):C/=np.iinfo(q['COLOR_0'][0].dtype).max
    return C[:,:3]*np.array(s.j['materials'][s.j['meshes'][m]['primitives'][k]['material']].get('pbrMetallicRoughness',{}).get('baseColorFactor',[1]*4)[:3])
  def add(s,q,V,F,ref,t=0):   # V,F 新面；ref=(点号) 颜色和贴图照哪些旧点；每个面自己的点，平的
    V=np.asarray(V,float)[np.asarray(F)];N=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);L=np.linalg.norm(N,axis=1);V,N=V[L>1e-10],N[L>1e-10]/L[L>1e-10][:,None]
    X=V.reshape(-1,3)-t;P=q['POSITION'][0];ref=np.asarray(ref);k=np.array([ref[np.linalg.norm(P[ref]-x,axis=1).argmin()] for x in X]);n=len(P)
    for a,(r,i) in list(q.items()):
      if a=='I':continue
      e=X if a=='POSITION' else np.repeat(N,3,0) if a=='NORMAL' else r[k];q[a]=(np.r_[r,e.astype(r.dtype)],i)
    s.setT(q,np.r_[s.T(q),np.arange(n,n+len(X)).reshape(-1,3)])
  def clip(s,q,poly,z0,z1,t=0):   # 把凸多边形 poly（xy，逆时针）里面、|z| 在 z0..z1 的面挖掉
    A={a:r.astype(float) for a,(r,_) in q.items() if a!='I'};tr=s.T(q);P=A['POSITION']+t;out=[];new={a:[] for a in A};n=len(P);cut=0;lo,hi=poly.min(0),poly.max(0)
    ED=[(np.array([b[1]-a[1],a[0]-b[0]])/np.linalg.norm(b-a),a) for a,b in zip(poly,np.roll(poly,-1,0))]
    for f in tr:
      c=P[f]
      if (c[:,:2].max(0)<lo).any() or (c[:,:2].min(0)>hi).any() or abs(c[:,2]).max()<z0 or abs(c[:,2]).min()>z1:out.append(f);continue
      polys=[[{a:A[a][i] for a in A} for i in f]];done=[]
      for nn,pp in ED:   # 外面的收好，里面的接着切
        nx=[]
        for po in polys:
          d=[float((x['POSITION'][:2]-pp)@nn) for x in po]
          for sg in(1,-1):
            o=[]
            for i in range(len(po)):
              j=(i+1)%len(po);di,dj=d[i]*sg,d[j]*sg
              if di>=0:o.append(po[i])
              if di*dj<0:w=di/(di-dj);o.append({a:po[i][a]*(1-w)+po[j][a]*w for a in A})
            if len(o)>2:
              e=np.array([x['POSITION'] for x in o])
              if np.linalg.norm(sum(np.cross(e[k]-e[0],e[k+1]-e[0]) for k in range(1,len(e)-1)))>1e-9:(done if sg>0 else nx).append(o)
        polys=nx
      kp=[not z0<abs(np.mean([x['POSITION'][2] for x in po]))<z1 for po in polys];polys=done+polys;dr=[False]*len(done)+[not k for k in kp]
      if not any(dr):out.append(f);continue
      cut+=1
      for po,d in zip(polys,dr):
        if d:continue
        for k in range(1,len(po)-1):
          out.append([n,n+1,n+2]);n+=3
          for x in(po[0],po[k],po[k+1]):
            for a in A:new[a].append(x[a])
    if cut:
      for a in A:
        r,i=q[a];e=np.array(new[a]);
        if a=='NORMAL':e/=np.linalg.norm(e,axis=1)[:,None]+1e-12
        q[a]=(np.r_[r,(np.round(e) if r.dtype.kind=='u' else e).astype(r.dtype)],i)
      s.setT(q,np.array(out))
    return cut
  def tidy(s):   # 丢掉没用到的点
    for M in s.M:
      for q in M:
        t=s.T(q)
        if not len(t):continue
        u,v=np.unique(t,return_inverse=True);s.setT(q,v.reshape(-1,3))
        for a in list(q):
          if a!='I':q[a]=(q[a][0][u],q[a][1])
        K=np.concatenate([q[a][0].reshape(len(u),-1).copy(order='C').view('u1').reshape(len(u),-1) for a in q if a!='I'],1);_,f,v=np.unique(K,axis=0,return_index=True,return_inverse=True);o=np.argsort(f);r=np.empty_like(o);r[o]=np.arange(len(o))   # 一模一样的点合成一个
        s.setT(q,r[v.ravel()][s.T(q)])
        for a in list(q):
          if a!='I':q[a]=(q[a][0][f[o]],q[a][1])
def box(a,b):
  a,b=np.array(a,float),np.array(b,float);V=np.array([[(a,b)[i][0],(a,b)[j][1],(a,b)[k][2]] for i in(0,1) for j in(0,1) for k in(0,1)]);return V,out(V,[[0,1,3],[0,3,2],[4,5,7],[4,7,6],[0,1,5],[0,5,4],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,3,7],[1,7,5]])
def out(V,F):   # 凸的：每个面朝外
  V=np.asarray(V,float);c=V.mean(0);return [f if np.dot(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]),V[f].mean(0)-c)>0 else f[::-1] for f in F]
def cyl(c,r,h,n=8):
  a=np.arange(n)*2*np.pi/n;V=np.array([[c[0]+r*np.cos(x),c[1]+y,c[2]+r*np.sin(x)] for y in(-h/2,h/2) for x in a]+[[c[0],c[1]-h/2,c[2]],[c[0],c[1]+h/2,c[2]]]);F=[]
  for i in range(n):j=(i+1)%n;F+=[[i,j,n+j],[i,n+j,n+i],[i,j,2*n],[n+i,n+j,2*n+1]]
  return V,out(V,F)
def hit(g,M,o,d,far=2.,pick=None):   # 一条线打到的所有面：(多远)
  o,d=np.array(o,float),np.array(d,float);R=[]
  for q in M:
    c=q['POSITION'][0][g.T(q)].astype(float);a,e1,e2=c[:,0],c[:,1]-c[:,0],c[:,2]-c[:,0];h=np.cross(d,e2);D=(e1*h).sum(1);k=abs(D)>1e-12;a,e1,e2,h,D=a[k],e1[k],e2[k],h[k],D[k]
    S=o-a;u=(S*h).sum(1)/D;Q=np.cross(S,e1);v=(Q@d)/D;t=(e2*Q).sum(1)/D;R+=t[(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>0)&(t<far)].tolist()
  return sorted(R)
near=lambda C,h:np.abs(C-np.array(h)).max(1)<.02
def lin(h):c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
ADD={}
def note(n,name,c,sz):ADD.setdefault(n,[]).append([name,*[round(float(x),4) for x in np.array(c)-np.array(sz)/2],*[round(float(x),4) for x in np.array(c)+np.array(sz)/2]])
def bow(g,n,pts,tail,wide,back,th,log):   # pts：船头边上的（x，y），从下到上；照两边船壳的里面量宽；颜色和木纹照船尾那块板
  for l,i,nm,t in g.nodes():
    if nm!='船身':continue
    m=g.j['nodes'][i]['mesh'];M=g.M[m];P=pts;V=[]
    for x,y in P:
      for dx in(back,back+th):
        r=[(hit(g,M,[x-dx,y,0],[0,0,s]) or [np.nan])[0] for s in(1,-1)];V.append([x-dx,y,np.nanmax(r)+.012 if not np.isnan(r).all() else .03])
    V=np.array(V)
    W=np.r_[V,V*[1,1,-1]];N=len(V);F=[]
    for k in range(0,N-2,2):
      for a,b,c,d,nn in((k,k+2,k+2+N,k+N,(1,0,0)),(k+1,k+3,k+3+N,k+1+N,(-1,0,0))):
        for f in([a,b,c],[a,c,d]):F.append(f if np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])[0]*nn[0]>0 else f[::-1])
    for k,ny in((0,-1),(N-2,1)):
      for f in([k,k+1,k+1+N],[k,k+1+N,k+N]):F.append(f if np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])[1]*ny>0 else f[::-1])
    for k in range(0,N-2,2):
      for o,nz in((0,1),(N,-1)):
        for f in([k,k+1,k+3],[k,k+3,k+2]):f=[z+o for z in f];F.append(f if np.cross(W[f[1]]-W[f[0]],W[f[2]]-W[f[0]])[2]*nz>0 else f[::-1])
    k,f=max(((k,f) for k,q in enumerate(M) for f in g.T(q) if q['POSITION'][0][f][:,0].max()<tail and np.ptp(q['POSITION'][0][f][:,2])>wide and np.ptp(q['POSITION'][0][f][:,1])>.2),key=lambda z:np.ptp(M[z[0]]['POSITION'][0][z[1]][:,1]))
    q=M[k];p=q['POSITION'][0][f].astype(float);n0=len(q['POSITION'][0]);g.add(q,W,F,f);A=np.linalg.inv(np.c_[p[:,1:],np.ones(3)]);X=q['POSITION'][0][n0:].astype(float);Y=np.c_[p[:,1].min()+(X[:,1]-W[:,1].min())/np.ptp(W[:,1])*np.ptp(p[:,1])*min(1,np.ptp(W[:,1])/np.ptp(p[:,1])),X[:,2],np.ones(len(X))]
    for a in('TEXCOORD_0','TEXCOORD_1'):
      if a in q:r=q[a][0];r[n0:]=(Y@A@r[f].astype(float)).astype(r.dtype)
    if l=='近':note(n,'船头木板',(W.min(0)+W.max(0))/2,np.ptp(W,0))
    log.append(f'{l} 船头木板 宽 {2*V[:,2].min():.3f}–{2*V[:,2].max():.3f} 高 {np.ptp(V[:,1]):.3f} 照 {g.j["materials"][g.j["meshes"][m]["primitives"][k]["material"]].get("name")} {np.ptp(p,0).round(2)}')
def boats4(g,n,log):   # 渡轮：四只救生艇平着放，口朝上；往船里挪 5 厘米，不碰栏杆
  o=lin('#ef8f3a')
  for l,i,nm,t in g.nodes():
    if nm!='船身':continue
    m=g.j['nodes'][i]['mesh'];cnt=0
    for k,q in enumerate(g.M[m]):
      P=q['POSITION'][0];N=q['NORMAL'][0];C=g.rgb(m,k);w=C[:,0]/(C[:,2]+1e-3)>4
      for s in(1,-1):
        z0=3.05*s;b=w&(P[:,1]>8.4)&(P[:,1]<9.7)&(P[:,0]<.3)&(P[:,0]>-10.9)&(P[:,2]>z0-.75)&(P[:,2]<z0+.06);cnt+=b.sum()
        y,z=P[b,1].copy(),P[b,2].copy();P[b,1]=9.62+z-z0;P[b,2]=z0-.05*s-(y-9.05);a,c=N[b,1].copy(),N[b,2].copy();N[b,1]=c;N[b,2]=-a
    log.append(f'{l} 救生艇 {cnt} 点')
def rails(g,n,B,log):   # 拿掉整件都在盒子里的细横条
  for l,i,nm,t in g.nodes():
    if nm!='船身':continue
    for k,q in enumerate(g.M[g.j['nodes'][i]['mesh']]):
      T=g.T(q);c=q['POSITION'][0][T];bad=np.zeros(len(T),bool)
      for a,b in B:bad|=((c>np.array(a))&(c<np.array(b))).all((1,2))
      if bad.any():g.setT(q,T[~bad]);log.append(f'拿掉 {bad.sum()} 个面')
H=dict(x0=.32,x1=.80,y0=.751,y1=2.719,piv=(.32,1.735,1.308))
def outline(M,t,L):   # 门的正面轮廓放大一点：轴那边 5 毫米，另一边 12，上下 6
  from scipy.spatial import ConvexHull
  P=np.concatenate([q['POSITION'][0][np.unique(q['I'][0])][:,:2] for q in M])+t[:2];h=P[ConvexHull(P).vertices];keep=[h[0]]
  for p in h[1:]:
    if np.linalg.norm(p-keep[-1])>.012:keep.append(p)
  h=np.array(keep);c=(h.min(0)+h.max(0))/2;return np.c_[np.where(h[:,0]>c[0],h[:,0]+.012,h[:,0]-.005),np.where(h[:,1]>c[1],h[:,1]+.006,h[:,1]-.006)]
def dens(P,st):
  o=[]
  for a,b in zip(P,np.roll(P,-1,0)):
    n=max(1,int(np.ceil(np.linalg.norm(b-a)/st)));o+=[a+(b-a)*k/n for k in range(n)]
  return np.array(o)
def off(P,d):   # 轮廓往外（正）或往里（负）平移
  e=np.roll(P,-1,0)-P;n=np.c_[e[:,1],-e[:,0]]/np.linalg.norm(e,axis=1)[:,None];m=n+np.roll(n,1,0);return P+m*(2*d/(m*m).sum(1))[:,None]
def hatch(g,n,log):   # 拖网渔船：墙上开门洞，两扇门拆开，轴放到门靠船尾那边，拉手跟着门
  J=g.j
  for l in [x for x in J['nodes'] if x.get('name') in('近','中','远')]:
    ix={J['nodes'][i]['name']:i for i in l['children']};L=l['name'];hull=J['nodes'][ix['船身']]['mesh'];M=g.M[hull];pr=J['meshes'][hull]['primitives'];old={};d=J['nodes'][ix['门']];DM=g.M[d['mesh']];DT=np.array(d['translation'],float);PL=outline(DM,DT,L)
    OL=dens(PL,.16 if L=='近' else .5);cen=PL.mean(0)
    for s in(1,-1):
      for k,p in enumerate(OL):e=p+(p-cen)/np.linalg.norm(p-cen)*.002;old[s,k]=[1.0+h for h in hit(g,M,[*e,1.0*s],[0,0,s],.31)]
    # 拉手先挑出来
    grab={1:[],-1:[]}
    for k,q in enumerate(M):
      T=g.T(q);c=q['POSITION'][0][T]
      for s in(1,-1):
        b=((c[:,:,0]>.69)&(c[:,:,0]<.75)&(c[:,:,1]>1.57)&(c[:,:,1]<1.87)&(c[:,:,2]*s>1.28)&(c[:,:,2]*s<1.41)).all(1)
        if b.any():
          grab[s].append((pr[k],{a:(r.copy(),dict(i)) for a,(r,i) in q.items()},T[b]))
          if s==1:b1=b
          else:b1=b1|b
      if any(x[0] is pr[k] for s in grab for x in grab[s]):g.setT(q,T[~b1])
    cut=0
    for q in M:cut+=g.clip(q,PL,1.05,1.312)
    # 门洞四边
    wall=max(range(len(M)),key=lambda k:len(M[k]['POSITION'][0]));C=g.rgb(hull,wall);P=M[wall]['POSITION'][0];ref=np.where((abs(P[:,0]-.56)<1.2)&(abs(abs(P[:,2])-1.25)<.1)&(P[:,1]>.6)&(P[:,1]<2.8)&(np.linalg.norm(C-lin('#f3ead8'),axis=1)<.15))[0]
    for s in(1,-1):
      K=len(OL);E=[(h[0],h[-1]) if len(h)>1 and h[-1]-h[0]>.02 else None for h in(old[s,k] for k in range(K))];ok=[k for k in range(K) if E[k]]
      if not ok:log.append(f'{L} 墙只有一层');continue
      E=[E[k] or E[min(ok,key=lambda q:abs(OL[q][1]-OL[k][1]))] for k in range(K)];V=[];F=[]
      def quad(a,b,c,d,n):
        k=len(V);V.extend([a,b,c,d])
        for f in([k,k+1,k+2],[k,k+2,k+3]):v=np.array(V);F.append(f if np.dot(np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]]),n)>0 else f[::-1])
      for k in range(K):
        j=(k+1)%K;a,b=OL[k],OL[j];nv=cen-(a+b)/2;quad([*a,E[k][0]*s],[*a,E[k][1]*s],[*b,E[j][1]*s],[*b,E[j][0]*s],(*nv,0))
      g.add(M[wall],V,F,ref)
      if L!='远':   # 门挡：贴着门后面一圈，盖住门缝
        V=[];F=[];zi=[]
        for k in range(K):
          e=cen+(OL[k]-cen)*(1-.03/np.linalg.norm(OL[k]-cen));h=hit(g,DM,np.array([*e,1.0*s])-DT,[0,0,s],.4);zi.append(min(E[k][0],1.0+h[0] if h else 9)-.002)
        I,O=off(OL,-.022),off(OL,.03)
        for k in range(K):
          j=(k+1)%K;f=lambda p,q,z:[*p[q],(zi[q]-z)*s];m=(OL[k]+OL[j])/2-cen
          quad(f(I,k,0),f(I,j,0),f(O,j,0),f(O,k,0),(0,0,s));quad(f(I,k,.02),f(I,j,.02),f(O,j,.02),f(O,k,.02),(0,0,-s));quad(f(I,k,0),f(I,j,0),f(I,j,.02),f(I,k,.02),(*-m,0));quad(f(O,k,0),f(O,j,0),f(O,j,.02),f(O,k,.02),(*m,0))
        g.add(M[wall],V,F,ref);V=np.array(V)
        if L=='近':note(n,'门挡',(V.min(0)+V.max(0))/2,np.ptp(V,0))
      if L=='近' and s==1:log.append(f'墙厚 {min(b-a for a,b in E):.3f}–{max(b-a for a,b in E):.3f} 门洞 {PL.round(3).tolist()}')
    # 拆门
    d=J['nodes'][ix['门']];m=d['mesh'];t=np.array(d['translation'],float)
    for s,nm in((1,'门_右'),(-1,'门_左')):
      piv=np.array([H['piv'][0],H['piv'][1],H['piv'][2]*s]);Q=[];PR=[]
      for p,q in zip(J['meshes'][m]['primitives'],g.M[m]):
        q={a:(r.copy(),dict(i)) for a,(r,i) in q.items()};T=g.T(q);z=(q['POSITION'][0][T][:,:,2]+t[2]).mean(1);g.setT(q,T[z*s>0]);q['POSITION']=((q['POSITION'][0]+t-piv).astype('<f4'),q['POSITION'][1]);Q.append(q);PR.append(json.loads(json.dumps(p)))
      for p,q,T in grab[s]:g.setT(q,T);q['POSITION']=((q['POSITION'][0]-piv).astype('<f4'),q['POSITION'][1]);Q.append(q);PR.append(json.loads(json.dumps(p)))
      if L=='近' and len(Q)>1:
        mk=next(k for k,p in enumerate(pr) if p['material']==PR[-1]['material'])
        for y in(.95,1.45,1.85):
          V,F=cyl([piv[0],y,piv[2]],.014,.1);g.add(Q[-1],V,F,g.T(Q[-1]).ravel(),piv);note(n,'门铰链',V.mean(0),np.ptp(V,0))
          V,F=box(*[np.array(v) for v in((.262,y-.04,min(1.272*s,1.297*s)),(.316,y+.04,max(1.272*s,1.297*s)))]);g.add(M[mk],V,F,np.arange(len(M[mk]['POSITION'][0])));note(n,'门铰链片',V.mean(0),np.ptp(V,0))
      if s==1:J['meshes'][m]=dict(J['meshes'][m],name=nm,primitives=PR);keep=(m,Q);d.update(name=nm,translation=piv.tolist())
      else:
        J['meshes'].append(dict(name=nm,primitives=PR));g.M.append(Q);J['nodes'].append(dict(name=nm,mesh=len(J['meshes'])-1,translation=piv.tolist()));l['children'].append(len(J['nodes'])-1)
    g.M[keep[0]]=keep[1];log.append(f'{L} 切了 {cut} 个面，拉手 {[len(x[2]) for s in grab for x in grab[s]]}')
if __name__=='__main__':
  A,Bq=sys.argv[1:3];do={
   '樱花小镇_赏花船':lambda g,n,l:bow(g,n,[(5.315,.108),(5.35,.15),(5.4,.2),(5.664,.507),(5.884,.813),(6.02,1.08)],-5.2,1.5,.03,.045,l),
   '湖尾村_小渔船':lambda g,n,l:bow(g,n,[(2.503,.2),(2.523,.24),(2.60,.43),(2.66,.585)],-2.38,.7,.02,.03,l),
   '共用_渡轮':boats4,
   '共用_小渡轮_里面':lambda g,n,l:rails(g,n,[([-3.6,4.3,.0+s],[1.1,5.05,s+.1]) for s in(1.95,-2.05)],l),
   '星川_水上巴士_里面':lambda g,n,l:rails(g,n,[([-9,1.9,-2.4],[-6.95,1.96,2.4]),([-9,2.37,-2.4],[-6.95,2.43,2.4])],l),
   '北角渔港_拖网渔船':hatch}
  import os
  for n,f in do.items():
    g=G(f'{A}/模型/{n}.glb');l=[];f(g,n,l);g.tidy();g.save(f'{Bq}/模型/{n}.glb');print(n,*l,sep='\n   ')
  B=json.load(open('boatadds.json'))   # 画图纸时照它起名
  for n,v in ADD.items():k={x[0] for x in v};B[n]=[x for x in B.get(n,[]) if x[0] not in k]+v
  json.dump(B,open('boatadds.json','w'),ensure_ascii=False,indent=0)
