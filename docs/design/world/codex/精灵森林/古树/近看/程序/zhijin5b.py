"""大枝近看:在 位置.json 的大枝底面加拧在一起的木股、裂纹、树瘤、青苔,再长出一层一层的小枝和叶子。
用法: zhijin5.py <大枝名> <从几米> <到几米> <输出npz>"""
import json,sys,numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,map_coordinates
POS='/mnt/project-files/story/精灵古树_树形/第十四次_定稿/位置.json'
d=json.load(open(POS));NM,I0,I1,OUTF=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];SEED=int(sys.argv[5]) if len(sys.argv)>5 else 5;ONLY=len(sys.argv)>6
g=np.random.default_rng(SEED);H=d['屋'];p=np.array(next(w['点'] for w in d['木头'] if w['名']==NM),float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))];A=CubicSpline(s,p)(np.arange(0,s[-1],1.))
Pc=A[I0:I1,:3];Rc=A[I0:I1,3];O=Pc[len(Pc)//2];RAD=float(np.linalg.norm(Pc-O,axis=1).max())+Rc.max()+20
QG=[dict(顶点=a['顶'],半径=max(a['上头半径'],.3)+.35) for h in json.load(open('/mnt/project-files/story/店铺设计/房子里外设计/精灵森林/古树上/气根.json'))['屋'] for a in h['气根'] if np.linalg.norm(np.array(a['顶'])-O)<RAD*1.2]
n=len(Pc);T=np.gradient(Pc,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
dn=np.array([0,0,-1.])-T*(-T[:,2:3]);dn/=np.linalg.norm(dn,axis=1)[:,None];sd=np.cross(T,dn)
print('大枝',NM,'粗',Rc.min().round(1),Rc.max().round(1),'长',n)
def surf(i,th,r):
    i=np.asarray(i,float);f=lambda a:np.stack([np.interp(i,np.arange(n),a[:,k]) for k in range(3)],-1)
    e=f(dn)*np.cos(th)[...,None]+f(sd)*np.sin(th)[...,None];return f(Pc)+e*r[...,None],e
DOORS=[(np.array(q_)+[0,0,h['高']*.5],max(h['宽'],h['高'])*.5) for h in H if h['凹处']!='枝下面' for q_ in(np.array(h['地板中心'],float),np.array(h['门前的点'],float)[:3]) if np.linalg.norm(Pc-q_,axis=1).min()<Rc.max()+15]
# ---- 不能碰到的东西
WK=[];WW=[]
for y in d['走法']:
    m=np.array(y['中线'])[:,1:]
    if np.linalg.norm(m-O,axis=1).min()>RAD*1.1:continue
    u=np.array(y['中线'])[:,0];t=np.arange(0,u[-1]+.3,.4);WK.append(np.stack([np.interp(t,u,m[:,k]) for k in range(3)],1));WW.append(np.full(len(t),y['宽']/2))
WK=np.vstack(WK);WW=np.concatenate(WW);KW=cKDTree(WK[:,:2])
HS=[(np.array(h['地板中心']),max(h['宽'],h.get('最大深') or 0)*.56,h['高']+3.5) for h in H if h['凹处']=='枝下面' and np.linalg.norm(np.array(h['地板中心'])-O)<RAD*1.2]
def bad(q,m=0.,lv=0.):
    q=np.atleast_2d(q);b=np.zeros(len(q),bool)
    for a,j in enumerate(KW.query_ball_point(q[:,:2],2.6+m)):
        if j:
            j=np.array(j);z=q[a,2]-WK[j,2];e=np.hypot(*(WK[j,:2]-q[a,:2]).T);b[a]=np.any((z>-1.2)&(z<2.5)&(e<WW[j]*.75+m+lv))
    for o,r,hh in HS:b|=(np.hypot(*(q[:,:2]-o[:2]).T)<r+.9+m)&(q[:,2]>o[2]-4)&(q[:,2]<o[2]+hh+m)
    for a in QG:
        o=np.array(a['顶点']);b|=(np.hypot(*(q[:,:2]-o[:2]).T)<a['半径']+.8+m)&(q[:,2]<o[2])
    return b
def badL(q,m=0.):
    # 两个节中间也要查,不然粗枝会斜着擦过路角
    q=np.asarray(q);k=np.arange(len(q)-1);X=np.stack([q[k]*(1-t)+q[k+1]*t for t in(.34,.67,1.)],1);return bad(X.reshape(-1,3),m).reshape(-1,3).any(1)
MESH=[] # (v,n,f,rgba,料)
def pern(sh,seed):
    r=np.random.default_rng(seed);return r.normal(size=sh)
def noise2(u,v,seed,N=256):
    # u 绕一圈 0..1, v 沿着长,可重复
    a=gaussian_filter(pern((N,N),seed),2.2,mode='wrap');a/=a.std();return map_coordinates(a,[(u%1)*N,(v%1)*N],order=1,mode='grid-wrap')
def grid(X,ok,col,mat):
    a,b=X.shape[:2];I=np.arange(a*b).reshape(a,b);f=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]);f=f[ok.ravel()[f].any(1)]
    v=X.reshape(-1,3);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v)
    for k in range(3):np.add.at(N,f[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];N=N.reshape(a,b,3)
    if np.allclose(X[:,0],X[:,-1]):N[:,0]=N[:,-1]=(N[:,0]+N[:,-1])/2
    N=N.reshape(-1,3);return v,N,f,col.reshape(-1,3)
# ---- 拧在一起的木股。粗细都不一样,有的钻进去,有的分开
STR=[];th=-2.05
while th<2.05:
    r=float(np.clip(np.exp(g.normal(1.45,.5)),1.6,8.5))*Rc.mean()/44+.6;STR.append((th+r/Rc.mean()*.8,r));th+=r/Rc.mean()*1.55
g2=np.random.default_rng(SEED+77);LEND=min(140,n*.3);SP=[];STRG=[]
tw=.0028*70*(1 if g.random()<.5 else -1)
for j,(t0,r0) in enumerate(STR):
    i=np.arange(0,n-1,.75);x=i/n;w=np.zeros(len(i))
    for a in range(3):w+=g.normal(0,.075/(a+1))*np.sin(i/(26-6*a)+g.uniform(0,7))
    tt=t0+tw*np.sin((i-n/2)/70)*(1+.5*np.sin(j*1.7))+w;r=r0*(1+.22*np.sin(i/19+j*2.1)+.12*np.sin(i/7.3+j))*(np.interp(i,np.arange(n),Rc)/Rc.mean() if ONLY else 1)
    R=np.interp(i,np.arange(n),Rc);out=np.minimum(R*(1.043+.05*np.sin(j*2.4+i/31))+.9,R*1.09+1.4);la,lb=(g2.uniform(6,LEND),g2.uniform(6,LEND)) if ONLY else (0,0);end=np.clip(np.minimum((i-la)/(70 if ONLY else 16),(n-i-lb)/(70 if ONLY else 16)),-1,1);end=np.sign(end)*np.abs(end)**(1. if ONLY else .6);out=R*.93+(out-R*.93)*np.where(end>0,end,0)-np.where(end<0,-end*r*2,0)
    c,e=surf(i,tt,out-r);D=np.gradient(c,axis=0);D/=np.linalg.norm(D,axis=1)[:,None];b=np.cross(D,e);b/=np.linalg.norm(b,axis=1)[:,None]
    m=int(np.clip(2*np.pi*r0/.34,40,130));ph=np.linspace(0,2*np.pi,m+1);U,Vv=np.meshgrid(ph/(2*np.pi),i*.75,indexing='xy')
    L_=2*np.pi*r0;nu=max(int(L_/1.5),3)
    # 裂纹:顺着木头的长沟,两组斜着交错,把树皮分成长片
    q1=noise2(U,Vv/900,11+j);q2=noise2(U,Vv/420,91+j);wv=U*nu+.55*q1
    f1=np.abs(np.sin(np.pi*(wv+Vv/47.)));f2=np.abs(np.sin(np.pi*(wv*.83-Vv/39.+.5*q2)));crack=np.minimum(f1,f2*1.15);plate=np.clip(crack/.42,0,1)**.65
    dis=.46*plate*(.8+.2*q2)+.14*q1;bur=np.zeros_like(U)
    for _ in range(g.integers(1,4)):
        uc,vc,br=g.uniform(-.13,.13),g.uniform(8,n-8),g.uniform(.7,1.7);du=((U-uc+.5)%1-.5)*L_;q=np.hypot(du,(Vv-vc)*.8)/br;bur=np.maximum(bur,np.clip(1-q*q/2.2,0,1)**1.4*br*.75);dis+=.09*np.sin(q*9+q1)*(q<1.4)
    rr=r[:,None]+dis+bur;X=c[:,None]+rr[...,None]*(np.cos(ph)[None,:,None]*e[:,None]+np.sin(ph)[None,:,None]*b[:,None]);X[:,-1]=X[:,0]
    ii=np.clip(i[:,None]+0*ph,0,n-1).astype(int);rad=np.linalg.norm(np.cross(X-Pc[ii],T[ii]),axis=2);ok=rad>Rc[ii]*.905
    for q_,h_ in DOORS: # 木头里的屋子:一股一股的木头在洞口旁边慢慢沉下去,把洞口让出来
        dd=np.linalg.norm(X-q_,axis=2);w=np.clip((h_+5.5-dd)/4.5,0,1);w=w*w*(3-2*w)
        if w.any():ra=np.cross(X-Pc[ii],T[ii]);ra=np.linalg.norm(ra,axis=2);rv=(X-Pc[ii])-T[ii]*((X-Pc[ii])*T[ii]).sum(2)[...,None];rv/=np.maximum(ra,1e-6)[...,None];X-=rv*(np.maximum(ra-Rc[ii]*.86,0)*w)[...,None];rad=np.linalg.norm(np.cross(X-Pc[ii],T[ii]),axis=2);ok&=~((rad<Rc[ii]*.9)&(w>.5))
    # 屋子和路旁边不盖木头
    up=(X-Pc[ii])@np.array([0,0,1.]);near=np.zeros(ok.shape,bool);z=X.reshape(-1,3);dd=cKDTree(WK).query(z,distance_upper_bound=2.6)[0].reshape(ok.shape);ok&=~(dd<1.8)
    base=np.array([164,128,88.]);warm=np.array([205,163,112.]);dark=np.array([88,66,50.]);moss=np.array([92,128,52.]);lich=np.array([150,163,122.])
    t=np.clip(.5+.28*q1+.2*q2,0,1)[...,None];col=base*(1-t)+warm*t;col=col*(1+.10*np.sin(j*3.1));col=dark+(col-dark)*np.clip(plate*1.15-.1,0,1)[...,None]
    nz=(np.cos(ph)[None,:,None]*e[:,None]+np.sin(ph)[None,:,None]*b[:,None])[...,2];mo=np.clip(noise2(U,Vv/150,201+j)*.55+.62*nz+.05,0,1)*np.clip(plate+.2,0,1);
    ao=np.clip((rad-Rc[ii]*.95)/(np.maximum(out[:,None]-Rc[ii]*.95,1.)),0,1)[...,None];col=col*(.42+.68*ao**.8)
    for a in QG: # 粗气根长出来的地方,树皮往下鼓
        o=np.array(a['顶点']);h_=np.hypot(X[...,0]-o[0],X[...,1]-o[1]);z=(h_<5)&(abs(X[...,2]-o[2])<7);X[...,2]-=np.where(z,1.7*np.exp(-(h_/1.25)**2)+.5*np.exp(-(h_/2.6)**2),0)
    STRG.append((X,ok,col,mo,np.stack([U*max(round(L_/4.),1)+j*.37,Vv/8.+j*.61],-1)));SP.append((c,e,r+out*0,out,tt))
i=np.arange(0,n-1,2.);tt=np.linspace(-2.,2.,60);X,_=surf(np.repeat(i[:,None],60,1),np.repeat(tt[None],len(i),0),np.repeat(np.interp(i,np.arange(n),Rc)[:,None]*.93,60,1));CORE=(X,np.ones(X.shape[:2],bool),np.broadcast_to(np.array([84,66,50.]),X.shape),np.zeros(X.shape[:2]),np.stack([np.repeat(tt[None],len(i),0)*10,np.repeat(i[:,None]/8.,60,1)],-1))
print('木股',len(STR),flush=True)
# ---- 小枝:从木股长出来,朝着空的地方分岔(空间占领),到人身边变成细梢
AT=[];Lo=lambda q:np.interp(np.linalg.norm(Pc[None]-q[:,None],axis=2).argmin(1),np.arange(n),Rc)
W2=WK[np.linalg.norm(WK-O,axis=1)<RAD]
def below(q):
    j=np.linalg.norm(Pc[None,:,:2]-q[:,None,:2],axis=2).argmin(1);e=np.linalg.norm(q-Pc[j],axis=1);return e-Rc[j]*1.09
def bough(tries=1500):
    best=None
    for _ in range(tries):
        j=g.integers(len(SP));c,e,r,out,tt=SP[j];i=int(g.uniform(.05,.95)*len(c))
        if not .35<abs(tt[i])<1.9:continue
        if any(np.linalg.norm(c[i]-b)<30 for b in BB):continue
        RM=Rc.mean();r0=float(np.clip(r[i]*g.uniform(.65,1.1),1.6,max(4.6,.20*RM)));D=c[min(i+3,len(c)-1)]-c[max(i-3,0)];D/=np.linalg.norm(D);L=float(np.clip(r0*g.uniform(24,34),48,170));D=D*FLOW;t=np.linspace(0,1,60)[:,None];sw=np.cross(D,e[i])*g.normal(0,.35)
        q=c[i]+D*L*(t*.95)+e[i]*L*(.80*t**1.55-.40*t**2.8)+sw*L*t**1.7+np.array([0,0,1.])*L*.14*t**3;w=g.normal(0,1,(4,3))
        q=q+sum(w[k]*np.sin(t*(k+1)*3.1)*L*.012/(k+1) for k in range(4));rr=r0*(1-t[:,0])**.9+.07;bk=int(np.clip(r0*6,14,40)/.75);sg=1 if (c[min(i+3,len(c)-1)]-c[max(i-3,0)])@D>0 else -1;js=np.arange(i-bk*sg,i,sg)
        if js.min()<0 or js.max()>=len(c):continue
        q=np.vstack([c[js]-e[js]*(r[js]*.2+r0*.9)[:,None]*(np.linspace(1,0,len(js))**1.3)[:,None],q]);rr=np.r_[np.minimum(r[js]*.8,r0),rr];t=np.r_[np.zeros(len(js)),t[:,0]][:,None]
        k=np.flatnonzero(below(q)>1);
        if len(k)<20 or any(bad(q[a][None],rr[a]*1.12+.3)[0] for a in range(len(js),len(q))):continue
        dW=KW3.query(q)[0];sc=abs(np.min(dW)-8)+3.5*g.random()-r0*4
        if best is None or sc<best[0]:best=(sc,q,rr,c[i])
    return best

KWK=cKDTree(WK);BB=[];KW3=cKDTree(W2);BG=[]
FLOW=1 if Rc[0]>Rc[-1] else -1
for _ in range(0 if ONLY else max(int(n/20),4)):
    b=bough()
    if b is None:continue
    _,q,rr,o_=b;BB.append(o_);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.arange(0,u[-1],.45);q=np.stack([np.interp(t,u,q[:,k]) for k in range(3)],1);rr=np.interp(t,u,rr);BG.append((q,rr))
un_=lambda v:v/max(np.linalg.norm(v),1e-9)
# 粗枝再分粗枝:每一级是上一级的一半多一点,角度小,顺着长的方向
def fork(lst,a0,step,k_,Lk,nmax):
    new=[];
    for q,rr in lst:
        u=np.arange(len(q))*.45;x=u[-1]*a0*g.uniform(.85,1.15);sg=1 if g.random()<.5 else -1;c=0
        while x<u[-1]*.86 and c<nmax:
            a=int(x/.45);d=un_(q[min(a+4,len(q)-1)]-q[max(a-4,0)]);r0=rr[a]*g.uniform(*k_)
            best=None
            for _ in range(14):
                w=un_(np.cross(d,[0,0,1.]));v=np.cross(w,d);ro=g.normal(0,.6);sd_=w*sg*np.cos(ro)+v*np.sin(ro);L=float(np.clip(r0*Lk*g.uniform(.8,1.25),7,85));t=np.arange(0,1+1e-6,.45/L)[:,None];an=np.radians(g.uniform(30,50));p=q[a]+L*(d*(t-.18*t**2)+sd_*np.tan(an)*(.75*t**1.25-.22*t**2.4)+np.array([0,0,1.])*(-.10*t+.17*t**2.4))
                wb=g.normal(0,1,(3,3));p=p+sum(wb[k]*np.sin(t*(k+1)*3.1)*L*.013/(k+1) for k in range(3));r_=r0*(1-t[:,0])**.85+.045
                b=bad(p[6:],0.)|(below(p[6:])<r_[6:]+.4)|np.array([bad(p[k][None],r_[k]*1.1+.2)[0] for k in range(6,len(p),1)]);k=np.flatnonzero(b);e=k[0]+6 if len(k) else len(p)
                s_=e*.45
                if best is None or s_>best[0]:best=(s_,p[:e],r_[:e],len(k)>0,L)
                if not len(k):break
            s_,p,r_,ct,L=best
            if s_>max(6,L*.45):
                if ct:t=np.linspace(0,1,len(p));r_=r0*(1-t)**.85+.045
                new.append((p,r_));c+=1
            sg=-sg;x+=step*u[-1]*g.uniform(.7,1.3)
    return new
B1=BG;B2_=fork(B1,.30,.17,(.48,.66),30,4);B3=fork(B1,.62,.10,(.5,.7),32,4)+fork(B2_,.28,.17,(.48,.64),32,4);BG=B1+B2_+B3
print('粗枝',len(B1),len(B2_),len(B3),[round(float(r.max()),1) for _,r in B1])
unit=lambda v:v/max(np.linalg.norm(v),1e-9)
UP=np.array([0,0,1.])
BR=[] # (点, 粗, 级)
TIPS=[] # (点, 方向)
MIDL=[]
def axis(p0,d0,L,r0,r1,step,side,lift,kink):
    # 一节一节长:每一节直,节上换一点方向;中段被重量压低,梢往光那边抬
    m=max(int(L/step),3);q=[p0];d=unit(d0);D=[d]
    for a in range(m):
        t=a/m;s_=1 if a%2 else -1;w=np.cross(d,UP);w=unit(w) if np.linalg.norm(w)>.2 else side
        d=unit(d+w*s_*kink*g.uniform(.5,1.4)+UP*(-.055*(1-t)*lift+.075*t*lift)+g.normal(0,.03,3));q.append(q[-1]+d*step*g.uniform(.82,1.18));D.append(d)
    q=np.array(q);t=np.linspace(0,1,len(q));return q,r1+(r0-r1)*(1-t)**.8,np.array(D)
def cut(q,r,D,m=0.):
    b=badL(q,m+.06)|(below(q[1:])<.15);k=np.flatnonzero(b)
    return (q,r,D) if not len(k) else (q[:k[0]+1],r[:k[0]+1]*np.clip((k[0]-np.arange(k[0]+1))/min(4,k[0]+1),.12,1),D[:k[0]+1])
def child(q,D,a,ang,sg,roll):
    d=D[a];w=np.cross(d,UP);w=unit(w) if np.linalg.norm(w)>.25 else unit(np.cross(d,[1,0,0.]));v=np.cross(w,d);w=w*np.cos(roll)+v*np.sin(roll);return unit(d*np.cos(ang)+w*sg*np.sin(ang))
def limb2(p0,d0,L,r0,pre=None):
    q,r,D=pre or axis(p0,d0,L,r0,.05,1.05,UP,1.,.10);n0=len(q);out=[(q,r,2)];tp=[];ml=[];lost=0
    for a in range(max(int(n0*(.45 if pre else .22)),2),len(q)):
        t=a/(n0-1);last=a==len(q)-1
        for z in ((1 if a%2 else -1),) if not last else (0,1,-1):
            L3=max(L*.40*(1-.62*t)*g.uniform(.7,1.25),1.3);d=child(q,D,a,np.radians(g.uniform(40,60)) if z else .1,z or 1,g.normal(0,.35));q3,r3,D3=axis(q[a],d,L3,min(r[a]*.62,.095),.014,.42,UP,1.1,.13);f=len(q3);q3,r3,D3=cut(q3,r3,D3)
            if len(q3)<4:lost+=1;continue
            out.append((q3,r3,3))
            for b in range(max(int(f*.25),1),len(q3)):
                e=b==len(q3)-1
                for y in ((1 if b%2 else -1),) if not e else (0,1,-1):
                    L4=g.uniform(.45,1.15)*(1.15-.5*b/f);d4=child(q3,D3,b,np.radians(g.uniform(38,62)) if y else .1,y or 1,g.normal(0,.45));q4,r4,D4=axis(q3[b],d4,L4,min(r3[b]*.6,.016),.0055,.17,UP,1.3,.16);q4,r4,D4=cut(q4,r4,D4)
                    if len(q4)<3:continue
                    tp.append((q4[0],unit(q4[-1]-q4[0]),float(np.linalg.norm(q4[-1]-q4[0]))))
                    pass
    return out,tp,ml,lost
# 起点:大分枝两边轮着出,大枝的木股上也有
cand=[]
for q,rr in BG:
    a=max(int(np.argmax(rr<.62)),int(len(q)*.22));sg=1
    while a<len(q)-3:
        d=unit(q[min(a+2,len(q)-1)]-q[a-2]);w=unit(np.cross(d,UP));cand.append((q[a],unit(d*1.1+w*sg*g.uniform(.55,.9)+UP*g.uniform(-.35,.15)),float(np.clip(rr[a]*.5,.05,.26)),float(np.clip(3.2+rr[a]*13,3.5,11))*g.uniform(.85,1.15),'枝'));sg=-sg;a+=int(g.uniform(3.4,6.6)/.45)
    d=unit(q[-1]-q[-4]);cand.append((q[-1],d,.07,5.,'枝'))
kept=[];CT=np.zeros((0,3));ns2=0
for p0,d0,r0,L,kd in cand:
    if kd=='股' and len(kept) and np.min(np.linalg.norm(np.array(kept)-p0,axis=1))<4.5:continue
    best=None
    for _ in range(5):
        dd=unit(d0+g.normal(0,.22,3));o,tp,ml,lost=limb2(p0,dd,L*g.uniform(.85,1.15),r0);q=o[0][0]
        if badL(q,.4).any() or (below(q[3:])<.4).any():continue
        T_=np.array([t[0] for t in tp]) if tp else np.zeros((0,3))
        if len(T_)<12:continue
        dw=KW3.query(T_)[0];sc=min(((dw<2.2)&(dw>.75)&(T_[:,2]-WK[KWK.query(T_)[1],2]<3.2)).sum(),90)*.05-lost*.04
        if len(CT):sc-=(cKDTree(CT).query(T_)[0]<.35).mean()*2.5
        if best is None or sc>best[0]:best=(sc,o,tp,ml,T_)
    if best is None:continue
    kept.append(p0);BR+=best[1];TIPS+=best[2];MIDL+=best[3];CT=np.vstack([CT,best[4]]);ns2+=1
# 特地伸到路边、脸旁边的枝:从头顶的木头出来,弯到桥边
KL=[]
for y in json.load(open(POS))['走法']:
    m_=np.array(y['中线']);
    if y['类'] not in('木桥','枝路','门前') and np.linalg.norm(m_[:,1:]-O,axis=1).min()>RAD:continue
    if np.linalg.norm(m_[:,1:]-O,axis=1).min()>RAD:continue
    x=g.uniform(4,9) if not ONLY else 1e9
    while x<m_[-1,0]-2:
        c_=np.array([np.interp(x,m_[:,0],m_[:,k]) for k in(1,2,3)]);c2=np.array([np.interp(x+.5,m_[:,0],m_[:,k]) for k in(1,2,3)]);t_=unit((c2-c_)*[1,1,0]);x+=g.uniform(5.5,10)
        if np.linalg.norm(c_-O)<RAD:KL.append((c_,t_,y['宽']))
srcs=[(q[i],None,rr[i],q[i+2]-q[i-2]) for q,rr in BG for i in range(int(len(q)*.2),len(q)-4,3) if .07<rr[i]<1.3]
sP=np.array([z_[0] for z_ in srcs]);nf=0;KN=np.zeros((0,3))
for c_,t_,wd_ in KL:
    best=None
    for _ in range(34):
        sd_=1 if g.random()<.5 else -1;nrm=np.array([-t_[1],t_[0],0])*sd_;tgt=c_+nrm*(wd_/2+g.uniform(.15,.75))+t_*g.normal(0,.8)+UP*g.uniform(1.75,2.7);dd=np.linalg.norm(sP-tgt,axis=1);k=np.flatnonzero((dd>4)&(dd<36)&(sP[:,2]>tgt[2]+1.))
        if not len(k):continue
        k=int(g.choice(k));p0,e_,r_,T0=srcs[k];T0=unit(T0)
        if e_ is not None:p0=p0+e_*r_*.8
        dv=unit(tgt-p0);
        if dv[2]>.1:continue
        s0=unit(T0*(1 if T0@dv>0 else -1)*.8+(e_ if e_ is not None else dv)*.7);L=np.linalg.norm(tgt-p0);u=np.linspace(0,1,max(int(L/1.),6))[:,None];end=unit(dv*[1,1,.25]+t_*g.normal(0,.5)+UP*.05);a_=p0+s0*L*.38;b_=tgt-end*L*.42;q=(1-u)**3*p0+3*(1-u)**2*u*a_+3*(1-u)*u*u*b_+u**3*tgt;q[1:-1]+=g.normal(0,.09,(len(q)-2,3))
        if badL(q,.2).any() or (below(q[3:])<.4).any():continue
        D_=np.gradient(q,axis=0);D_/=np.linalg.norm(D_,axis=1)[:,None];r0=float(np.clip(.0125*L+.03,.09,.34));rr=.022+(r0-.022)*(1-u[:,0])**.8
        sc=L*.02+abs(dv[2])*.6
        if best is None or sc<best[0]:best=(sc,q,rr,D_)
    if best is None:continue
    o,tp,ml,lost=limb2(None,None,min(float(np.linalg.norm(best[1][-1]-best[1][0])),9.),.2,pre=best[1:]);BR+=o;TIPS+=tp;MIDL+=ml;nf+=1
print('脸旁边的枝',nf,'/',len(KL));print('中枝',ns2,'小枝',sum(b[2]==3 for b in BR),'细枝',sum(b[2]==4 for b in BR),'枝梢',len(TIPS))
vs=[];ns=[];fs=[];cs_=[];us=[];ms=[];off=0
TB=[]
def tubeadd(q,r,m,colf,parent_r=0,swell=0.,lv=0):
    """一条木头;节上微微鼓起,起点有领子"""
    global off
    q=np.asarray(q);sm=1 if m>=44 or len(q)<4 else (3 if m>=14 else 2 if m>=7 else 1)
    if sm>1:
        k_=np.arange(len(q));kk=np.linspace(0,len(q)-1,(len(q)-1)*sm+1);nk=np.isclose(kk%1,0)|np.isclose(kk%1,1);q=CubicSpline(k_,q)(kk);r=np.interp(kk,k_,r)*np.where(nk,1+swell,1-.04);swell=0.
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    if swell and len(q)>2: # 节:每节中间加一圈,节上粗一点
        uu=np.sort(np.r_[u,(u[1:]+u[:-1])/2]);nd=np.isin(uu,u);q=np.stack([np.interp(uu,u,q[:,k]) for k in range(3)],1);r=np.interp(uu,u,r)*np.where(nd,1+swell,1-.06);u=uu
    r=r*(1+.55*np.exp(-np.maximum(u-parent_r,0)/max(r[0]*2.6,.02))) if m<44 else r*(.35+.65*np.clip(u/max(r[0]*4,10),0,1)**.8)
    D=np.gradient(q,axis=0);D/=np.maximum(np.linalg.norm(D,axis=1),1e-9)[:,None];a=np.cross(D[0],[.3,.2,.93]);a/=np.linalg.norm(a);fr=[]
    for t in D:a=a-t*(a@t);a/=np.linalg.norm(a);fr.append(a)
    a=np.array(fr);b=np.cross(D,a);k=len(TB)
    if m>=44:
        m=int(np.clip(2*np.pi*r.max()/.3,44,84));ph=np.linspace(0,2*np.pi,m+1);U,Vv=np.meshgrid(ph/(2*np.pi),u);q1=noise2(U,Vv/700,k%97);q2=noise2(U,Vv/300,k%89+5);nu=max(int(2*np.pi*r.max()/1.1),6);f1=np.abs(np.sin(np.pi*(U*nu+.5*q1+Vv/33)));f2=np.abs(np.sin(np.pi*((U*nu+.5*q1)*.85-Vv/27+.5*q2)));pl=np.clip(np.minimum(f1,f2*1.15)/.42,0,1)**.65;kn=1+.10*np.sin(3*ph[None]+Vv*.1)+.05*q1+(.30*pl-.2)*np.minimum(1,r[:,None])/np.maximum(r[:,None],.3);sh_=(.5+.6*pl)[...,None]
    else:
        ph=np.linspace(0,2*np.pi,m+1);kn=1+(.09*np.sin(3*ph[None]+u[:,None]*.9+k)+.05*np.sin(5*ph[None]-u[:,None]*.6) if m>=10 else 0*ph[None]+0*u[:,None]);sh_=np.clip(1+2.4*(kn-1),.6,1.2)[...,None]
    e=np.cos(ph)[None,:,None]*a[:,None]+np.sin(ph)[None,:,None]*b[:,None];X=q[:,None]+e*(r[:,None]*kn)[...,None];X[:,-1]=X[:,0]
    t=np.clip(r/.35,0,1)[:,None,None];col=colf(t)*sh_;mo=(np.clip(e[...,2]*.8+.2,0,1)*np.clip(r/.12,0,1)[:,None])[...,None]*.7;
    vv_=np.r_[0,np.cumsum(np.diff(u)/np.maximum(2*np.pi*.5*(r[1:]+r[:-1]),.02))]/2;nt=max(round(2*np.pi*r.max()/3.),1);us.append(np.stack(np.broadcast_arrays(ph[None]/(2*np.pi)*nt+k*.37,vv_[:,None]*nt+k*.61),-1));ms.append(np.broadcast_to(mo[...,0],X.shape[:2]).ravel())
    TB.append((lv,X,None if m>=44 else e,np.broadcast_to(col,X.shape),np.broadcast_to(mo[...,0],X.shape[:2]),us.pop()));ms.clear()
wood=lambda t:np.array([112,84,60.])*(1-t)+np.array([176,139,96.])*t
for q,r in BG:tubeadd(q,r,44,wood,lv=1)
for q,r,lv in BR:
    m={2:14,3:7,4:4}[lv];tubeadd(q,r,m,wood,{2:.5,3:.08,4:.015}[lv],{2:.10,3:.20,4:.28}[lv],lv)
# ---- 叶子
def leafmesh(q,al,nn,sz,kind,det):
    """kind 0 古树叶:长圆; 1 藤叶:心形。颜色里放的是:r=横的位置 g=长的位置 b=深浅 a=种类"""
    M=len(q);w=np.cross(al,nn)
    if kind==0:
        x=np.array([0,.07,.2,.38,.56,.74,.89,1.]) if det else np.array([0,.2,.6,1.]);wd=np.interp(x,[0,.07,.2,.38,.56,.74,.89,1.],[0,.10,.205,.275,.27,.20,.10,0]);bk=0*x
    else:
        x=np.array([0,.03,.14,.3,.5,.7,.87,1.]) if det else np.array([0,.14,.5,1.]);wd=np.interp(x,[0,.03,.14,.3,.5,.7,.87,1.],[0,.2,.37,.40,.31,.18,.075,0]);bk=np.interp(x,[0,.03,.14,.3,1],[0,-.13,-.12,0,0])
    st=.24 if kind==0 else .45 # 叶柄
    bend=g.uniform(.10,.30,M)[:,None];V=[];N=[];C=[];tint=g.uniform(0,1,M)
    for k in range(len(x)):
        zc=-bend*sz*x[k]**2;c=q+al*sz*(st+x[k])+nn*zc;ed=nn*sz*wd[k]*.30
        for s_ in(-1,0,1):
            V.append(c+w*sz*wd[k]*s_+(ed if s_ else 0)+al*sz*bk[k]*(abs(s_)));N.append(nn-w*s_*.38+al*.25*x[k]);C.append(np.column_stack([np.full(M,.5+.5*s_),np.full(M,x[k]),tint,np.full(M,float(kind))]))
    b0=len(V)
    pw=np.maximum(sz*.013,.0016)
    for a_,s_ in((0,-1),(0,1),(st+.03,-1),(st+.03,1)):V.append(q+al*sz*a_+w*pw*s_-nn*sz*.04*(a_>0)*0);N.append(nn);C.append(np.column_stack([np.full(M,.5),np.full(M,-.0),tint,np.full(M,float(kind))]))
    F=[]
    for k in range(len(x)-1):
        a=3*k
        for b in(0,1):
            if k:F.append([a+b,a+b+1,a+b+4])
            if k<len(x)-2:F.append([a+b,a+b+4,a+b+3])
            if not k:pass
    # 第一段从一点张开
    F+=[[1,4,3],[1,5,4]];F=[t for t in F if t not in([0,4,3],[1,5,4])]+[[1,5,4]];F+=[[b0,b0+1,b0+3],[b0,b0+3,b0+2]]
    V=np.stack(V,1);N=np.stack(N,1);N/=np.linalg.norm(N,axis=2)[...,None];C=np.stack(C,1);nv=V.shape[1];f=(np.arange(M)[:,None,None]*nv+np.array(F)).reshape(-1,3);return V.reshape(-1,3),N.reshape(-1,3),f,C.reshape(-1,4)
if not ONLY:
    TQ=np.array([t[0] for t in TIPS]);TD=np.array([t[1] for t in TIPS]);TS=np.clip(np.array([t[2] for t in TIPS])/.8,.7,1.3);m=~bad(TQ+TD*(TS*.8+.1)[:,None],0,.03);TQ,TD,TS=TQ[m],TD[m],TS[m];NEAR=KW3.query(TQ)[0]<9.5
    print('叶簇',len(TQ),'近路的',int(NEAR.sum()),flush=True)
    FQ=[(b[0][len(b[0])//2],unit(b[0][-1]-b[0][0]),float(np.linalg.norm(b[0][-1]-b[0][0]))) for b in BR if b[2]==3]
# ---- 藤:另外一种植物,少。软的细茎绕着大分枝走,末尾垂下来;叶子心形,一片一片
VQ=[];VA=[];VN=[];VS_=[];nvine=0
vine=lambda t:np.array([112,132,62.])*np.ones_like(t)
for bi in g.permutation(len(BG)):
    if nvine>=max(3,int(n/38)):break
    q,rr=BG[bi];a=int(g.uniform(.38,.6)*len(q));ln=int(g.uniform(9,17)/.45);b=min(a+ln,len(q)-2)
    if b-a<12:continue
    D=np.gradient(q,axis=0);D/=np.linalg.norm(D,axis=1)[:,None];t=np.linspace(0,1,(b-a)*3);i=a+t*(b-a);f=lambda A:np.stack([np.interp(i,np.arange(len(q)),A[:,k]) for k in range(3)],1);c=f(q);d=f(D);w=np.cross(d,UP);w/=np.linalg.norm(w,axis=1)[:,None];v=np.cross(w,d);an=g.uniform(0,7)+t*(b-a)*.45/np.interp(i,np.arange(len(rr)),rr)*.42*(1 if g.random()<.5 else -1)+.25*np.sin(t*17);R=np.interp(i,np.arange(len(rr)),rr)*1.09+.03;X=c+(w*np.cos(an)[:,None]+v*np.sin(an)[:,None])*R[:,None]
    k=np.flatnonzero(-v@UP*0+((X-c)@UP)<-.6*R);k=k[k>len(X)*.5];e=int(k[-1]) if len(k) else len(X)-1;X=X[:e+1];hl=g.uniform(2.2,5.5);z=np.arange(0,hl,.12)[1:];sway=g.normal(0,.05,2);H_=X[-1]+np.column_stack([sway[0]*z+.05*np.sin(z*1.3),sway[1]*z+.05*np.cos(z*1.1),-z]);b_=bad(H_,.1);H_=H_[:b_.argmax()] if b_.any() else H_
    Y=np.vstack([X,H_]) if len(H_) else X
    for _ in range(3):Y[1:-1]=.5*Y[1:-1]+.25*(Y[2:]+Y[:-2])
    tubeadd(Y,np.linspace(.03,.008,len(Y)),6,vine,lv=5);nvine+=1;u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]
    for h_,x in enumerate(np.arange(.3,u[-1],.21)):
        p=np.array([np.interp(x,u,Y[:,k]) for k in range(3)]);j=min(np.searchsorted(u,x),len(Y)-1);T_=unit(Y[min(j+1,len(Y)-1)]-Y[max(j-1,0)]);hang=j>=len(X);o_=unit(np.cross(T_,[.4,.3,.87]))*(1 if h_%2 else -1) if hang else unit(X[min(j,len(X)-1)]-c[min(j,len(X)-1)]);al=unit(o_*.55-UP*.75+g.normal(0,.15,3));nn=o_+UP*.35+g.normal(0,.15,3);nn=unit(nn-al*(nn@al));VQ.append(p);VA.append(al);VN.append(nn);VS_.append(g.uniform(.10,.17))
print('藤',nvine,flush=True)
# ---- 分成 50 米一块,近、中、远三种精细程度
NC=max(round(n/50),1);ed=np.linspace(0,n,NC+1);chunk=lambda q:np.clip(np.searchsorted(ed,cKDTree(Pc).query(q)[1],'right')-1,0,NC-1)
def full(X):
    a,b=X.shape[:2];du=np.gradient(X,axis=1);du[:,0]=du[:,-1]=(X[:,1]-X[:,-2])/2 if np.allclose(X[:,0],X[:,-1]) else du[:,0];N=np.cross(du,np.gradient(X,axis=0));return N/np.maximum(np.linalg.norm(N,axis=2),1e-9)[...,None]
OUT={};CN=np.zeros((3,2),int);BUF={}
def emit(l,c,key,X,N,ok,col,al,uv,rs,cs):
    a,b=X.shape[:2];r=np.unique(np.linspace(0,a-1,max(int(np.ceil((a-1)/rs)),1)+1).round().astype(int));k=np.unique(np.linspace(0,b-1,min(cs,b-1)+1).round().astype(int));ix=np.ix_(r,k);X,N,ok,col,al,uv=X[ix],N[ix],ok[ix],col[ix],al[ix],uv[ix];a,b=X.shape[:2];I=np.arange(a*b).reshape(a,b);f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)
    f=f[ok.ravel()[f].any(1)]
    if not len(f):return
    v=X.reshape(-1,3);N=N.reshape(-1,3);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);fl=(nn*N[f].sum(1)).sum(1)<0;f[fl]=f[fl][:,::-1];u=np.unique(f);mp=np.full(len(v),-1);mp[u]=np.arange(len(u));BUF.setdefault((l,c,key),[]).append((v[u],N[u],mp[f],np.clip(col.reshape(-1,3)[u],0,255),al.ravel()[u],uv.reshape(-1,2)[u]))
for X,ok,col,mo,uv in STRG+[CORE]:
    N=full(X);
    if (N*(X-Pc[np.clip((np.arange(len(X))*(n/len(X))).astype(int),0,n-1)][:,None])).sum()<0:N=-N
    ri=np.arange(len(X))*(n/len(X))
    for c in range(NC):
        z=np.flatnonzero((ri>=ed[c]-1.)&(ri<=ed[c+1]+1.))
        for l,(rs,cd) in enumerate(((1.4,1.4),(4,3.6),(9,8))):emit(l,c,'ElderBough',X[z],N[z],ok[z],col[z],mo[z],uv[z],rs,max(int((X.shape[1]-1)/cd),6))
for lv,X,e,col,mo,uv in TB:
    N=full(X)if e is None else e
    if (N*(X-X.mean(1,keepdims=True))).sum()<0:N=-N
    c=int(chunk(X[:1].mean(1))[0]);ok=np.ones(X.shape[:2],bool);kk='ElderVine' if lv==5 else 'ElderBough'
    P_={1:((1.3,48),(3,16),(8,8)),2:((1.5,10),(4,5),(9,3)),3:((1.5,5),(3,3),None),5:((1,6),(3,4),None)}[lv]
    for l,q in enumerate(P_):
        if q:emit(l,c,kk,X,N,ok,col,mo,uv,q[0],q[1])
for (l,c,key),L in BUF.items():
    o=np.r_[0,np.cumsum([len(a[0]) for a in L])[:-1]];K_=f'{l}_{c}_{key}_';F_=np.vstack([a[2]+b for a,b in zip(L,o)]);CN[l,0]+=len(F_);OUT.update({K_+'v':np.vstack([a[0] for a in L]).astype('f4'),K_+'n':np.vstack([a[1] for a in L]).astype('f4'),K_+'f':F_.astype('i4'),K_+'c':np.column_stack([np.vstack([a[3] for a in L])/255.,np.concatenate([a[4] for a in L])]).astype('f4'),K_+'u':np.vstack([a[5] for a in L]).astype('f4')})
if VQ:
    v,N,f,C=leafmesh(np.array(VQ),np.array(VA),np.array(VN),np.array(VS_)[:,None],1,True);c=chunk(v[f[:,0]])
    for k in np.unique(c):
        F=f[c==k];u=np.unique(F);mp=np.full(len(v),-1);mp[u]=np.arange(len(u));K_=f'0_{k}_ElderNearLeaf_';OUT.update({K_+'v':v[u].astype('f4'),K_+'n':N[u].astype('f4'),K_+'f':mp[F].astype('i4'),K_+'c':C[u].astype('f4')})
# 叶簇的位置:x 是枝的方向,z 朝上
def frame(D_):
    w=np.cross(UP,D_);ln=np.linalg.norm(w,axis=1);w[ln<.05]=[0,1,0];w/=np.linalg.norm(w,axis=1)[:,None];return D_,w,np.cross(D_,w)
if ONLY:
    np.savez_compressed(OUTF,块=NC,Pc=Pc,Rc=Rc,T=T,dn=dn,sd=sd,WK=WK,HS=np.array([[*o,r,h] for o,r,h in HS]),**OUT);[print('精细',l,'三角',CN[l,0]) for l in range(3)];sys.exit()
x_,y_,z_=frame(TD);va=g.integers(0,4,len(TQ));OUT.update(簇=np.column_stack([TQ,x_*TS[:,None],y_*TS[:,None],z_*TS[:,None],chunk(TQ),va,NEAR]).astype('f4'))
Fq=np.array([a[0] for a in FQ]);Fd=np.array([a[1] for a in FQ]);Fs=np.array([a[2] for a in FQ])*.5+.45;x_,y_,z_=frame(Fd);OUT['丛']=np.column_stack([Fq,x_*Fs[:,None],y_*Fs[:,None],z_*Fs[:,None],chunk(Fq),g.integers(0,4,len(Fq)),0*Fs]).astype('f4')
for l in range(3):print('精细',l,'三角',CN[l,0])
np.savez_compressed(OUTF,块=NC,Pc=Pc,Rc=Rc,T=T,dn=dn,sd=sd,WK=WK,HS=np.array([[*o,r,h] for o,r,h in HS]),**OUT)
