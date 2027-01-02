"""查三样：浮着（跟别的东西隔开）、关着的门有没有缝、空白的牌。给 glb 就能用，不认隧道。
python3 查浮着和空白牌.py 模型.glb… [--只看 正则] [--靠着 名字开头,…] [--隔 0.004] [--记 出.txt] [--块 正则]
浮着：把模型拆成一件一件，跟谁都不挨着的、挨着也接不到「靠着」那些（墙、地）的，列出来。
空白牌：很浅色的薄板，面前 2 厘米内没有材质「牌」的面，列出来（材质名里有「牌」才算有字）。
「靠着」是算固定不动的那些物件的名字开头（墙、地），默认是高速隧道的名字，别的模型要自己给。"""
import re,sys,json,struct,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
a=sys.argv[1:];opt={'--只看':'','--靠着':'洞身,凹洞,盖土,洞口,路边,护坡','--隔':'.004','--记':'','--块':''}
for k in list(opt):
    if k in a:i=a.index(k);opt[k]=a[i+1];del a[i:i+2]
TOL=float(opt['--隔']);ON=tuple(v for v in opt['--靠着'].split(',') if v);ONLY=opt['--只看'];ck=lambda x:not ONLY or bool(re.search(ONLY,str(x)))
def glb(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    def A(i):
        q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8}[q['componentType']];c={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[q['type']];r=np.frombuffer(B,t,q['count']*c,v.get('byteOffset',0)+q.get('byteOffset',0)).reshape(-1,c);return r/np.iinfo(t).max if q.get('normalized') else r
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            I=A(p['indices']).ravel().reshape(-1,3);yield nd['name'],j['materials'][p['material']]['name'] if 'material' in p else '',A(p['attributes']['POSITION'])+np.array(nd.get('translation',(0,0,0))),I,(A(p['attributes']['COLOR_0'])[:,:3] if 'COLOR_0' in p['attributes'] else None)
V=[];F=[];NM=[];MT=[];CL=[];n=0
for f in a:
    for nm,mt,P,I,C in glb(f):V.append(P.astype(float));F.append(I.astype(np.int64)+n);n+=len(P);NM+=[nm]*len(I);MT+=[mt]*len(I);CL.append(np.ones((len(P),3)) if C is None else C)
V=np.concatenate(V);F=np.concatenate(F);CL=np.concatenate(CL);NM=np.array(NM);MT=np.array(MT);base=np.char.startswith(NM.astype(str),ON) if ON and len(ON)==1 else np.any([np.char.startswith(NM.astype(str),o) for o in ON],0)
skip=np.isin(MT,['影','叶','玻璃','标线'])
K=~skip
if opt['--块']:u_,iv=np.unique(NM.astype(str),return_inverse=True);K&=np.array([bool(re.search(opt['--块'],x)) for x in u_])[iv.ravel()]
F=F[K];NM=NM[K];MT=MT[K];base=base[K]
_,w=np.unique(np.round(V/4e-4).astype(np.int64),axis=0,return_inverse=True);w=w.ravel();W=w[F];nv=w.max()+1          # 同一点焊起来，拆成一件一件
g=coo_matrix((np.ones(len(W)*2),(np.r_[W[:,0],W[:,1]],np.r_[W[:,1],W[:,2]])),shape=(nv,nv));_,lb=connected_components(g,False);_,sid=np.unique(lb[W[:,0]],return_inverse=True);ns=sid.max()+1
T=V[F];lo=np.full((ns,3),9e9);hi=-lo.copy();np.minimum.at(lo,sid,T.min(1));np.maximum.at(hi,sid,T.max(1));isb=np.zeros(ns,bool);isb[sid[base]]=True
# 每件东西的面上撒点（边上每 2.5 厘米、大面封顶），离别件的面近就算挨着
od=np.argsort(sid,kind='stable');st=np.searchsorted(sid[od],np.arange(ns+1));tl=T.min(1);th=T.max(1)
def samples(t):
    o=[t.reshape(-1,3),t.mean(1)]
    for i in range(3):
        p,q=t[:,i],t[:,(i+1)%3];m=int(min(40,max(1,np.ceil(np.linalg.norm(q-p,axis=1).max()/.025))))
        o.append((p[:,None]+(q-p)[:,None]*(np.arange(1,m)/m)[None,:,None]).reshape(-1,3) if m>1 else p[:0])
    return np.concatenate(o)
def near(P,t,tol):          # 点到三角形最近多远，有没有小过 tol
    a_,b_,c_=t[:,0],t[:,1],t[:,2];n_=np.cross(b_-a_,c_-a_);L=np.linalg.norm(n_,axis=1);k=L>1e-12;a_,b_,c_,n_=a_[k],b_[k],c_[k],n_[k]/L[k][:,None]
    for i in range(0,len(P),400):
        p=P[i:i+400,None];d=((p-a_)*n_).sum(-1);q=p-d[...,None]*n_;ins=np.ones(d.shape,bool)
        for u,v in((a_,b_),(b_,c_),(c_,a_)):e=v-u;m=np.cross(n_,e);m/=np.maximum(np.linalg.norm(m,axis=1),1e-9)[:,None];ins&=((q-u)*m).sum(-1)>-tol
        if (ins&(np.abs(d)<tol)).any():return True
    return False
def cross(A,B):          # A 的边穿不穿过 B 的面
    p=A.reshape(-1,3);d=A[:,[1,2,0]].reshape(-1,3)-p;v=B[:,0];e1=B[:,1]-v;e2=B[:,2]-v
    for i in range(0,len(p),300):
        D=d[i:i+300,None];h=np.cross(D,e2);a=(e1*h).sum(-1);ok=np.abs(a)>1e-12;f=1/np.where(ok,a,1);s=p[i:i+300,None]-v;u=f*(s*h).sum(-1);q=np.cross(s,np.broadcast_to(e1,s.shape));w_=f*(D*q).sum(-1);x=f*(e2*q).sum(-1)
        if (ok&(u>=0)&(w_>=0)&(u+w_<=1)&(x>=0)&(x<=1)).any():return True
    return False
small=np.where(~isb)[0];nm0=np.empty(ns,object);nm0[sid]=NM
if ONLY:          # 只留要看的那些，和它们身边 0.6 米的
    mine=np.array([ck(x) for x in nm0[small]],bool);q=small[mine] if mine.any() else small;l,h=lo[q].min(0)-.6,hi[q].max(0)+.6;small=small[mine|((lo[small]<=h)&(hi[small]>=l)).all(1)]
def find(x):
    while par[x]!=x:par[x]=par[par[x]];x=par[x]
    return x
bt=np.where(base)[0];bt=bt[np.argsort(tl[bt,0])];bx=tl[bt,0];bw=(th[bt,0]-tl[bt,0]);big=bt[bw>4];bt2=bt[bw<=4];bx2=tl[bt2,0]
ROOT=ns;par=np.arange(ns+1);sm=small
def tri(i):return T[od[st[i]:st[i+1]]]
def meet(A,B):          # 两堆三角形挨不挨着：A 分成小把，各自只跟身边的 B 比，碰到就停
    if len(A)>len(B):A,B=B,A
    l,h=B.min((0,1))-TOL,B.max((0,1))+TOL;A=A[((A.min(1)<=h)&(A.max(1)>=l)).all(1)];bl,bh=B.min(1)-TOL,B.max(1)+TOL
    A=A[np.argsort(A.mean(1)@[1,.37,.61])]
    for k in range(0,len(A),16):
        a_=A[k:k+16];b_=B[((bl<=a_.max((0,1)))&(bh>=a_.min((0,1)))).all(1)]
        if not len(b_):continue
        if cross(a_,b_) or cross(b_,a_):return True
        for P,t_ in((samples(a_),b_),(samples(b_),a_)):
            l,h=t_.min((0,1))-TOL,t_.max((0,1))+TOL;P=P[((P>=l)&(P<=h)).all(1)]
            if len(P) and near(P,t_,TOL):return True
    return False
touch=lambda i,j:meet(tri(i),tri(j))
def tobase(i):
    l,h=lo[i]-TOL,hi[i]+TOL;c=np.r_[bt2[np.searchsorted(bx2,l[0]-4):np.searchsorted(bx2,h[0],'right')],big];c=c[((tl[c]<=h)&(th[c]>=l)).all(1)]
    return len(c)>0 and meet(tri(i),T[c])
for i in sm:
    if tobase(i):par[find(i)]=find(ROOT)
Lo,Hi=lo[sm]-TOL,hi[sm]+TOL;RK=np.empty(ns,int);RK[sm]=np.arange(len(sm))
for i in sm:
    c=sm[((Lo<=Hi[RK[i]])&(Hi>=Lo[RK[i]])).all(1)]
    for j in c[c>i]:
        if find(i)!=find(j) and touch(i,j):par[find(i)]=find(j)
nm=np.empty(ns,object);nm[sid]=NM;mt=np.empty(ns,object);mt[sid]=MT;R=[];grp={}
for i in sm:
    if ck(nm[i]) and find(i)!=find(ROOT):grp.setdefault(find(i),[]).append(i)
for g_ in grp.values():
    l,h=lo[g_].min(0),hi[g_].max(0);R.append(('浮着',nm[g_[0]],mt[g_[0]],f'{len(g_)} 件','中心',((l+h)/2).round(2).tolist(),'大小',(h-l).round(3).tolist()))
# 空白牌
ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2;lum=CL[F].mean((1,2));nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-12)[:,None];sg=np.char.find(MT.astype(str),'牌')>=0;sk=cKDTree(T[sg].mean(1)) if sg.any() else None
area=np.bincount(sid,ar,ns);lm=np.bincount(sid,ar*lum,ns)/np.maximum(area,1e-9);nt=np.diff(st)
for i in sm:
    if lm[i]<.84 or nt[i]>60 or area[i]<.008 or area[i]>4 or '灯' in str(mt[i]) or not ck(nm[i]):continue
    k=od[st[i]:st[i+1]];b=k[ar[k].argmax()];d=nr[b];t_=(T[k]@d);q=T[b].mean(0);ext=np.sort(hi[i]-lo[i])
    if t_.max()-t_.min()>.05:continue
    fl=ar[k][np.abs(nr[k]@d)>.98].sum()/area[i]
    if fl<.75 or ext[1]<.05:continue
    c=T[k].reshape(-1,3).mean(0);ok=False
    if sk is not None:z=np.where(sg)[0][sk.query_ball_point(c,.9)];ok=len(z)>0 and near(c[None]+d*(t_.max()-t_.min())*.5*np.array([[1],[-1]]),T[z],.03)
    if not ok:R.append(('空白牌',nm[i],mt[i],'中心',c.round(2).tolist(),'大小',ext.round(3).tolist()))
R.sort(key=lambda r:(r[0],str(r[1])))
if opt['--记']:open(opt['--记'],'w').write('\n'.join(map(str,R)))
for r in R[:14]:print('不合格',*r)
print('拆成',ns,'件，浮着',len(grp),'组，空白牌',sum(r[0]=='空白牌' for r in R),'块')
