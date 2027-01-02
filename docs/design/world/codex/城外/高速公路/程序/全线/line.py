"""照标准图铺整条高速。python3 line.py 出去的夹子。每 400 米一段：段_000.glb（路面、沟、坡、梁、桥墩、牌面）和 段_000.bin（零件摆在哪里）；远.glb 一条；索引.json"""
import sys
from core import *
import clash
OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'全线/';os.makedirs(OUT,exist_ok=True);TL=400.;NT=int(math.ceil(L/TL))
hx=lambda h:np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)])
# ---- 地区：灯杆两圈漆、绿篱的花
STY={'小叶镇':('#5d9a4f','#f6e07a'),'旧城区':('#c08a3a','#f3ead2'),'海边小镇':('#2f77a6','#f09ab5'),'森林小镇':('#3c6e53','#fbf7ea'),'沙漠绿洲':('#cf7a3c','#f2b8a0'),'长桥镇':('#2f8a86','#f7f3e6'),'雾泉乡':('#8678b4','#c7b3ec'),'枫林城':('#b5432f','#f2a25c'),'鹿鸣原':('#b07a45','#ffd56b'),'星川':('#41509a','#b9c6f5'),'白鹤城':('#35606e','#ffffff'),'灯河港':('#dca032','#ff9f76')}
RGS_=[(0,'小叶镇'),(1560,'旧城区'),(5920,'海边小镇'),(10040,'森林小镇'),(12140,'小叶镇'),(18080,'沙漠绿洲'),(26740,'长桥镇'),(28860,'雾泉乡'),(30560,'枫林城'),(32580,'鹿鸣原'),(35380,'星川'),(36280,'白鹤城'),(39180,'灯河港')]
def region(s):return [n for a,n in RGS_ if a<=s][-1]
import region as RGN
def sand(x,y):
    i=np.clip((np.asarray(y)/RGN.K).astype(int),0,RGN.im.shape[0]-1);j=np.clip((np.asarray(x)/RGN.K).astype(int),0,RGN.im.shape[1]-1);c=RGN.im[i,j];return np.clip((c[...,0]-c[...,1]-4)/40,0,1),c/255
def gcol(x,y,z):
    """地面颜色：草绿，东边沙漠照大地图慢慢变成沙黄、红岩一层一层"""
    w,_=sand(x,y);w=np.where((x>12500)&(x<16800),w,0)[...,None];tc=tint(x,y);ly=(.5+.5*np.sin(np.asarray(z)*1.1))[...,None];return hx('#83aa58')*tc*(1-w)+(hx('#dcb98a')*(1-.35*ly)+hx('#c9875a')*.35*ly)*(1+(tc-1)*.5)*w
_ss=np.arange(0,L,20.);_w=gaussian_filter1d(sand(*cs(_ss).T)[0],6);_dz=(_ss>18500)&(_ss<23700);SANDW=lambda s:np.interp(s,_ss,np.where(_dz,_w,0))
def tint(x,y):
    a=np.sin(x*.093+1.3*np.sin(y*.061))*np.cos(y*.081+1.1*np.sin(x*.047));b=np.sin(x*.27+y*.19+2*np.sin(y*.11))*np.sin(y*.31-x*.13);v=.62*a+.38*b;return np.stack([1+.085*v+.03*np.maximum(v,0),1+.045*v,1-.07*v],-1)
# ---- 灯：每 40 米一对；悬索桥跟吊索 39 米，斜拉桥跟拉索 29 米；隧道口 125 米以内的灯跟着隧道
LU,LHH,LARM=13.40,10.9,2.75;LAMP=[]
def lamps():
    an=[]          # (位置, 是不是硬的)
    fixed=[]
    for a,b,n,d in GRAND:
        m=(a+b)/2
        if n=='长绳大桥':
            for l,r in((a,m-418),(m-418,m+418),(m+418,b)):fixed.append((l,r,[l+13+39*k+13 for k in range(int((r-l-20)//39)+1) if l+26+39*k<r-8]))
        if n=='白帆大桥':fixed.append((a,b,[m+o*(j*29-14.5) for o in(-1,1) for j in range(1,18) if a+6<m+o*(j*29-14.5)<b-6]))
    o=[q for l,r,v in fixed for q in v];ed=sorted([S0]+[q for a,b in TUNS for q in(a-125,b+125)]+[q for l,r,v in fixed for q in(min(v),max(v))]+[S1])
    fx=[(min(v),max(v)) for l,r,v in fixed]
    for a,b in zip(ed[:-1],ed[1:]):
        m=(a+b)/2
        if b-a<20 or any(x<=m<=y for x,y in fx) or any(p-125<m<q+125 for p,q in TUNS):continue
        n=max(1,round((b-a)/40));o+=[a+(b-a)*k/n for k in range(1,n)]+([a+18] if a==S0 else [])
    return sorted(set(np.round(o,2)))
LS_=lamps()
AVOID=[q for a,b in BRG for q in(a,b)]          # 伸缩缝旁边 2 米不立灯
LS_=[s+(3. if any(0<=s-q<2 for q in AVOID) else -3. if any(-2<s-q<0 for q in AVOID) else 0) for s in LS_]
def onbr(s):return any(a<=s<=b for a,b in BRG)
MOUTH=[(m[0]-10,m[1]+10,m[2],r['n']) for r in RAMP for m in [[*(lambda q:(q.min(),q.max()))(su(*np.array(r['p']).reshape(-1,2)[:(r.get('ns') or 1)+1].T)[0]),int(np.sign(su(*np.array(r['p'][:2])[:,None])[1][0]))]] if r.get('ns')] if False else []
for s in LS_:
    for e in(-1,1):
        u=LU+float(du(np.array([s]),e)[0]);p=xy(s,e*u);_,t,n=fr(s);LAMP.append((p[0],float(cz(s))-.06,p[1],-n[0]*e,-n[1]*e,s,e))
import exit as EX_
OPENS=EX_.OPENS
LAMP=[l for l in LAMP if not any(f==l[6] and p-1<l[5]<q+1 for p,q,f in OPENS)]
EXL=None
def _exl():
    import exitmesh;return exitmesh.lamplist()
LQ=np.array([(x+a*LARM,z+LHH+.06,y+b*LARM,a,b) for x,z,y,a,b,s,e in LAMP]);LT=cKDTree(LQ[:,[0,2]])
def light(P,N):          # P、N 是地图 x、海拔、地图 y；跟 street.py 的 lampE 一样
    E=np.zeros(len(P));d,i=LT.query(P[:,[0,2]],k=6,distance_upper_bound=44.)
    for k in range(6):
        m=np.isfinite(d[:,k])
        if not m.any():continue
        Q=LQ[i[m,k]];v=Q[:,:3]-P[m];r=np.linalg.norm(v,axis=1);w=v/np.maximum(r,1e-6)[:,None];c=np.clip((w*N[m]).sum(1),0,1);b=-(v[:,0]*Q[:,3]+v[:,2]*Q[:,4]);b=np.clip(.62+b/7,.16,1);E[m]+=np.where((v[:,1]>1)&(r<44),c*(LHH/np.maximum(r,.1))**2.9*np.clip(w[:,1]*1.5,0,1)*np.clip(1-(r/44)**2,0,1)*b,0)
    return E
# ---- 收三角和零件
class Tile:
    def __init__(t):t.M={};t.I={};t.C=[]
T_=[Tile() for _ in range(NT)];tk=lambda s:int(min(NT-1,max(0,s//TL)))
def soup(k,mat,P,N,U,C,A):T_[k].M.setdefault(mat,[]).append((P,N,U,C,A))
LONGP={'隔音墙桥','石墙0','石墙1','石墙2','石墙3','护栏','护栏无反光','桥栏','隔音墙','格子','挡土墙'}
def put(s,nm,u,e,h=0.,sx=1.,sy=1.,slope=None,col=(1,1,1),flip=False,yaw=None,sz=1.,k=None):
    """放一个零件：沿线 s、离中线 e*u、比路面高 h。e=-1 的整个转 180 度"""
    c,t,n=fr(s);p=c+n*e*u;z=float(cz(s))+h;f=e*(-1 if flip else 1);sl=(float(np.interp(s,g,SL)) if slope is None else slope)*f;a=math.atan2(t[1]*f,t[0]*f) if yaw is None else yaw
    if nm in LONGP:sx=sx*(1-e*u*float(np.interp(s,g,CUR)))
    T_[tk(s) if k is None else k].I.setdefault(nm,[]).append((p[0],z,p[1],a,sl,sx,sy,sz,*col))
def sweep(mat,s,U,H_,nd,col,ao=1.,smooth=False,uv='len',keep=None,coll=False,hole=None):
    """沿线扫：U、H_ 是 (点) 或 (站,点)；nd 每一面朝哪边 (右,上)；col 一种、每面一种或 (站,面,3)；ao 每点"""
    s=np.asarray(s,float);n=len(s);U=np.atleast_1d(np.asarray(U,float));H_=np.asarray(H_,float);U=np.broadcast_to(U,(n,U.shape[-1]));H_=np.broadcast_to(H_,U.shape);m=U.shape[1];c,t,nr=fr(s);z=cz(s);P=np.stack([c[:,None,0]+nr[:,None,0]*U,z[:,None]+H_,c[:,None,1]+nr[:,None,1]*U],-1);dS=np.gradient(P,axis=0) if n>1 else None
    nd=np.broadcast_to(np.asarray(nd,float),(m-1,2));A=np.broadcast_to(np.asarray(ao,float),(n,m));D=P[:,1:]-P[:,:-1];N=np.cross((dS[:,1:]+dS[:,:-1])/2,D);l=np.linalg.norm(N,axis=-1);N/=np.maximum(l,1e-9)[...,None]
    G_=nr[:,None,[0,0,1]]*nd[None,:,0:1]*np.array([1,0,1.])+np.array([0,1.,0])*nd[None,:,1:2];sg=np.where((N*G_).sum(-1)<0,-1.,1.);N=N*sg[...,None];N=np.where(l[...,None]<1e-6,np.broadcast_to(G_/np.maximum(np.linalg.norm(G_,axis=-1),1e-9)[...,None],N.shape),N)
    if smooth:
        w=np.zeros((n,m,3));w[:,:-1]+=N;w[:,1:]+=N;w/=np.maximum(np.linalg.norm(w,axis=-1),1e-9)[...,None];Na,Nb=w[:,:-1],w[:,1:]
    else:Na=Nb=N
    q=np.r_[0,np.cumsum(np.hypot(np.diff(U[0]),np.diff(H_[0])))] if uv=='len' else U[0]
    if uv=='xy':UV=np.stack([P[...,0],P[...,2]],-1)/2.4
    else:UV=np.stack([np.repeat(s[:,None],m,1),np.broadcast_to(q,(n,m))],-1)
    col=np.asarray(col,float);CL=np.broadcast_to(col if col.ndim!=2 else col[None],(n,m-1,3)) if col.ndim<3 else col
    i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');i,j=i.ravel(),j.ravel()
    if keep is not None:k=keep(i,j);i,j=i[k],j[k]
    if not len(i):return
    def V(a,b):return P[a,b],(Na if b is j else Nb)[a,j],UV[a,b],CL[a,j],A[a,b]
    v00=V(i,j);v10=V(i+1,j);j1=j+1;v01=V(i,j1);v11=V(i+1,j1)
    X=[np.stack([p00,p10,p11,p00,p11,p01],1) for p00,p10,p11,p01 in zip(v00,v10,v11,v01)];fn=np.cross(X[0][:,1]-X[0][:,0],X[0][:,2]-X[0][:,0]);bad=(fn*X[1][:,0]).sum(1)>0          # glb 里逆时针朝外：这里照 mk 的规矩（u×v=n）
    bad=(fn*X[1][:,0]).sum(1)<0
    for a in X:a[bad]=a[bad][:,[0,2,1,3,5,4]]
    ar=np.linalg.norm(np.cross(X[0][:,[1,4]]-X[0][:,[0,3]],X[0][:,[2,5]]-X[0][:,[0,3]]),axis=-1);ks=np.minimum(NT-1,((s[i]+s[i+1])/2//TL).astype(int))
    for k in np.unique(ks):
        o=ks==k;f=[a[o].reshape((-1,3)+a.shape[2:]) for a in X];g_=ar[o].reshape(-1)>1e-6;soup(k,mat,*[a[g_].reshape((-1,)+a.shape[2:]) for a in f])
        if coll:T_[k].C.append(f[0][g_].reshape(-1,3))
ASP,LINE,KERB,SOIL,HEDGE,DIT,CLN,EDGE_,GIRD=(hx(q) for q in('#83878e','#f3eee0','#cfc3a6','#7d7a52','#47703a','#b3ab9a','#aca799','#a09b8d','#cfcabd'))
def stations(a,b,step=5.):
    ks=np.arange(math.floor(a/TL)+1,math.ceil(b/TL))*TL;q=np.r_[a,b,ks,np.arange(math.ceil(a/step)*step,b,step)];q=q[(q>=a-1e-6)&(q<=b+1e-6)];q=np.unique(np.round(q,3));return q[np.r_[True,np.diff(q)>.05]]
def units(a,b,l):n=max(1,int(round((b-a)/l)));return a+(np.arange(n)+.5)*(b-a)/n,(b-a)/n/l
def openings(a,b,e):          # 这一边有开口（匝道）的地方：护栏、沟、坡都不做
    o=sh.box(a,0,b,1)
    for x,y,f in OPENS:
        if f==e:o=o.difference(sh.box(x,-1,y,2))
    return [(q.bounds[0],q.bounds[2]) for q in sh.get_parts(o) if not q.is_empty and q.bounds[2]-q.bounds[0]>1.]
def lanefree(a,b,e):
    import exitmesh;o=sh.box(a,0,b,1)
    for x,y,f in exitmesh.LANES:
        if f==e:o=o.difference(sh.box(x,-1,y,2))
    return [(q.bounds[0],q.bounds[2]) for q in sh.get_parts(o) if not q.is_empty and q.bounds[2]-q.bounds[0]>.5]
def deck(a,b,bridge):
    s=stations(a,b);w={e:13.19+du(s,e) for e in(-1,1)};lat=np.array([-1.,-.0,0]);f=np.array([2.3,4.4,6.6,8.7,10.7])
    U=np.c_[-w[-1],np.broadcast_to(-f[::-1],(len(s),5)),np.zeros(len(s))-1.5,np.zeros(len(s))+1.5,np.broadcast_to(f,(len(s),5)),w[1]];sweep('柏油',s,U,np.zeros(U.shape),(0,1),ASP,uv='u',coll=True,keep=lambda i,j:j!=6)
    for e in(-1,1):
        sweep('标线',s,[e*2.3-.10,e*2.3+.10],[.008]*2,(0,1),LINE)
        for x_,y_ in lanefree(a,b,e):sweep('标线',stations(x_,y_),[e*10.7-.10,e*10.7+.10],[.008]*2,(0,1),LINE)
        k=du(s,e);
        if (k>.05).any():          # 停车湾：外边再一条边线
            q=k>.05;q=q|np.roll(q,1)|np.roll(q,-1);r=np.flatnonzero(q);
            for z in np.split(r,np.flatnonzero(np.diff(r)>1)+1):sweep('标线',s[z],np.c_[e*(12.45+k[z])-.07,e*(12.45+k[z])+.07],[.008]*2,(0,1),LINE)
        if not bridge:sweep('石',s,np.c_[e*w[e],e*(w[e]+.01)],[0,-.4],(e,0),EDGE_)
        # 中间
        sweep('石',s,[e*1.52,e*1.50,e*1.47,e*1.30,e*1.28],[-.1,.15,.18,.18,.10],[(e,0),(e,1),(0,1),(-e,0)],KERB,ao=[.75,.95,1,1,.8])
        sweep('草地',s,[e*1.02,e*1.10,e*1.06,e*.90,e*.55,0],[.12,.42,.66,.82,.88,.90],[(e,0),(e,.1),(e,.5),(e,1),(0,1)],HEDGE,ao=[.5,.7,.85,1,1,1],smooth=True)
    sweep('草地',s,[-1.29,1.29],[.13,.13],(0,1),SOIL,ao=.7)
    n=int(round((b-a)/2.));reg=region((a+b)/2);rf=np.random.default_rng(int(a)+9)
    for i in range(max(1,n)):
        q=a+(i+.5)*(b-a)/max(1,n);put(q,f'绿篱{i%2}',0,1 if (i//2)%2 else -1,sx=(b-a)/max(1,n)/2.)
        if math.sin(q*.05)+.6*math.sin(q*.13+1)>.55:put(q,'篱花',0,1,sx=(b-a)/max(1,n)/2.,col=hx(STY[region(q)][1]))
def dashes(a,b):
    for q in np.arange(math.ceil(a/15)*15,b,15.):
        for e in(-1,1):
            if q+6<=b:sweep('标线',np.array([q,q+3,q+6]),[e*6.6-.075,e*6.6+.075],[.008]*2,(0,1),LINE)
            if q+10.5<b:put(q+10.5,'路钉',0,e)
def rails(a,b,e,bridge,end0=False,end1=False):
    if b-a<2:return
    if bridge:
        c,f=units(a,b,4.);[put(q,'桥栏',12.90+float(du(np.array([q]),e)[0]),e,sx=f) for q in c];return
    c,f=units(a,b,4.)
    for i,q in enumerate(c):
        d=du(np.array([q-2,q+2]),e);dy=(d[1]-d[0])/4.;c_,t,n=fr(q);v=t+n*e*dy;v*=e;put(q,'护栏' if i%2==0 else '护栏无反光',12.90+float(d.mean()),e,sx=f*math.hypot(1,dy),yaw=math.atan2(v[1],v[0]))
    # 零件的柱子在沿线小的那头（e=-1 转了 180 度，就在大的那头）
    put(b if e>0 else a,'护栏尾柱',12.90,e)
    for q,o,on in((a,-1,end0),(b,1,end1)):
        if on:put(q+o*.05,'护栏头',12.90,e,flip=False,sx=o*e)
def splitz(a,b,e):
    import exitmesh;z=sh.union_all([sh.box(x,-1,y,2) for x,y,f in exitmesh.NOSL if f==e]+[sh.box(-9,-1,-8,2)]);o=[]
    for q,k in((sh.box(a,0,b,1).difference(z),False),(sh.box(a,0,b,1).intersection(z),True)):o+=[(p.bounds[0],p.bounds[2],k) for p in sh.get_parts(q) if not p.is_empty and p.bounds[2]-p.bounds[0]>.05]
    return sorted(o)
def verge(a,b,e,bare=False):
    """贴地的一边：水泥边、沟、石墙、花台、山坡"""
    s=stations(a,b)
    if not bare:          # 有挡土墙的地方站点加密，墙和土的边才对得齐
        l0=LIM(s,e,du(s,e));w_=np.flatnonzero(l0<uend(s,e)-.3)
        if len(w_):s=np.unique(np.round(np.r_[s]+0.,3));s=np.unique(np.round(np.concatenate([s]+[np.arange(max(a,s[i]-7.5),min(b,s[i]+7.5),1.25) for i in w_]),3));s=s[np.r_[True,np.diff(s)>.05]];s[-1]=b
    d=du(s,e);col=lambda *u:np.stack([e*(v+d) for v in u],1);n=len(s)
    sweep('石',s,col(13.19,DI0-.09),[-.035,-.05],(0,1),CLN,ao=.92,coll=True)
    sweep('石',s,col(DI0-.10,DI0+.04,DI0+.10,DI1-.10,DI1-.04,DI1+.12),[-.05,-.05,-.40,-.40,-.05,-.05],[(0,1),(e,.2),(0,1),(-e,.2),(0,1)],DIT,ao=[.95,.95,.6,.6,.95,.9],coll=True)
    sweep('石',s,col(DI1+.11,APR+.01),[-.05,-.05],(0,1),CLN,ao=.85,coll=True);sweep('石',s,col(APR+.01,APR+.011),[-.05,-.45],(e,0),EDGE_)
    if bare:return
    # 石墙
    c,f=units(a,b,5.);w=wtop(np.r_[c-2.5*f,c[-1]+2.5*f],e,a,b);on=(w[:-1]>.3)&(w[1:]>.3);rw=np.random.default_rng(int(a*3)+e)
    for i,q in enumerate(c):
        if not on[i]:continue
        h0,h1=max(w[i],.46),max(w[i+1],.46);put(q,f'石墙{rw.integers(4)}',WLA+float(du(np.array([q]),e)[0]),e,h=(h0+h1)/2-WTOP,sx=f,slope=float(np.interp(q,g,SL))+(h1-h0)/(5*f))
        for o,z,h in((i-1,c[i]-2.5*f,h0),(i+1,c[i]+2.5*f,h1)):
            if (o<0 or o>=len(c) or not on[o]) and not istun(z):put(z,'石墙头',WLA+float(du(np.array([z]),e)[0]),e,h=h-WTOP)
    WALLS.append((a,b,e,c,on,w))
    # 山坡
    k=kst(s,e);ue=uend(s,e);ue=np.maximum(maximum_filter1d(ue,3),17.5);lim=LIM(s,e,d);fil_=LIM.fill;ue=np.minimum(ue,lim);ks=k>.5
    cs_=CSL*(1-k)+.6*k;p=CB*cs_+CBW;A=[np.full(n,APR),np.full(n,15.16),np.full(n,15.20),np.full(n,SHB)];mx=float(ue.max());j=0
    while True:
        b0=CU0+j*p
        for t in(.35,.68) if j==0 else(.33,.66):A.append(np.maximum(b0+CB*cs_*t,SHB+.01*(1+t)))
        A+=[b0+CB*cs_,b0+p];j+=1
        if (CU0+j*p).min()>mx:break
    A=np.minimum(np.stack(A,1),ue[:,None]);H_,nt=gh(np.repeat(s[:,None],A.shape[1],1),e,A);P=xy(np.repeat(s[:,None],A.shape[1],1),e*(A+d[:,None]));sw=np.broadcast_to(SANDW(s)[:,None],A.shape);tc=tint(P[...,0],P[...,1]);hg=(H_+cz(s)[:,None]);ly=.5+.5*np.sin(hg*1.1+np.sin(s*.03)[:,None]*1.5)
    xo=ue[:,None]+np.array([[1.3]]);Po=xy(s[:,None],e*(xo+d[:,None]));ho=np.minimum(hm(Po[...,0],Po[...,1])-cz(s)[:,None],H_[:,-1:]+.6)-.25;RTW=lim<uend(s,e)-.3;ho=np.where(RTW[:,None],H_[:,-1:]-.05,ho);xo=np.where(RTW[:,None],ue[:,None]+.001,xo);A=np.c_[A,xo];H_=np.c_[H_,ho];P=np.concatenate([P,Po],1);hg=H_+cz(s)[:,None];sw=np.c_[sw,sw[:,-1:]];cv=gcol(P[...,0],P[...,1],hg);cf=(cv[:,1:]+cv[:,:-1])/2;ao=np.ones(A.shape);ao[:,0]=.8
    kp=lambda i,j_:((A[i,j_+1]-A[i,j_])>1e-4)|((A[i+1,j_+1]-A[i+1,j_])>1e-4)
    for m_,c_ in(('草地',lambda i,j_:sw[i,0]<=.5),('沙地',lambda i,j_:sw[i,0]>.5)):sweep(m_,s,e*(A+d[:,None]),H_,(0,1),cf,ao=ao,smooth=True,uv='xy',keep=lambda i,j_,c_=c_:kp(i,j_)&c_(i,j_),coll=True)
    EDGES.append((a,b,e,s,ue+d))
    # 碰到旧路、铁路的地方：挡土墙
    r=np.flatnonzero((lim<uend(s,e)-.3)&~fil_)
    if len(r):
        for z in np.split(r,np.flatnonzero(np.diff(r)>1)+1):
            a_,b_=s[max(z[0]-1,0)],s[min(z[-1]+1,n-1)];c2,f2=units(a_,b_,2.5)
            for q in c2:
                u_=np.interp(q,s,ue);hh,nn=gh(np.array([q]),e,np.array([u_]));dh=float(hh[0]-nn[0]);
                if abs(dh)<.25:continue
                fill=dh>0;lv=int(math.ceil(abs(dh)/2.9));top=float(hh[0]) if fill else float(nn[0])
                dy=float(np.interp(q+1.,s,ue)-np.interp(q-1.,s,ue))/2;dy=float(np.clip(dy,-1.2,1.2));c_,tv,nv=fr(q);vv=(tv+nv*e*dy)*e*(-1 if fill else 1)
                for v in range(lv):put(q,'挡土墙',u_+float(du(np.array([q]),e)[0]),e,h=top-2.9*v+.10,sx=f2*math.hypot(1,dy),flip=fill,yaw=math.atan2(vv[1],vv[0]))
                RETW.append((round(float(q)),e,round(abs(dh),1)))
    # 平台的浅沟、急流槽、水泥格子
    nat=lambda u:relnat(s,e,u);jj=0
    while (CU0+jj*p+CB*cs_).min()<mx and jj<5:
        ab=CU0+jj*p+CB*cs_;on=nat(ab+1.9)>CB*(jj+1)+.5;h=CB*(jj+1)-.10
        if on.any():sweep('石',s,np.stack([e*(ab+d+x) for x in(.49,.49,.59,.67,1.07,1.15,1.25,1.25)],1),[h+q for q in(-.25,.07,.07,.015,.015,.07,.07,-.25)],[(-e,0),(0,1),(e,.4),(0,1),(-e,.4),(0,1),(e,0)],DIT,keep=lambda i,j_:on[i]&on[i+1])
        jj+=1
    last=-99
    for q in np.arange(a+14,b-14,2.):
        if q-last>=48 and kst(q,e)<.02 and relnat(np.array([q]),e,CU0+CB*CSL+3)[0]>CB+.6 and du(np.array([q]),e)[0]<.01 and min(abs(q-t) for t in LS_)>2.5:put(q,'急流槽',WLA,e);CHU.append((q,e));last=q
    for q in np.arange(a+2,b-1.9,4.):
        kk=float(kst(q,e))
        if kk<.985:continue
        dd=float(du(np.array([q]),e)[0])
        for j_ in range(6):
            b0=CU0+j_*(CB*.6+CBW)
            for r_ in range(4):
                if j_==0 and r_<2:continue
                u0=b0+r_*1.2;h0=-.10+j_*CB+r_*2.
                if relnat(np.array([q-2,q,q+2]),e,u0+1.3).min()<h0+2.1:continue
                put(q,'格子',u0+dd,e,h=h0)
WALLS=[];EDGES=[];RETW=[];CHU=[];_lim={}
def LIM(s,e,d):
    """山坡最远能到哪里：不能压到旧路、铁路"""
    o=np.full(len(s),999.);FL=np.zeros(len(s),bool);A=xy(s,e*(14.96+d));B=xy(s,e*(70+d));R=sh.linestrings(np.stack([A,B],1))
    for i,r in enumerate(R):
        for T,LN_,wd in((clash.TR,clash.ln,clash.wd),(clash.TL,clash.rl,None)):
            for j in T.query(r,'dwithin',8.):
                q=LN_[j].buffer((wd[j] if wd else 2.6)+1.2,cap_style='flat')
                x=q.intersection(r)
                if x.is_empty:continue
                c_=x.centroid;low=float(hm(c_.x,c_.y))<float(cz(s[i]))-1.2          # 路在填土的坡脚：坡做到路的另一边，路那条由 trench 切开砌墙
                w_=max(np.hypot(*(np.array(y)-A[i])) for y in sh.get_coordinates(x))-.3 if low else sh.Point(A[i]).distance(x)
                if 14.96+w_<o[i]:o[i]=14.96+w_;FL[i]=low
    LIM.fill=FL;return np.maximum(minimum_filter1d(o,3),16.8)
def bridge(a,b):
    s=np.unique(np.round(np.r_[stations(a,b),[q for x,y,_ in SPAN for q in(x-5,x-2.5,x,x+2.5,x+5) if a<=q<=b]],3));s=s[np.r_[True,np.diff(s)>.05]];D=depth(np.clip(s,a+.01,b-.01));hf=13.2;o=np.ones(len(s));W_={e:hf+du(s,e) for e in(-1,1)}
    gr=[(x,y) for x,y,n,dd in GRAND];k=np.array([any(x<=v<=y for x,y in gr) for v in s])
    U=np.stack([W_[1],W_[1]+.02,W_[1],8.8*o,7.9*o,-7.9*o,-8.8*o,-W_[-1],-W_[-1]-.02,-W_[-1]],1);H_=np.stack([0*o,-.06*o,-.39*o,-.52*o,-D,-D,-.52*o,-.39*o,-.06*o,0*o],1)
    sweep('石',s,U,H_,[(1,.3),(1,0),(.2,-1),(1,-.3),(0,-1),(-1,-.3),(-.2,-1),(-1,0),(-1,.3)],GIRD,ao=[1,1,.9,.7,.85,.85,.7,.9,1,1])
    for e in(-1,1):
        sweep('漆',s,np.stack([e*(W_[e]-.25),e*(W_[e]-.24)],1),[-.47,-.60],(e,0),hx('#8f958f'))
        for q in np.arange(a+6,b-1,12.):
            if not any(f==e and x-1<q<y+1 for x,y,f in OPENS):put(q,'桥排水口',12.90+float(du(np.array([q]),e)[0]),e)
    for q,o_ in((a,1),(b,-1)):
        if q>S0+1 and q<S1-1:put(q,'桥台',0,o_);ABUT.append((q,o_))
        for e in(-1,1):
            if S0+1<q<S1-1 and not any(f==e and x<q+.45*o_<y for x,y,f in OPENS):put(q+.45*o_,'桥端石柱',12.90,e)
ABUT=[]
COLN=[]
def column(k,c,rb,rt,z0,z1,col,n=20,ao=None):
    a=np.arange(n+1)*2*np.pi/n;nr=np.c_[np.cos(a),np.zeros(n+1),np.sin(a)];zs=[z0,min(z0+3,z1-.1),z1];P=np.stack([np.c_[c[0]+nr[:,0]*r,np.full(n+1,z),c[1]+nr[:,2]*r] for z,r in zip(zs,(rb,rb,rt))]);i,j=np.meshgrid(np.arange(2),np.arange(n),indexing='ij');i,j=i.ravel(),j.ravel()
    X=np.stack([P[i,j],P[i+1,j],P[i+1,j+1],P[i,j],P[i+1,j+1],P[i,j+1]],1);N=np.stack([nr[j],nr[j],nr[j+1],nr[j],nr[j+1],nr[j+1]],1);f=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]);bad=(f*N[:,0]).sum(1)<0;X[bad]=X[bad][:,[0,2,1,3,5,4]];N[bad]=N[bad][:,[0,2,1,3,5,4]];X=X.reshape(-1,3);N=N.reshape(-1,3);soup(k,'石',X,N,np.c_[np.arctan2(N[:,2],N[:,0])*rb,X[:,1]],np.tile(col,(len(X),1)),np.ones(len(X)))
def box(k,c,ax,w,h,l,col):          # 中心、方向角、半长（横、竖、顺）
    t=np.array([math.cos(ax),0,math.sin(ax)]);n=np.array([-t[2],0,t[0]]);u=np.array([0,1.,0]);c=np.array(c,float)
    for d,a,b,hd,ha,hb in((t,n,u,l,w,h),(-t,n,u,l,w,h),(n,t,u,w,l,h),(-n,t,u,w,l,h),(u,n,t,h,w,l),(-u,n,t,h,w,l)):
        q=[c+d*hd+a*x*ha+b*y*hb for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];X=np.array([q[i] for i in(0,1,2,0,2,3)])
        if np.cross(X[1]-X[0],X[2]-X[0])@d<0:X=X[[0,2,1,3,5,4]]
        soup(k,'石',X,np.tile(d,(6,1)),np.c_[X@a,X@b],np.tile(col,(6,1)),np.full(6,.9))
PM=[]
def pmove(kind,s):
    off=15. if kind=='门形架' else 6.
    def bad(o):
        for e in(-1,1):
            p=sh.Point(*xy(s+o,e*off))
            if len(clash.TL.query(p,'dwithin',4.6)):return True
        return False
    return next((o for o in sorted(np.arange(-9,9.1,.5),key=abs) if not bad(o)),0) if bad(0) else 0
def piers():
    for b in BR['高架']:
        for j,q in enumerate(b['墩']):
            x,y,az,z,gz=q[:5];wt=q[5] if len(q)>5 else None;s,u=su(x,y);s=float(s[0]);o=pmove(b['墩的样子'],s)
            if o:s+=o;x,y=xy(s,0.);_,t_,_2=fr(s);az=math.degrees(math.atan2(t_[1],t_[0]));PM.append((b['编号'],round(s-o),round(o,1)))
            d=max(t['路面到底面'] for t in b['跨'][j:j+2]);a=math.radians(az);n=np.array([-math.sin(a),math.cos(a)]);z=float(cz(s));k=tk(s);gate=b['墩的样子']=='门形架';off=15. if gate else 6.;r=.9
            box(k,(x,z-d-.62-(.3 if gate else 0),y),a,off+1.3,.60+(.3 if gate else 0),1.10+(.15 if gate else 0),GIRD)
            for e in(-1,1):
                p=np.array([x,y])+n*e*off;zb=float(hm(*p));PIL.append((float(p[0]),float(p[1]),min(zb,gz)-1.,z-d));column(k,p,r,r,min(zb,gz)-2.,z-d-1.2,GIRD);zf=max(zb,wt or -99);column(k,p,1.35 if wt is None else 2.2,1.25 if wt is None else 2.1,zf-2.,zf+(.35 if wt is None else 1.1),hx('#b9b4a4'))
                for v in(-.55,.55):box(k,(p[0]+math.cos(a)*v,z-d-.05,p[1]+math.sin(a)*v),a,.45,.06,.28,hx('#4a4f4c'))
def uedge(q,o_):
    """桥台那条线上，贴地路段的地做到离中线多远：山坡的外边；出入口那里看匝道的土做到哪里"""
    sg=q-o_*.3;r={}
    for e in(-1,1):
        z=[v for v in EDGES if v[2]==e and min(abs(v[0]-q),abs(v[1]-q))<.6]
        if z:r[e]=float(np.interp(sg,z[0][3],z[0][4]));continue
        if istun(q) or any(abs(abs(q-v)-EXT)<8 for w in TUNS for v in w):r[e]=75.;continue
        u=np.arange(15.5,140,.5);p=xy(np.full(len(u),sg),e*u);k=sh.contains_xy(ZPU(),p[:,0],p[:,1]);r[e]=float(u[np.argmin(k)]) if not k.all() else 140.
    return r
_zp=[]
def ZPU():
    if not _zp:_zp.append(sh.union_all([sh.make_valid(sh.Polygon(p[0],[r for r in p[1:] if len(r)>3])) for p in sys.modules['exitmesh'].ZP]).buffer(.05));sh.prepare(_zp[0])
    return _zp[0]
def eprof(q,o_,U):
    """桥台那条线上，贴地路段的横断面（跟 verge 同一条），外边以外就是原来的地"""
    sg=np.full(len(U),q-o_*.05);h=np.zeros(len(U));out=np.zeros(len(U),bool);ue=uedge(q,o_)
    for e in(-1,1):k=U*e>0;a=np.abs(U[k]);H_,n_=gh(sg[k],e,a);h[k]=np.where(a>ue[e],n_,H_);out[k]=a>ue[e]-.5
    return h,out
def cone(q,o_):
    """桥台前面的土坡：从台身往桥下 1:1.5 落到原来的地，落到接上为止；接不上就改 1:1.2。有旧路、匝道的地方让开"""
    s=q+o_*(np.r_[-.08,.60,np.arange(1.5,24,1.5),np.arange(25.5,61,3.)]);s=s[(s>1)&(s<L-1)];oq=next(b if o_>0 else a for a,b in BRG if min(abs(a-q),abs(b-q))<.5);hf=abs(oq-q)/2;short=hf<62
    nr_=any((np.hypot(*(r.P-xy(q,0.)).T)<75).any() for r in EX_.RAMPS)
    if nr_:s=s[np.abs(s-q)<24.5]
    if short and np.abs(s-q).max()>=hf:s=s[np.abs(s-q)<hf-.4];s=np.r_[s,q+o_*hf]          # 短桥：两头的土坡在中间碰头
    else:short=False
    ue_=[e*(v+x) for q_,w_ in([(q,o_)]+([(oq,-o_)] if short else [])) for e,v in uedge(q_,w_).items() for x in(-.06,.06) if 15<v<(38 if nr_ else 135)]
    U=np.r_[-140:-76:8,-76:-40:6,-40:-14:4,-13.9,-8,0,8,13.9,18:41:4,46:77:6,84:141:8].astype(float);U=U[np.abs(U)<40.5] if nr_ else U;U=np.unique(np.r_[U,ue_]);S_=np.repeat(s[:,None],len(U),1);UU=np.broadcast_to(U,S_.shape);P=xy(S_,UU);nz=hm(P[...,0],P[...,1])-cz(S_);a=np.abs(UU);lim=np.full(S_.shape,99.);pts=sh.points(P)
    for T,LN_,wd in((clash.TR,clash.ln,clash.wd),(clash.TL,clash.rl,None)):
        for i,j in zip(*T.query(pts.ravel(),'dwithin',16.)):
            dd=LN_[j].distance(pts.ravel()[i])-(wd[j] if wd else 2.6)-.8;r=np.unravel_index(i,S_.shape);lim[r]=min(lim[r],max(0.,dd)*.9)
    d=depth(np.clip(s,*((q+.01,1e9) if o_>0 else (-1e9,q-.01))))[:,None];ends=[(q,)+eprof(q,o_,U)]+([(oq,)+eprof(oq,-o_,U)] if short else []);cl=np.full(S_.shape,99.)
    for q_,pv,out in ends:          # 挖：桥底下挖到梁底，两边跟着贴地路段的坡走
        ds=np.abs(S_-q_);cl=np.minimum(cl,np.where(a<14,-d-.5,np.maximum(pv,-1.2+(a-14)/1.25)+np.where(out,ds/1.25,0)))
    for k1 in(1.5,1.2,1.):
        t=np.full(S_.shape,-99.)
        for q_,pv,out in ends:t=np.maximum(t,np.where(a<14,-2.3,pv)-np.abs(S_-q_)/(1.5 if short else k1))
        h=np.maximum(nz,np.minimum(t,nz+lim));h2=np.minimum(h,cl)
        for r in EX_.RAMPS:          # 匝道从桥头的土坡旁边过：土让到匝道面以下
            if abs(float(np.median(r.s))-q)>700:continue
            dd,i=cKDTree(r.P).query(P.reshape(-1,2));h2=np.where((dd<r.h[i]+8).reshape(h2.shape),np.minimum(h2,(r.z[i]-.14+np.maximum(dd-r.h[i]-1.9,0)*.9).reshape(h2.shape)-cz(S_)),h2)
        D=np.abs(h2-nz)>.06
        if short or max(np.abs(h2-nz)[-1].max(),np.abs(h2-nz)[:,0].max(),np.abs(h2-nz)[:,-1].max())<.3:break
    LOWB.append((q,float((nz-cl)[a<14].max())))
    i1=min(len(s)-2,max(3,int(np.flatnonzero(D.any(1)).max())+1 if D.any() else 3)) if not short else len(s)-1;j=np.flatnonzero(D.any(0));c0=int(np.searchsorted(U,-13.9));c1=int(np.searchsorted(U,13.9));j0=max(1,min(int(j.min())-1 if len(j) else c0-1,c0-1));j1=min(len(U)-2,max(int(j.max())+1 if len(j) else c1+1,c1+1))
    lp=max(float(np.abs(h2-nz)[i1,j0:j1+1].max()),float(np.abs(h2-nz)[:i1+1,[j0,j1]].max()));GAPC.append((q,o_,round(lp,1)))
    h3=h2.copy();s=s.copy()
    if not short:s[i1+1]=s[i1]+o_*1.3
    U=U.copy();U[j0-1]=U[j0]-1.3;U[j1+1]=U[j1]+1.3          # 外面多伸一圈，压到原来的地下面
    s=s[:i1+(1 if short else 2)];U=U[j0-1:j1+2];S_=np.repeat(s[:,None],len(U),1);P=xy(S_,np.broadcast_to(U,S_.shape));h3=h3[:len(s),j0-1:j1+2];nn=hm(P[...,0],P[...,1])-cz(S_)
    if not short:h3[-1]=nn[-1]-.25
    h3[:,0]=nn[:,0]-.25;h3[:,-1]=nn[:,-1]-.25;a=np.abs(U)
    for r in EX_.RAMPS:
        if abs(float(np.median(r.s))-q)<700:dd,i=cKDTree(r.P).query(P.reshape(-1,2));h3=np.where((dd<r.h[i]+8).reshape(h3.shape),np.minimum(h3,(r.z[i]-.14+np.maximum(dd-r.h[i]-1.9,0)*.9).reshape(h3.shape)-cz(S_)),h3)
    cv=gcol(P[...,0],P[...,1],h3+cz(S_));sw=float(SANDW(q));i_=np.argsort(s)
    sweep('沙地' if sw>.5 else '草地',s[i_],U,h3[i_],(0,1),((cv[:,1:]+cv[:,:-1])/2)[i_],ao=np.where(a<14,.72,1.),smooth=True,uv='xy',coll=True);I,J_=len(s)-(1 if short else 2),len(U)-2
    CONES.append((q,o_,[P[i,j].round(2).tolist() for i,j in [(i,1) for i in range(I+1)]+[(I,j) for j in range(2,J_+1)]+[(i,J_) for i in range(I-1,-1,-1)]]))
GAPC=[]
LOWB=[];CONES=[]
def endface(q,o_):
    """填土那一头的竖面：桥台翼墙外边到山坡外边，封到原来的地面下"""
    s1=q-o_*.06
    for e in(-1,1):
        E_=[z for z in EDGES if z[2]==e and min(abs(z[0]-q),abs(z[1]-q))<.6]
        if not E_:continue
        z=E_[0];ue=float(np.interp(s1,z[3],z[4]));U=np.linspace(13.0,ue,16)
        if ue<13.3:continue
        H_,_n=gh(np.full((1,16),s1),e,(U-float(du(np.array([s1]),e)[0]))[None]);top=float(cz(s1))+np.minimum(H_[0],0.)-.012;P=xy(np.full(16,s1),e*U);bot=np.minimum(hm(P[:,0],P[:,1]),top)-1.6;_,t_,_2=fr(s1);N=np.array([t_[0]*o_,0,t_[1]*o_]);X=[];
        for i in range(15):
            a,b,c,d=(P[i,0],top[i],P[i,1]),(P[i+1,0],top[i+1],P[i+1,1]),(P[i+1,0],bot[i+1],P[i+1,1]),(P[i,0],bot[i],P[i,1]);f=np.array([a,b,c,a,c,d])
            if np.cross(f[1]-f[0],f[2]-f[0])@N<0:f=f[[0,2,1,3,5,4]]
            X.append((f,U[[i,i+1,i+1,i,i+1,i]]))
        V=np.concatenate([x[0] for x in X]);soup(tk(s1),'石',V,np.tile(N,(len(V),1)),np.c_[np.concatenate([x[1] for x in X]),V[:,1]],np.tile(hx('#b5ab97'),(len(V),1)),np.full(len(V),.85))
# ================= 牌子
SG=[json.load(open(MK+'/../gd/高速隧道/共用/路牌.json')),json.load(open(HERE+'路牌2.json'))]
def plate(s,e,u,h,n,dirn,shape='方',k=1.,back=.10,tilt=0.):
    q=0 if n in SG[0]['格子'] else 1;J=SG[q];w,hh=(v*k for v in J['大小'][n]);x,y,cw,ch=J['格子'][n];Wt,Ht=J['图'];c_,t,nr=fr(s);p=xy(s,e*u);nn=np.array([-t[0]*dirn,0,-t[1]*dirn]);uu=np.cross([0,1.,0],nn);c=np.array([p[0],float(cz(s))+h,p[1]])+nn*back;up_=np.array([0,1.,0])
    if shape=='圆':a=np.linspace(0,2*np.pi,25)[:-1];r=np.c_[np.cos(a),np.sin(a)]*w*.492
    elif shape=='三角':r=np.array([(-w/2+.012,-hh/2+.012),(w/2-.012,-hh/2+.012),(0,hh/2-.014)])
    elif shape=='倒三角':r=np.array([(0,-hh/2+.014),(w/2-.012,hh/2-.012),(-w/2+.012,hh/2-.012)])
    else:b_=min(.10*k,w*.09);r=np.array([(sx_*(w/2-b_)+b_*math.cos(v),sy_*(hh/2-b_)+b_*math.sin(v)) for sx_,sy_,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for v in np.radians(np.linspace(t0,t0+90,4))])
    m=len(r);F=c+uu*r[:,:1]+up_*r[:,1:];B=F-nn*.018;kk=tk(s);rl=np.roll(r,-1,0)
    def tri_(mat,V,N,UV,C):
        V=np.array(V);f=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);N=np.array(N);b_=(f*N).sum(1)<0;V[b_]=V[b_][:,[0,2,1]];UV=np.array(UV);UV[b_]=UV[b_][:,[0,2,1]];soup(kk,mat,V.reshape(-1,3),np.repeat(N,3,0),UV.reshape(-1,2),np.tile(C,(len(V)*3,1)),np.ones(len(V)*3))
    tx=lambda a:((x+1.5+(a[0]/w+.5)*(cw-3))/Wt,(y+1.5+(.5-a[1]/hh)*(ch-3))/Ht);o=c-nn*.018;gy=hx('#9aa19c')
    tri_('路牌' if q==0 else '路牌2',[(c,F[i],F[(i+1)%m]) for i in range(m)],[nn]*m,[(tx((0,0)),tx(r[i]),tx(rl[i])) for i in range(m)],(1,1,1))
    tri_('漆',[(o,B[i],B[(i+1)%m]) for i in range(m)],[-nn]*m,[((0,0),)*3]*m,gy);sd=[uu*(r[i]+rl[i])[0]+up_*(r[i]+rl[i])[1] for i in range(m)]
    tri_('漆',[v for i in range(m) for v in((F[i],F[(i+1)%m],B[(i+1)%m]),(F[i],B[(i+1)%m],B[i]))],[v/np.linalg.norm(v) for v in sd for _ in(0,1)],[((0,0),)*3]*2*m,gy*.95)
SIGN=[]
def sidesign(s,e,names,dirn):
    """路边的牌：避开灯、桥台、急流槽；names 从上往下"""
    for o in sorted(np.arange(-24,25,2),key=abs):
        q=s+o
        if min(abs(q-t) for t in LS_)>3 and all(abs(q-a)>9 for a,_ in ABUT) and all(abs(q-c)>1.6 or e!=f for c,f in CHU) and all(abs(q-t[0])>5 or e!=t[1] for t in SIGN) and not any(f==e and x-1<q<y+1 for x,y,f in OPENS):break
    s=q;d=float(du(np.array([s]),e)[0]);br=onbr(s);u=13.42 if not br else 13.36;z=2.1;Ls=[]
    for n,sh_ in names[::-1]:h=(SG[0] if n in SG[0]['大小'] else SG[1])['大小'][n][1];Ls.append((n,sh_,z+h/2));z+=h+.05
    put(s,'牌杆',u+d,e,sy=z-.10)
    if br:put(s,'桥灯托座',13.40+d,e)
    for n,sh_,y in Ls:plate(s,e,u+d,y,n,dirn,sh_,back=.085)
    SIGN.append((s,e,[n for n,_ in names]))
def freesign(k,p,z,t,names):
    """不在高速上的路边牌：p 位置，t 车往哪边走"""
    nn=np.array([-t[0],0,-t[1]]);uu=np.cross([0,1.,0],nn);y=2.1
    for n,sh_ in names:
        J=SG[0] if n in SG[0]['格子'] else SG[1];w,hh=J['大小'][n];x,yy,cw,ch=J['格子'][n];Wt,Ht=J['图'];c=np.array([p[0],z+y+hh/2,p[1]])+nn*.085;a=np.linspace(0,2*np.pi,25)[:-1]
        r=np.c_[np.cos(a),np.sin(a)]*w*.492 if sh_=='圆' else np.array([(0,-hh/2+.014),(w/2-.012,hh/2-.012),(-w/2+.012,hh/2-.012)]) if sh_=='倒三角' else np.array([(-w/2,-hh/2),(w/2,-hh/2),(w/2,hh/2),(-w/2,hh/2)]);F=c+uu*r[:,:1]+np.array([0,1.,0])*r[:,1:];m=len(r);tx=lambda q:((x+1.5+(q[0]/w+.5)*(cw-3))/Wt,(yy+1.5+(.5-q[1]/hh)*(ch-3))/Ht)
        for mat,nr,dd,cl in(('路牌' if J is SG[0] else '路牌2',nn,0.,(1,1,1)),('漆',-nn,.018,hx('#9aa19c'))):
            V=np.array([(c-nn*dd,F[i]-nn*dd,F[(i+1)%m]-nn*dd) for i in range(m)]);UV=np.array([(tx((0,0)),tx(r[i]),tx(r[(i+1)%m])) for i in range(m)]);b=(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])*nr).sum(1)<0;V[b]=V[b][:,[0,2,1]];UV[b]=UV[b][:,[0,2,1]];soup(k,mat,V.reshape(-1,3),np.tile(nr,(3*m,1)),UV.reshape(-1,2),np.tile(cl,(3*m,1)),np.ones(3*m))
        y+=hh+.05
    T_[k].I.setdefault('牌杆',[]).append((p[0],z,p[1],math.atan2(t[1],t[0]),0,1.,y-.10,1.,1,1,1))
def signs():
    side=lambda dirn:-1 if dirn>0 else 1          # 靠左走：往沿线大的方向开的在左边（u 负）
    for a,b in TUNS:sidesign(a-150,side(1),[('隧道','三角'),('150 m','方')],1);sidesign(b+150,side(-1),[('隧道','三角'),('150 m','方')],-1);sidesign(b+75,side(1),[('限速70','圆')],1);sidesign(a-75,side(-1),[('限速70','圆')],-1)
    for k in range(1,int(L/100)):
        s=k*100.
        if s<S0+5 or s>S1-5 or any(a-EXT<s<b+EXT for a,b in TUNS):continue
        for e in(-1,1):
            d=float(du(np.array([s+.5]),e)[0]);n=f'K{k/10:g}';br=onbr(s+.5)
            if any(f==e and x<s<y for x,y,f in OPENS):continue
            if any(abs(s+.5-q)<1.6 for q in LS_):continue
            if br:put(s+.5,'里程柱桥',12.95+d,e);plate(s+.5,e,12.95+d,1.72,n,-e,k=.72,back=.03)
            else:put(s+.5,'里程柱',13.11+d,e);plate(s+.5,e,13.11+d,1.32,n,-e,back=.05)
    for s,e in BAY_:
        put(s,'求救电话',13.55+BAYW,e);di=-e;sidesign(s-di*500 if S0<s-di*500<S1 and not any(a-60<s-di*500<b+60 for a,b in TUNS) else s-di*120,e,[('停车湾','方')],di)
    # 弯道：半径 320 米以内的弯，弯前 120 米一块黄色箭头牌，弯里外侧每 24 米一块
    k=np.abs(CUR)>1/320;i=np.flatnonzero(np.diff(np.r_[0,k.astype(int),0]));BEND.extend((float(g[a]),float(g[b-1]),round(float(1/np.abs(CUR[a:b]).max()))) for a,b in zip(i[::2],i[1::2]) if g[b-1]-g[a]>30)
    for a,b,r in BEND:
        if any(x-EXT<b and a<y+EXT for x,y in TUNS):continue
        sg=int(np.sign(CUR[int((a+b))]))          # 正：往右弯，外侧在左边
        for q in np.arange(a,b,24.):
            if S0<q<S1:
                o=-sg;di=-1 if o>0 else 1          # 外侧那条车道的方向
                sidesign(q,o,[('弯道右' if sg*di>0 else '弯道左','方')],di)
    for s,di in((S0+40,1),(S1-40,-1)):sidesign(s,side(di),[('起点','方')],di)
    for s,di in((S0+1000,-1),(S1-1000,1)):sidesign(s,side(di),[('终点','方')],di)
BEND=[]
# ================= 植物：石墙后面的花台、山坡
PL=json.load(open(HERE+'植物表.json')) if os.path.exists(HERE+'植物表.json') else None
def plants():
    for a,b,e,c,on,w in WALLS:
        r=np.random.default_rng(int(a)*2+(e>0));gs=[i for i,v in enumerate(on) if v and min(w[i],w[i+1])>1.1]
        def one(nm,s,u,z,sink):
            if any(abs(s-q)<1.1+.3*z and e==f and u<28 for q,f in CHU):return
            d=float(du(np.array([s]),e)[0]);h=float(gh(np.array([s]),e,np.array([u]))[0][0]);put(s,nm,u+d,e,h=h-sink,sx=z,sy=z,sz=z,slope=0.,yaw=r.uniform(0,6.28))
        des=SANDW((a+b)/2)>.5;bs=['旱0','旱1','旱2','旱3'] if des else ['灌木2','灌木3','灌木0','灌木2'];fl=['旱花0','旱花1'] if des else ['花0','花1','花2','花3'];st=['红石0','红石1'] if des else ['石头0','石头1','石头2'];hw=(c[1]-c[0])/2 if len(c)>1 else 2.5
        run=0
        for i in gs:
            if run<=0:run=int(r.integers(1,4)) if r.uniform()<.68 else -1;kn=bs[r.integers(4)];fk=fl[r.integers(len(fl))]
            if run>0:
                x=c[i]-hw+r.uniform(0,.5)
                while x<c[i]+hw:
                    z=r.uniform(.62,1.02)*(.8 if des else 1.);one(kn if r.uniform()<.8 else bs[r.integers(4)],x,r.uniform(15.78,16.25),z,.10*z)
                    for _ in range(int(r.integers(1,4))):one(fk,x+r.normal(0,.6),r.uniform(15.55,16.7),r.uniform(.85,1.35),.02)
                    x+=z*r.uniform(.9,1.5)*(1.5 if des else 1)
                run-=1
            else:
                run+=1
                for _ in range(int(r.integers(2,7))):one(fk,r.uniform(c[i]-hw,c[i]+hw),r.uniform(15.55,17.4),r.uniform(.8,1.3),.02)
                run=0
        # 坡上：一丛一丛
        s=np.arange(a,b,5.);u=uend(s,e)
        for _ in range(int((b-a)*.10*(0.6 if des else 1))):
            q=r.uniform(a+1,b-1);um=np.interp(q,s,u)+4
            if um<20 or kst(q,e)>.3:continue
            v=r.uniform(18,min(um,44));kn=bs[r.integers(4)];n=int(r.integers(2,7));wd=.8+.16*n;fk=fl[r.integers(len(fl))]
            for j in range(n+5):
                y,v2=q+r.normal(0,wd),v+r.normal(0,wd*.7)
                if not(a<y<b) or v2<17.4:continue
                if abs(float(gh(np.array([y]),e,np.array([v2]))[0][0]))<.0:continue
                z=r.uniform(.65,1.25) if j else r.uniform(1.2,1.9);one(kn,y,v2,z,.36*z) if j<n else one(fk,y,v2,r.uniform(.85,1.45),.03)
            if r.uniform()<.5:one(st[r.integers(len(st))],q+1.5,v,r.uniform(.6,1.4),.12)
# ================= 照顺序做
def build():
    relamp()
    ed=sorted(set([S0,S1]+[q for a,b in BRG+GND for q in(a,b)]))
    for a,b in GND:
        deck(a,b,False);dashes(a,b)
        for e in(-1,1):
            for x,y in openings(a,b,e):
                for x2,y2,ns_ in splitz(x,y,e):verge(x2,y2,e,ns_)
                rails(x+(.9 if any(abs(x-q[1])<.1 for q in BRG) else 0),y-(.9 if any(abs(y-q[0])<.1 for q in BRG) else 0),e,False,end0=x>a+1 or x==S0,end1=y<b-1 or y==S1)
    for a,b in BRG:
        bridge(a,b);deck(a,b,True);dashes(a,b)
        for e in(-1,1):
            for x,y in openings(a,b,e):rails(x+(.9 if x==a else 0),y-(.9 if y==b else 0),e,True)
    piers()
    for q,o in ABUT:endface(q,o)
    for x,y,e in OPENS:          # 开口里外侧车道刚开始变宽的地方：底下垫一层水泥
        for a,b in GND:
            lo,hi=max(a,x-.5),min(b,y+.5)
            if hi-lo>1:sweep('石',stations(lo,hi),[e*13.0,e*14.97],[-.10,-.10],(0,1),CLN,coll=True)
    for x,z,y,nx,ny,s,e in LAMP:
        k=tk(s);a=math.atan2(ny,nx);cl=hx(STY[region(s)][0])
        for nm,c_ in(('灯杆',(1,1,1)),('灯圈',cl)):T_[k].I.setdefault(nm,[]).append((x,z,y,a,0.,1.,1.,1.,*c_))
        if e and onbr(s):put(s,'桥灯托座',13.40+float(du(np.array([s]),e)[0]),e)
    for a,b,f in NET['wall']:
        f=int(f)
        for q in np.arange(a+2,b-1,4.):
            if any(x-EXT<q<y+EXT for x,y in TUNS) or any(ff==f and x<q<y for x,y,ff in OPENS):continue
            br=onbr(q);NW.append((q,f,br));put(q,'隔音墙',14.90+float(du(np.array([q]),f)[0]),f) if not br else put(q,'隔音墙桥',13.80+float(du(np.array([q]),f)[0]),f)
    import exitmesh;exitmesh.build()
    for q,o in ABUT:cone(q,o)
    signs();plants();trench();offramp();seal();upright()
NW=[]
import struct
def relamp():
    global LQ,LT
    LAMP.extend(_exl());LQ=np.array([(x+a*LARM,z+LHH+.06,y+b*LARM,a,b) for x,z,y,a,b,s,e in LAMP]);LT=cKDTree(LQ[:,[0,2]])
def savetile(path,M,org):
    """写 glb：每种材质一块，点合在一起"""
    J=dict(asset=dict(version='2.0',generator='line.py'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='段',mesh=0)],meshes=[dict(name='段',primitives=[])],accessors=[],bufferViews=[],buffers=[],materials=[]);bf=bytearray();nt=0
    def acc(a,t,tg,ct,mm=False,nz=False):
        a=np.ascontiguousarray(a);
        while len(bf)%4:bf.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(bf),byteLength=a.nbytes,target=tg));bf.extend(a.tobytes());d=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=t)
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        if nz:d['normalized']=True
        J['accessors'].append(d);return len(J['accessors'])-1
    for m,v in M.items():
        P,N,U,C_,A=[np.concatenate([q[i] for q in v]) for i in range(5)];U2=np.c_[np.zeros(len(P)),1+np.clip(light(P,N),0,4)/8];P=P-org;K=np.c_[np.round(P,3),np.round(N,2),np.round(U,2),np.round(U2[:,1],3),np.round(C_,2),np.round(A,2)];_,ix,inv=np.unique(K,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();nt+=len(inv)//3
        big=len(ix)>65535;J['materials'].append(dict(name=m,pbrMetallicRoughness=dict(metallicFactor=0.,roughnessFactor=1.)))
        at=dict(POSITION=acc(P[ix].astype(np.float32),'VEC3',34962,5126,True),NORMAL=acc(N[ix].astype(np.float32),'VEC3',34962,5126),TEXCOORD_0=acc(U[ix].astype(np.float32),'VEC2',34962,5126),TEXCOORD_1=acc(U2[ix].astype(np.float32),'VEC2',34962,5126),COLOR_0=acc((np.clip(np.c_[C_,A][ix],0,1)*65535).astype(np.uint16),'VEC4',34962,5123,nz=True))
        J['meshes'][0]['primitives'].append(dict(attributes=at,indices=acc(inv.astype(np.uint32 if big else np.uint16),'SCALAR',34963,5125 if big else 5123),material=len(J['materials'])-1))
    while len(bf)%4:bf.append(0)
    J['buffers']=[dict(byteLength=len(bf))];j=json.dumps(J,ensure_ascii=False).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bf),0x004E4942)+bytes(bf));return nt
def farground(M,o,C,cell=7.):
    """远处的地面：近处那层草地、沙地、水泥边和匝道路面并成 7 米一格的粗三角形，挖掉的地形才不会露白"""
    V=[];N=[];K=[]
    for m in('草地','沙地','石','柏油'):
        for q in M.get(m,[]):
            p=np.asarray(q[0],float).reshape(-1,3,3);n=np.asarray(q[1],float).reshape(-1,3,3)[:,0,1];k=n>.25
            if m in('石','柏油'):w=su(p[:,:,0].mean(1),p[:,:,2].mean(1))[1];k&=np.abs(w)>13.3
            V.append(p[k]);K.append(np.asarray(q[3],float).reshape(-1,3,3)[k].mean(1)*(.93 if m!='柏油' else 1.)+(0 if m!='柏油' else 0))
    if not V or not sum(len(v) for v in V):return []
    V=np.concatenate(V);K=np.concatenate(K);P=V.reshape(-1,3);_,i=np.unique(np.round(P[:,[0,2]]/.05).astype(np.int64),axis=0,return_inverse=True);i=i.ravel().reshape(-1,3)
    e=np.sort(np.concatenate([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]),1);ue,ct=np.unique(e,axis=0,return_counts=True);bd=np.zeros(i.max()+1,bool);bd[ue[ct==1].ravel()]=True;b=bd[i.ravel()]
    _,c=np.unique(np.floor(P/[cell,1e9,cell]).astype(np.int64),axis=0,return_inverse=True);c=c.ravel();n=c.max()+1;w=np.where(b,1.,1e-5);W=np.bincount(c,w,n);R=np.stack([np.bincount(c,w*P[:,j],n)/W for j in range(3)],1);R[:,1]-=.12
    t=c.reshape(-1,3);k=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t=t[k];K=K[k];_,f=np.unique(np.sort(t,1),axis=0,return_index=True);t=t[f];K=K[f];T=R[t];a=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1];k=np.abs(a)>.5;T=T[k];a=a[k];K=K[k];T[a<0]=T[a<0][:,[0,2,1]]
    C.append(np.repeat(np.clip(K,0,1),3,0));return [(T-o).reshape(-1,3)]
def far(IX):
    """远处看的：每段一个小模型（路面、中间的绿、桥的侧面和底、桥墩一根一个方柱），近处的段读进来时藏起来"""
    M={}
    for k in range(NT):
        if IX['段'][k] is None:continue
        o=np.array(IX['段'][k]['原点']);V=[];C=[]
        def quad(P,c):V.append(np.asarray(P,float)[[0,1,2,0,2,3]]);C.append(np.tile(c,(6,1)))
        s=np.unique(np.r_[np.arange(max(S0,k*TL),min(S1,(k+1)*TL)+.1,20.),min(S1,(k+1)*TL),[v for a,b in BRG for v in(a,b) if k*TL<v<(k+1)*TL]])
        for a,b in zip(s[:-1],s[1:]):
            m=(a+b)/2
            if b-a<.05 or any(x<m<y for x,y in TUNS):continue
            p=lambda q,u,h:np.r_[xy(q,u)[0],cz(q)+h,xy(q,u)[1]]-o
            for u0,u1,c,h in((-13.2,-1.1,ASP,-.06),(-1.1,1.1,HEDGE,.7),(1.1,13.2,ASP,-.06)):quad([p(a,u0,h),p(a,u1,h),p(b,u1,h),p(b,u0,h)],c)
            if onbr(m):
                d=float(depth(m))
                for e in(-1,1):
                    q=[p(a,e*13.3,1.),p(b,e*13.3,1.),p(b,e*13.3,-1.),p(a,e*13.3,-1.)];quad(q if e<0 else q[::-1],GIRD*.9);q=[p(a,e*13.2,-1.),p(b,e*13.2,-1.),p(b,e*9.,-d),p(a,e*9.,-d)];quad(q if e<0 else q[::-1],GIRD*.7)
                quad([p(a,-9,-d),p(b,-9,-d),p(b,9,-d),p(a,9,-d)],GIRD*.6)
        for x,y,z0,z1 in PIL:
            if tk(float(su(x,y)[0][0]))!=k:continue
            for q in range(4):
                a,b=math.pi/2*q+.785,math.pi/2*(q+1)+.785;r=1.15;quad([(x+math.cos(a)*r-o[0],z0,y+math.sin(a)*r-o[2]),(x+math.cos(a)*r-o[0],z1,y+math.sin(a)*r-o[2]),(x+math.cos(b)*r-o[0],z1,y+math.sin(b)*r-o[2]),(x+math.cos(b)*r-o[0],z0,y+math.sin(b)*r-o[2])],GIRD*.8)
        V.extend(farground(T_[k].M,o,C))
        if V:
            V=np.concatenate(V);C=np.concatenate(C);M[k]=np.c_[V,C].astype(np.float32);M[k].tofile(OUT+f'远_{k:03d}.bin')
    IX['远']=sorted(M);print('远模型面',sum(len(v)//3 for v in M.values()))
PIL=[];SEAL=[];STEP=[]
def clip(p3,G,lim):          # 三角形拿掉 G 里面的部分；回传剩下的三角形的点（平面坐标）
    d=sh.difference(sh.Polygon(p3[:,[0,2]]),G);o=[]
    for g in sh.get_parts(d):
        if g.geom_type=='Polygon' and g.area>1e-4:o+=[sh.get_coordinates(x)[:3] for x in sh.get_parts(sh.constrained_delaunay_triangles(g))]
    return o
def bary(p3,q):
    a,b,c_=p3[:,[0,2]];M=np.array([b-a,c_-a]).T;w=np.linalg.solve(M,(q-a).T).T;return np.c_[1-w.sum(1),w]
def fine(q):
    v=np.linspace(0,q.L[-1],int(q.L[-1]/.5)+2);return np.stack([np.interp(v,q.L,x) for x in(q.P[:,0],q.P[:,1],q.z,q.h)],1)
def offramp():
    """草和土不能盖到匝道的路面、水泥边上：盖到的切掉"""
    n=0;rp=np.concatenate([fine(q) for q in EX_.RAMPS]);rt=cKDTree(rp[:,:2]);RG=sh.union_all([g for q in EX_.RAMPS for g in getattr(q,'gp',[])]).buffer(-.03)
    if RG.is_empty:return
    PT=[g for g in sh.get_parts(RG)];TR2=sh.STRtree(PT);bb=RG.bounds
    for t in T_:
        for m in('草地','沙地'):
            for i,M in enumerate(t.M.get(m,[])):
                V=np.asarray(M[0]).reshape(-1,3,3);c=V.mean(1)[:,[0,2]];k=np.flatnonzero((rt.query(c)[0]<14))
                if not len(k):continue
                f=np.cross(V[k][:,1]-V[k][:,0],V[k][:,2]-V[k][:,0]);k=k[np.abs(f[:,1])>.2*np.linalg.norm(f,axis=1)];pg=sh.polygons(np.concatenate([V[k][:,:,[0,2]],V[k][:,:1][:,:,[0,2]]],1)) if len(k) else []
                if not len(k):continue
                hit=sh.intersects(pg,RG);z=rp[rt.query(c[k])[1],2];hit&=(V[k][:,:,1].max(1)>z-.13)&(V[k][:,:,1].min(1)<z+4);k=k[hit];pg=np.asarray(pg)[hit]
                if not len(k):continue
                ys=[]
                for v,p in zip(k,pg):
                    T0=[np.asarray(x[v*3:v*3+3],float) for x in M];G=sh.union_all([PT[j] for j in TR2.query(p,'intersects')])
                    for tri in clip(V[v],G,None):
                        try:y=[bary(V[v],tri)@x for x in T0]
                        except np.linalg.LinAlgError:continue
                        ys.append(y if np.cross(y[0][1]-y[0][0],y[0][2]-y[0][0])[1]>0 else [x[[0,2,1]] for x in y])
                n+=len(k);g=np.ones(len(V),bool);g[k]=False;t.M[m][i]=tuple(np.concatenate([np.asarray(x)[np.repeat(g,3)]]+([np.concatenate([y[j] for y in ys])] if ys else [])) for j,x in enumerate(M))
    print('匝道上的草切掉',n)
TR_=[]
def trench():
    """旧路、铁路从高速底下或坡里过：路宽加两边 0.5 米的地方，盖住路的土切掉，底下铺到路面高，两边切口砌石墙"""
    import embreex.rtcore_scene as rts,ctx
    from embreex.mesh_construction import TriangleMesh
    HO=sh.union_all([sh.box(-1,-1,0,0)]);GR=('草地','沙地','石');key=[(t,m,i) for t in T_ for m in GR for i in range(len(t.M.get(m,[])))];V=[t.M[m][i][0].reshape(-1,3,3) for t,m,i in key];n0=np.cumsum([0]+[len(v) for v in V]);V=np.concatenate(V);f=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);up=f[:,1]>.2*np.linalg.norm(f,axis=1);c=V.mean(1)[:,[0,2]];COR=[]
    near=sh.STRtree([sh.LineString(C[i:i+201]) for i in range(0,len(C),200)])
    for kind,R_ in(('路',clash.RD),('铁路',clash.RL)):
        for i,r in enumerate(R_):
            a=np.array(r['线形'],float)
            if not len(near.query(sh.LineString(a[:,:2]),'dwithin',160)):continue
            w=(clash.wd[i] if kind=='路' else 2.7)+.5;d=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];t_=np.arange(0,d[-1]+.5,1.);P=np.stack([np.interp(t_,d,a[:,k]) for k in range(3)],1)
            if len(t_)<4:continue
            g_=np.gradient(P[:,:2],axis=0);g_/=np.maximum(np.hypot(*g_.T),1e-9)[:,None];N=np.c_[-g_[:,1],g_[:,0]];o=P[:,:2].mean(0);m=up&(np.abs(c-o)<np.abs(P[:,:2]-o).max(0)+30).all(1)
            if not m.any():continue
            sc=rts.EmbreeScene();TriangleMesh(sc,(V[m]-[o[0],0,o[1]]).astype(np.float32));b=np.zeros(len(t_),bool)
            for e in np.linspace(-1,1,7):
                Q=P[:,:2]+N*e*w;dd=sc.run(np.c_[Q[:,0]-o[0],P[:,2]+14,Q[:,1]-o[1]].astype(np.float32),np.tile([0,-1.,0],(len(Q),1)).astype(np.float32),np.full(len(Q),60,np.float32),query='DISTANCE');b|=(dd<59)&(14-dd>.0)
            for z in r.get('分段',[]) if kind=='路' else []:
                if z['位置']=='隧道里':b&=~((t_>=z['起']-1)&(t_<=z['止']+1))
            s,u=su(P[:,0],P[:,1]);b&=np.abs(u)<150;b&=P[:,2]<cz(s)+1.5          # 从高速上面过的不算
            if kind=='路' and r.get('名字') and '引路' in str(r['名字']) and False:continue
            b=np.convolve(b,np.ones(5),'same')>0;k=np.flatnonzero(b)
            for g1 in np.split(k,np.flatnonzero(np.diff(k)>4)+1) if len(k) else []:
                if len(g1)<2:continue
                a_=np.arange(g1[0],g1[-1]+1);COR.append((kind,i,P[a_],N[a_],w,sh.make_valid(sh.Polygon(np.r_[P[a_,:2]+N[a_]*w,(P[a_,:2]-N[a_]*w)[::-1]])).buffer(0)))
    if not COR:return
    for n,(kind,i,P,N,w,G) in enumerate(COR):          # 匝道贴着旧路并进去的地方不切
        tr=cKDTree(P[:,:2]);o=[]
        for q in EX_.RAMPS:
            dd,ii=tr.query(q.P);k=(dd<20)&(np.abs(q.z-P[ii,2])<1.6);k=k[:-1]&k[1:]
            w1=q.h+np.where(q.tip and q.rs>0,.45+q.we[1],.1);w2=q.h+np.where(q.tip and q.rs<0,.45+q.we[-1],.1);o+=[sh.Polygon(np.r_[q.P[j:j+2]+q.N[j:j+2]*w1[j:j+2][:,None],(q.P[j:j+2]-q.N[j:j+2]*w2[j:j+2][:,None])[::-1]]).buffer(.05) for j in np.flatnonzero(k)]
        if o:COR[n]=(kind,i,P,N,w,sh.union_all([g for g in sh.get_parts(sh.make_valid(G.difference(sh.union_all(o)))) if g.geom_type=='Polygon' and g.area>.3]))
    rp=np.concatenate([fine(q) for q in EX_.RAMPS]) if EX_.RAMPS else np.zeros((1,4));rt=cKDTree(rp[:,:2]);pt=sh.STRtree(sh.points(c));drop=np.zeros(len(V),bool);NEWT={}
    KT_=lambda Pz:(cKDTree(Pz[:,:2]),Pz[:,2])
    def zr(cr,q):tr,z=KT_(cr[2]);return z[tr.query(q)[1]]
    for cr in COR:
        kind,i,P,N,w,G=cr;G=G.buffer(0);bx=sh.box(*G.bounds).buffer(12);J=pt.query(bx,'intersects');J=J[up[J]|(np.linalg.norm(f[J],axis=1)>0)];J=J[sh.intersects(sh.polygons(np.concatenate([V[J][:,:,[0,2]],V[J][:,:1][:,:,[0,2]]],1)),G)];top=V[J][:,:,1].max(1);J=J[(top>zr(cr,c[J])-.05)&(V[J][:,:,1].min(1)<zr(cr,c[J])+16)];dd,ii=rt.query(c[J]);J=J[~((dd<rp[ii,3]+2.2)&(V[J].mean(1)[:,1]>rp[ii,2]-2.4)&(rp[ii,2]>zr(cr,c[J])+3.))]
        for v in J:
            e=int(np.searchsorted(n0,v,'right')-1)
            if drop[v]:continue          # 两条路的角上，前一条已经切过
            if not up[v]:          # 竖的面：中点在里面就拿掉
                if G.contains(sh.Point(c[v])):drop[v]=True
                continue
            drop[v]=True;t,m,i2=key[e];q=v-n0[e];T0=[x[q*3:q*3+3] for x in t.M[m][i2]]
            for tri in clip(V[v],G,None):
                try:W=bary(V[v],tri)
                except np.linalg.LinAlgError:continue
                y=[W@np.asarray(x,float) for x in T0];F=np.cross(y[0][1]-y[0][0],y[0][2]-y[0][0])
                if F[1]<0:y=[x[[0,2,1]] for x in y]
                NEWT.setdefault((id(t),m),(t,m,[]))[2].append(y)
        kk=tk(float(su(*P[len(P)//2,:2])[0][0]));sw=float(SANDW(float(su(*P[len(P)//2,:2])[0][0])))
        # 底：铺在路面下 8 厘米
        for j in range(len(P)-1):
            A=[P[j,:2]+N[j]*w,P[j+1,:2]+N[j+1]*w,P[j+1,:2]-N[j+1]*w,P[j,:2]-N[j]*w];z=[P[j,2],P[j+1,2],P[j+1,2],P[j,2]];q=np.array([(x[0],zz-.08,x[1]) for x,zz in zip(A,z)]);x=q[[0,1,2,0,2,3]]
            if np.cross(x[1]-x[0],x[2]-x[0])[1]<0:x=x[[0,2,1,3,5,4]]
            soup(kk,'沙地' if sw>.5 else '草地',x,np.tile([0,1.,0],(6,1)),x[:,[0,2]]/2.4,gcol(x[:,0],x[:,2],x[:,1])*.95,np.full(6,.85))
            T_[kk].C.append(x)
            for i0,i1,n_ in((0,1,N[j]),(2,3,-N[j])):          # 底的两边往下包 0.6 米：旁边的土比路低时不露缝
                y=np.array([q[i0],q[i1],q[i1]-[0,.6,0],q[i0],q[i1]-[0,.6,0],q[i0]-[0,.6,0]]);nn=np.array([n_[0],0,n_[1]])
                if np.cross(y[1]-y[0],y[2]-y[0])@nn<0:y=y[[0,2,1,3,5,4]]
                soup(kk,'石',y,np.tile(nn,(6,1)),y[:,[0,1]],np.tile(EDGE_,(6,1)),np.full(6,.9))
    for j,(t,m,i) in enumerate(key):
        g=drop[n0[j]:n0[j+1]]
        if g.any():t.M[m][i]=tuple(np.asarray(x)[np.repeat(~g,3)] for x in t.M[m][i])
    for t,m,ys in NEWT.values():t.M.setdefault(m,[]).append(tuple(np.concatenate([y[k] for y in ys]) for k in range(5)))
    AG=sh.union_all([cr[5] for cr in COR]);sh.prepare(AG)
    # 切口两边的墙
    V2=np.concatenate([q[0].reshape(-1,3,3) for t in T_ for m in GR for q in t.M.get(m,[])]);f2=np.cross(V2[:,1]-V2[:,0],V2[:,2]-V2[:,0]);u2=f2[:,1]>.2*np.linalg.norm(f2,axis=1);V2=V2[u2];c2=V2.mean(1)[:,[0,2]];mx=0.;nw=0
    for cr in COR:
        kind,i,P,N,w,G=cr;o=P[:,:2].mean(0);m=(np.abs(c2-o)<np.abs(P[:,:2]-o).max(0)+40).all(1);sc=rts.EmbreeScene();TriangleMesh(sc,(V2[m]-[o[0],0,o[1]]).astype(np.float32));kk=tk(float(su(*P[len(P)//2,:2])[0][0]))
        for e in(-1,1):
            E=P[:,:2]+N*e*w;O=E+N*e*.07;nog=~sh.dwithin(sh.points(E),G,.06);dd=sc.run(np.c_[O[:,0]-o[0],P[:,2]+14,O[:,1]-o[1]].astype(np.float32),np.tile([0,-1.,0],(len(E),1)).astype(np.float32),np.full(len(E),60,np.float32),query='DISTANCE');h=np.where(dd<59,14-dd,-9.);h=np.where(sh.contains_xy(AG,O[:,0],O[:,1])|nog,-9.,h)
            for j in range(len(E)-1):
                if max(h[j],h[j+1])<.04:continue
                a,b=E[j],E[j+1];ha,hb=max(h[j],-.1)+.03,max(h[j+1],-.1)+.03;q=np.array([(a[0],P[j,2]-.5,a[1]),(b[0],P[j+1,2]-.5,b[1]),(b[0],P[j+1,2]+hb,b[1]),(a[0],P[j,2]+ha,a[1])]);F=np.array([-N[j][0]*e,0,-N[j][1]*e]);l0=float(j);hh=max(ha,hb);stone=hh>.5
                back=q.copy();back[:,0]+=N[j][0]*e*.35;back[:,2]+=N[j][1]*e*.35;cap=np.array([q[3],q[2],back[2],back[3]])+[0,.02,0]
                for Q_,nn in((q,F),(cap,np.array([0,1.,0]))):
                    x=Q_[[0,1,2,0,2,3]]
                    if np.cross(x[1]-x[0],x[2]-x[0])@nn<0:x=x[[0,2,1,3,5,4]]
                    uv=np.c_[np.repeat(l0,6)+((x[:,[0,2]]-a)@((b-a)/max(np.hypot(*(b-a)),1e-6))),x[:,1]];soup(kk,'石',x,np.tile(nn,(6,1)),uv,np.tile(hx('#b5ab97') if stone else hx('#a39d8c'),(6,1)),np.full(6,.92));T_[kk].C.append(x)
                mx=max(mx,hh);nw+=1
        # 贴着匝道的那一边：从路面砌到匝道面
        for ring in [g.exterior for g in sh.get_parts(G) if g.geom_type=="Polygon"]:
            E=sh.get_coordinates(sh.segmentize(ring,1.));M_=(E[1:]+E[:-1])/2;dd,ii=rt.query(M_);ok=(dd<rp[ii,3]+.5)&(np.abs(rp[ii,2]-zr(cr,M_))<1.7)
            for j in np.flatnonzero(ok):
                a,b=E[j],E[j+1];d_=b-a;ln_=np.hypot(*d_)
                if ln_<.05:continue
                zb=zr(cr,np.array([a,b]));zt=rp[rt.query(np.array([a,b]))[1],2]-.02;q=np.array([(a[0],min(zb[0],zt[0])-.5,a[1]),(b[0],min(zb[1],zt[1])-.5,b[1]),(b[0],max(zt[1],zb[1]-.06),b[1]),(a[0],max(zt[0],zb[0]-.06),a[1])]);F=np.array([-d_[1],0,d_[0]])/ln_
                for sg in(1,-1):
                    x=q[[0,1,2,0,2,3]];x=x if np.cross(x[1]-x[0],x[2]-x[0])@(F*sg)>0 else x[[0,2,1,3,5,4]];soup(kk,'石',x,np.tile(F*sg,(6,1)),np.c_[x[:,0]*d_[0]/ln_+x[:,2]*d_[1]/ln_,x[:,1]],np.tile(CLN,(6,1)),np.full(6,.95))
        s,u=su(P[:,0],P[:,1]);TR_.append((kind,i,round(float(s.min())),round(float(s.max())),round(float(np.abs(u).min()))))
    # 碰撞也切，落在路上的零件拿掉
    _al=np.concatenate([cr[2] for cr in COR]);_at=cKDTree(_al[:,:2]);low4=lambda a:_al[_at.query(a[:,[0,2]])[1],2]+4.4
    rp=np.concatenate([fine(q) for q in EX_.RAMPS]) if EX_.RAMPS else np.zeros((1,4));rt=cKDTree(rp[:,:2])
    for t in T_:
        for j,x in enumerate(t.C):
            T=x.reshape(-1,3,3);cc=T.mean(1);k=sh.contains_xy(AG,cc[:,0],cc[:,2])|sh.intersects(sh.polygons(np.concatenate([T[:,:,[0,2]],T[:,:1][:,:,[0,2]]],1)),AG) if sh.box(*T[:,:,[0,2]].reshape(-1,2).min(0),*T[:,:,[0,2]].reshape(-1,2).max(0)).intersects(AG) else np.zeros(len(T),bool)
            if not k.any():continue
            s,u=su(cc[:,0],cc[:,2]);k&=(np.abs(u)>15.)|(cc[:,1]<cz(s)-1.2);zz=np.min([np.where(sh.contains_xy(cr[5].buffer(.5),cc[:,0],cc[:,2])|(sh.distance(cr[5],sh.points(cc[:,[0,2]]))<12),zr(cr,cc[:,[0,2]]),9e9) for cr in COR],0);k&=(T[:,:,1].max(1)>zz-.04)&(T[:,:,1].min(1)<zz+16)
            dd,ii=rt.query(cc[:,[0,2]]);k&=~((dd<rp[ii,3]+2.2)&(cc[:,1]>rp[ii,2]-2.4))          # 匝道自己的桥面
            n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k&=~((np.abs(n_[:,1])<.05*np.linalg.norm(n_,axis=1))&sh.dwithin(sh.points(cc[:,[0,2]]),AG.boundary,.08))          # 刚砌的墙留着
            k&=~((T[:,:,1].max(1)<zz+.0)&(T[:,:,1].max(1)-T[:,:,1].min(1)<.25)&(np.abs(T[:,:,1].max(1)-zz+.08)<.1))
            if not k.any():continue
            new=[]
            for v in np.flatnonzero(k):
                if abs(n_[v][1])<.2*np.linalg.norm(n_[v]):
                    if not AG.contains(sh.Point(cc[v][[0,2]])):new.append(T[v])
                    continue
                for tri in clip(T[v],AG,None):
                    try:y=bary(T[v],tri)@T[v]
                    except np.linalg.LinAlgError:continue
                    new.append(y)
            t.C[j]=np.concatenate([T[~k]]+([np.array(new)] if new else [])).reshape(-1,3)
        for nm,v in list(t.I.items()):
            a=np.array([q[:3] for q in v],float)
            if not len(a):continue
            k=sh.contains_xy(AG,a[:,0],a[:,2])
            if k.any():s,u=su(a[:,0],a[:,2]);k&=(a[:,1]<cz(s)-.6)|((np.abs(u)>15.)&(a[:,1]<low4(a)));t.I[nm]=[q for q,x in zip(v,k) if not x]
    print('给旧路让开',len(COR),'段，墙',nw,'最高',round(mx,1))
def lip(E,Z,bad,U_,tb,s):
    """挖掉的圈外面再往外伸 1.5 米，垫在原来的地下面：原来的地粗一点、高一点，也看不到缝"""
    i=np.unique(np.r_[np.arange(0,len(E),2),len(E)-1]);e=E[i];z=np.fmin(Z[i],hm(e[:,0],e[:,1])+.02);b=np.zeros(len(i),bool);t=np.gradient(e,axis=0);t/=np.maximum(np.hypot(*t.T),1e-9)[:,None];n=np.c_[-t[:,1],t[:,0]];n[sh.contains_xy(U_,*(e+n*.3).T)]*=-1;R=[np.c_[e[:,0],z-.02,e[:,1]]]
    for d,h in((.55,.07),(1.6,.24)):
        p=e+n*d;R.append(np.c_[p[:,0],np.minimum(z-h+.05*(d<1),hm(p[:,0],p[:,1])-.06-.05*d),p[:,1]])
    R=np.stack(R,1);ok=np.isfinite(z)&~b&~sh.contains_xy(tb,e[:,0],e[:,1])&~sh.contains_xy(U_,*(e+n*1.6).T);sw=SANDW(s[i]);tc=tint(e[:,0],e[:,1]);cv=hx('#83aa58')*tc*(1-sw)[:,None]+hx('#d6ad7c')*tc*sw[:,None];ks=np.minimum(NT-1,(s[i]//TL).astype(int)).clip(0)
    k=np.flatnonzero(ok[:-1]&ok[1:]&(np.hypot(*np.diff(e,axis=0).T)>.05))
    for j in(0,1):
        q=np.stack([R[k,j],R[k+1,j],R[k+1,j+1],R[k,j],R[k+1,j+1],R[k,j+1]],1);c=np.stack([cv[k],cv[k+1],cv[k+1],cv[k],cv[k+1],cv[k]],1);f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,1]<0;q[f]=q[f][:,[0,2,1,3,5,4]];c[f]=c[f][:,[0,2,1,3,5,4]]
        for v in np.unique(ks[k]):w=ks[k]==v;y=q[w].reshape(-1,3);soup(int(v),'沙地' if sw[i.searchsorted(i[0])]>.5 else '草地',y,np.tile(np.array([0,1.,0]),(len(y),1)),y[:,[0,2]]/2.4,c[w].reshape(-1,3),np.ones(len(y)))
def seal():
    """最后一步：挖掉的圈的边上，我们的地跟原来的地差 0.3 米以上的地方（挡土墙以外），补一面土坎或岩壁，不留缝"""
    import embreex.rtcore_scene as rts
    from embreex.mesh_construction import TriangleMesh
    P=lambda r:sh.make_valid(sh.Polygon(r[0],[q for q in r[1:] if len(q)>3]));o=[P(q) for q in sys.modules['exitmesh'].ZP]+[sh.make_valid(sh.Polygon(p)) for _,_,p in CONES]+[sh.make_valid(sh.Polygon(q)) for q in strips()]
    for a,b,e,s,u in EDGES:A=xy(s,e*u);B=xy(s,0.*s);o+=[sh.make_valid(sh.Polygon(np.r_[A[i:i+2],B[i:i+2][::-1]])) for i in range(len(s)-1)]
    tn=sh.union_all([sh.Polygon(r) for k in cfg.T if k!='零件' for r in json.load(open(f'工作目录/高速/out/{k}/尺寸和位置.json'))['地形']['圈']])
    U_=sh.union_all(o+[tn],grid_size=.01).buffer(.4).buffer(-.55);HOLE[0]=U_;sh.prepare(U_);V=[];tb=tn.buffer(1.5)
    for t in T_:
        for m in('草地','沙地','石','柏油'):V+=[q[0].reshape(-1,3,3) for q in t.M.get(m,[])]
    V=np.concatenate(V);vc=V.mean(1)[:,[0,2]];n=0
    for pg in sh.get_parts(U_):
        for rg in [pg.exterior,*pg.interiors]:
            E=sh.get_coordinates(sh.segmentize(rg,1.5))
            if len(E)<4 or sh.Polygon(rg).area<1.5:continue
            nz=hm(E[:,0],E[:,1]);Z=np.full(len(E),np.nan);key=np.floor(E/1500).astype(int)
            for kk in np.unique(key,axis=0):
                c=(kk+.5)*1500;m=(key==kk).all(1);sc=SCN.get(tuple(kk))
                if sc is None:
                    w=(np.abs(vc-c)<800).all(1);sc=rts.EmbreeScene()
                    if w.any():TriangleMesh(sc,(V[w]-[c[0],0,c[1]]).astype(np.float32))
                    SCN[tuple(kk)]=sc
                best=np.full(m.sum(),np.inf);z=np.full(m.sum(),np.nan)
                for j in(0,.07):
                    for sg in(1,-1):
                        O_=np.c_[E[m,0]-c[0]+j,nz[m]-.01*sg,E[m,1]-c[1]+j];dd=sc.run(O_.astype(np.float32),np.tile([0,1.*sg,0],(m.sum(),1)).astype(np.float32),np.full(m.sum(),60,np.float32),query='DISTANCE');b=(dd<60)&(dd<best);best=np.where(b,dd,best);z=np.where(b,nz[m]+sg*dd,z)
                Z[m]=z
            n1=np.max([hm(E[:,0]+x,E[:,1]+y) for x,y in((.16,0),(-.16,0),(0,.16),(0,-.16))],0)          # 洞口边上老地的高度
            D=Z-nz;s,u=su(E[:,0],E[:,1]);bad=(np.abs(D)>.1)|(n1-Z>.15);bad&=~sh.contains_xy(tb,E[:,0],E[:,1])
            for v,e,_ in RETW:bad&=~((np.abs(s-v)<3.)&(u*e>0))
            lip(E,Z,bad,U_,tb,s)
            for i in range(len(E)-1):
                if not(bad[i] or bad[i+1]) or not np.isfinite(Z[i:i+2]).all():continue
                a,b=E[i],E[i+1];lo=[min(Z[q],nz[q])-.35 for q in(i,i+1)];hi=[max(Z[q],nz[q],n1[q])+.03 for q in(i,i+1)];h=max(abs(D[i]),abs(D[i+1]));d=(b-a)/max(np.hypot(*(b-a)),1e-6);nr=np.array([-d[1],0,d[0]]);q=np.array([(a[0],lo[0],a[1]),(b[0],lo[1],b[1]),(b[0],hi[1],b[1]),(a[0],hi[0],a[1])]);x=q[[0,1,2,0,2,3]];k=tk(float(s[i]));rock=h>2.5;cl=np.tile(hx('#a39d8c'),(6,1)) if rock else gcol(x[:,0],x[:,2],x[:,1])*.92
                for f in(1,-1):y=x if f*(np.cross(x[1]-x[0],x[2]-x[0])@nr)>0 else x[[0,2,1,3,5,4]];soup(k,'石' if rock else '草地',y,np.tile(nr*f,(6,1)),np.c_[y[:,0]*d[0]+y[:,2]*d[1],y[:,1]]/(1. if rock else 2.4),cl,np.full(6,.9))
                SEAL.append((round(float(s[i]),1),round(float(u[i]),1),round(float(h),1)));n+=1
    # 桥头土坡跟路堤、匝道边的土之间的台阶：两边高差 0.3 米以上就补竖面
    G=[]
    for t in T_:
        for m in('草地','沙地'):G+=[q[0].reshape(-1,3,3) for q in t.M.get(m,[])]
    G=np.concatenate(G);gc=G.mean(1)[:,[0,2]];n2=0
    for q_,o_,p in CONES:
        c=np.array(p).mean(0);w=(np.abs(gc-c)<260).all(1);sc=rts.EmbreeScene();TriangleMesh(sc,(G[w]-[c[0],0,c[1]]).astype(np.float32))
        pg=sh.make_valid(sh.Polygon(p));mid=float(cz(q_))
        for g in sh.get_parts(sh.get_parts(pg)):
            if g.geom_type!='Polygon':continue
            E=sh.get_coordinates(sh.segmentize(sh.orient_polygons(g).exterior,1.));_u=np.abs(su(E[:,0],E[:,1])[1]);E=np.concatenate([sh.get_coordinates(sh.segmentize(sh.LineString(E[i:i+2]),.25 if 12.5<_u[i:i+2].min()<20 else 1.))[:-1] for i in range(len(E)-1)]+[E[-1:]]);d=np.diff(E,axis=0);l=np.hypot(*d.T);k=l>.02;E0,E1,d=E[:-1][k],E[1:][k],d[k]/l[k][:,None];nr=np.c_[-d[:,1],d[:,0]]
            def top(Q):
                O_=np.c_[Q[:,0]-c[0],np.full(len(Q),mid+150),Q[:,1]-c[1]];dd=sc.run(O_.astype(np.float32),np.tile([0,-1.,0],(len(Q),1)).astype(np.float32),np.full(len(Q),400,np.float32),query='DISTANCE');return np.where(dd<399,mid+150-dd,np.nan)
            H=[[top(E0+d*x+nr*y) for x in(.02,)]+[top(E1-d*.02+nr*y)] for y in(.1,-.1)];H=np.array(H)          # [边的两侧][两端]
            D=H[0]-H[1]
            for i in np.flatnonzero(np.isfinite(D).all(0)&(np.abs(D)>.05).any(0)):
                sg=1 if D[:,i].sum()>0 else -1;lo=H.min(0)[:,i]-.3;hi=H.max(0)[:,i]+.03;h=float(np.abs(D[:,i]).max());A=E0[i]-d[i]*.04+nr[i]*sg*.05;B=E1[i]+d[i]*.04+nr[i]*sg*.05
                x=np.array([(A[0],lo[0],A[1]),(B[0],lo[1],B[1]),(B[0],hi[1],B[1]),(A[0],hi[0],A[1])])[[0,1,2,0,2,3]];f=np.array([-nr[i][0]*sg,0,-nr[i][1]*sg])
                if np.cross(x[1]-x[0],x[2]-x[0])@f<0:x=x[[0,2,1,3,5,4]]
                rock=h>2.5;cl=np.tile(hx('#b5ab97'),(6,1)) if rock else gcol(x[:,0],x[:,2],x[:,1])*.92;s,u=su(x[:1,0],x[:1,2])
                soup(tk(float(s[0])),'石' if rock else '草地',x,np.tile(f,(6,1)),np.c_[x[:,0]*d[i][0]+x[:,2]*d[i][1],x[:,1]]/(1. if rock else 2.4),cl,np.full(6,.9));n2+=1;STEP.append((round(float(s[0]),1),round(float(u[0]),1),round(h,1)))
    print('台阶补面',n2,'最高',max([q[2] for q in STEP] or [0]))
    print('封边',n,'最高',max([q[2] for q in SEAL] or [0]))
SCN={};FLIP=[0];HOLE=[None]
def upright():
    """朝下的地面三角形：那个位置没有别的朝上的地面、又在挖掉的圈里，就翻正（矮墙收尾的地方断点会换位）；别的是折在下面的，不动"""
    import embreex.rtcore_scene as rts
    from embreex.mesh_construction import TriangleMesh
    L_=[(t,m,i) for t in T_ for m in('草地','沙地') for i in range(len(t.M.get(m,[])))];V=[t.M[m][i][0].reshape(-1,3,3) for t,m,i in L_];n=np.cumsum([0]+[len(v) for v in V]);V=np.concatenate(V)
    f=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);l=np.linalg.norm(f,axis=1);dn=f[:,1]<-.05*l-1e-6;c=V.mean(1);hb=np.maximum(np.hypot(f[:,0],f[:,2]),0);big=-f[:,1]/2>.01
    k=dn&big;k[k]=sh.contains_xy(HOLE[0],c[k][:,0],c[k][:,2]);I=np.flatnonzero(k);key=np.floor(c[:,[0,2]]/1500).astype(int);go=np.zeros(len(V),bool);up=f[:,1]>.05*l
    for kk in np.unique(key[I],axis=0) if len(I) else []:
        o=(kk+.5)*1500;w=up&(np.abs(c[:,[0,2]]-o)<820).all(1);sc=rts.EmbreeScene();TriangleMesh(sc,(V[w]-[o[0],0,o[1]]).astype(np.float32));q=I[(key[I]==kk).all(1)];O_=c[q]-[o[0],0,o[1]];hit=np.zeros(len(q),bool)
        for s in(1,-1):hit|=sc.run((O_-[0,.005*s,0]).astype(np.float32),np.tile([0,1.*s,0],(len(q),1)).astype(np.float32),np.full(len(q),60,np.float32),query='DISTANCE')<59
        go[q[~hit]]=True
    for j,(t,m,i) in enumerate(L_):
        g=go[n[j]:n[j+1]]
        if not g.any():continue
        P,N,U,C,A=[np.array(x) for x in t.M[m][i]];F=f[n[j]:n[j+1]][g];F=-F/np.linalg.norm(F,axis=1)[:,None]
        for x in(P,U,C):r=x.reshape(len(g),3,-1);r[g]=r[g][:,[0,2,1]];x[...]=r.reshape(x.shape)
        r=A.reshape(-1,3);r[g]=r[g][:,[0,2,1]];A=r.reshape(-1);r=N.reshape(-1,3,3);r[g]=F[:,None];N=r.reshape(-1,3);t.M[m][i]=(P,N,U,C,A)
    FLIP[0]=int(go.sum());print('朝下的',int(dn.sum()),'翻正',FLIP[0])
def strips():
    """高速贴地的路面（中线两边各 15.4 米加停车湾）和匝道贴地的路面"""
    o=[];R=lambda p:[[round(float(v),2) for v in q] for q in p]
    for a,b in GND:
        a=max(S0,a-.6);b=min(S1,b+.6)          # 跟隧道、桥台前的圈叠一点，中间才不会剩一条老地面
        v=np.arange(a,b,20.)
        for x in v:s=np.unique(np.r_[np.arange(x,min(x+20,b),5.),min(x+20,b)]);o.append(R(np.r_[xy(s,-14.95-du(s,-1)),xy(s,14.95+du(s,1))[::-1]]))
    for q in sys.modules['exitmesh'].E_.RAMPS:
        wa=q.h+.45+q.we[1]+.06;wb=q.h+.45+q.we[-1]+.06;r=np.flatnonzero(~q.v)
        for z in np.split(r,np.flatnonzero(np.diff(r)>1)+1):
            for i in range(0,len(z)-1,6):k=z[i:i+7];o.append(R(np.r_[q.P[k]+q.N[k]*wa[k][:,None],(q.P[k]-q.N[k]*wb[k][:,None])[::-1]]))
    return o
def write():
    names=sorted({n for t in T_ for n in t.I});IX=dict(说明='节点放在原点（地图坐标直接当 X、Z，海拔当 Y）；每段自己的原点在「段」里',零件=names,段=[],每行='零件号、x、y、z、转（弧度）、沿线斜度、沿线拉长、高拉长、横拉长、路灯照到多亮、红、绿、蓝');tot=0
    for k,t in enumerate(T_):
        if not t.M:IX['段'].append(None);continue
        c=cs((k+.5)*TL if (k+.5)*TL<L else L);o=np.array([round(c[0]),0,round(c[1])],float);n=savetile(OUT+f'段_{k:03d}.glb',t.M,o);tot+=n;R=[]
        for nm,v in t.I.items():
            v=np.array(v,float);up=np.tile([0,1.,0],(len(v),1));E=light(v[:,:3]+[0,.6,0],up) if nm not in('灯杆','灯圈') else np.zeros(len(v));R.append(np.c_[np.full(len(v),names.index(nm)),v[:,:3]-o,v[:,3:8],E,v[:,8:]])
        R=np.concatenate(R).astype(np.float32);R.tofile(OUT+f'段_{k:03d}.bin');np.concatenate([(q-o).astype(np.float32) for q in t.C]).tofile(OUT+f'段_{k:03d}_碰撞.bin');IX['段'].append(dict(号=k,从=k*TL,到=min(L,(k+1)*TL),原点=o.tolist(),面=n,零件=len(R)))
    far(IX)
    IX['零件数']={n:int(sum(len(t.I.get(n,[])) for t in T_)) for n in names};json.dump(IX,open(OUT+'索引.json','w'),ensure_ascii=False)
    ch=[]
    for a,b,e,s,u in EDGES: ch.append(dict(从=a,到=b,边=e,s=np.round(s,2).tolist(),中线=[[round(float(v),2) for v in q] for q in xy(s,0.*np.asarray(s))],外边=[[round(float(v),2) for v in q] for q in xy(s,e*u)]))
    json.dump(dict(说明='高速自己的地面盖到这里：中线到外边之间的地形挖掉，换成 段_*.glb 的草地、沙地。桥台前面的土坡另外列',坡=ch,桥台前=[dict(沿线=q,范围=p) for q,o,p in CONES],出入口=sys.modules['exitmesh'].ZP,路面=strips()),open(OUT+'让位.json','w'),ensure_ascii=False)
    json.dump(dict(桥墩=[[round(v,2) for v in q] for q in PIL],挪过的桥墩=PM,封边=SEAL,给旧路让开=TR_,灯=[[round(float(v),3) for v in (x,z,y,nx,ny)]+[round(float(s),2),int(e),region(s)] for x,z,y,nx,ny,s,e in LAMP],牌=[(round(float(s),1),int(e),n) for s,e,n in SIGN],停车湾=[(float(s),int(e)) for s,e in BAY_],弯=BEND,挡土墙=RETW,隔音墙在桥上=[(float(q),e) for q,e,b in NW if b][::10]),open(OUT+'清单.json','w'),ensure_ascii=False)
    sz=sum(os.path.getsize(OUT+f) for f in os.listdir(OUT));print('段',sum(1 for t in T_ if t.M),'面',tot,'零件',sum(IX['零件数'].values()),'大小 MB',round(sz/1e6,1));print(IX['零件数'])
if __name__=='__main__':
    import line;sys.modules['line']=line;build,write=line.build,line.write;globals().update({k:getattr(line,k) for k in('LAMP','SIGN','BEND','RETW','CHU','LOWB','GAPC')})
    build();
    if len(sys.argv)>2:sys.exit()
    write();print('灯',len(LAMP),'牌',len(SIGN),'弯',[(round(a),round(b),r) for a,b,r in BEND],'挡土墙',len(RETW),max([r[2] for r in RETW] or [0]),'急流槽',len(CHU));print('桥头土坡还接不上',[z for z in GAPC if z[2]>.5]);print('桥下的山太高',[(round(q),round(v,1)) for q,v in LOWB if v>0][:30])
