"""匝道的路面、线、桥、护栏、牌子、四周的土。line.py 的 build 里叫"""
import line as X
from core import *
import exit as E_,clash,triangle as TR
from line import soup,put,hx,LINE,ASP,GIRD,CLN,EDGE_,T_,tk
V=.45          # 边线外面还有多宽的路
def sweepP(mat,P,nd,col,sk,ao=1.,uv=None,keep=None,coll=False):
    """P：(站,点,3)（X,海拔,Z）；nd：大概朝哪边 (站,3) 或 (3)；sk：属于哪一段"""
    n,m=P.shape[:2];dS=np.gradient(P,axis=0);D=P[:,1:]-P[:,:-1];N=np.cross((dS[:,1:]+dS[:,:-1])/2,D);l=np.linalg.norm(N,axis=-1);nd=np.broadcast_to(np.asarray(nd,float).reshape((-1,1,3)) if np.ndim(nd)>1 else np.asarray(nd,float),(n,m-1,3));N/=np.maximum(l,1e-9)[...,None];N=np.where((N*nd).sum(-1)[...,None]<0,-N,N);N=np.where(l[...,None]<1e-7,nd,N)
    i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');i,j=i.ravel(),j.ravel()
    if keep is not None:k=keep(i,j);i,j=i[k],j[k]
    if not len(i):return
    U=np.stack([np.broadcast_to(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,0],axis=0),axis=1))][:,None],(n,m)),np.r_['1,2,0',np.zeros((n,1)),np.cumsum(np.linalg.norm(D,axis=-1),1)]],-1) if uv is None else uv
    g_=lambda a,b:(P[a,b],N[a,j],U[a,b]);q=[g_(i,j),g_(i+1,j),g_(i+1,j+1),g_(i,j),g_(i+1,j+1),g_(i,j+1)];A=[np.stack([v[k] for v in q],1) for k in range(3)];f=np.cross(A[0][:,1]-A[0][:,0],A[0][:,2]-A[0][:,0])+np.cross(A[0][:,4]-A[0][:,3],A[0][:,5]-A[0][:,3]);b=(f*A[1][:,0]).sum(1)<0
    for a in A:a[b]=a[b][:,[0,2,1,3,5,4]]
    t=[a.reshape((-1,3)+a.shape[2:]) for a in A];ok=np.linalg.norm(np.cross(t[0][:,1]-t[0][:,0],t[0][:,2]-t[0][:,0]),axis=1)>1e-6;z=[a[ok].reshape((-1,)+a.shape[2:]) for a in t]
    if len(z[0]):
        soup(sk,mat,*z,np.tile(np.asarray(col,float),(len(z[0]),1)),np.full(len(z[0]),ao))
        if coll:T_[sk].C.append(z[0])
def W3(p,z):return np.stack([p[...,0],np.broadcast_to(z,p.shape[:-1]),p[...,1]],-1)
from core import _RT,_RP
up=np.array([0,1.,0])
def prep(q):
    ro=getattr(q,'road',None);q.rs=0;q.we={1:np.full(len(q.L),1.2),-1:np.full(len(q.L),1.2)}          # 水泥边多宽：靠旧路那边遇到路就收掉，外边到尖头收窄
    q.zo={1:np.full(len(q.L),-.055),-1:np.full(len(q.L),-.055)}
    if ro is not None and q.tip>0:
        l_=clash.ln[ro];p_=np.array(l_.interpolate(l_.project(sh.Point(*q.P[-1]))).coords[0]);q.rs=int(np.sign((p_-q.P[-1])@q.N[-1]));gp=sh.distance(sh.points(q.P),l_)-clash.wd[ro]-q.h-V;far_=q.L[-1]-q.L>q.tip+90
        q.we[q.rs]=np.where(far_|(gp>.85),1.2,np.maximum(gp,-.3)+.35);k_=np.flatnonzero(~far_&(gp<=1.7));w_=np.clip((1.7-gp[k_])/.7,0,1);q.zo[q.rs][k_]=-.055*(1-w_)+w_*np.clip([E_.rz(ro,q.P[i])[0]-.03-q.z[i] for i in k_],-.6,.6);q.we[-q.rs]=np.minimum(1.2,.04+(q.L[-1]-q.L)/10.)
    k=max(2,min(q.ns,len(q.L)-2));q.os=int(np.sign((q.N[k]*(fr(q.s[k])[2]*q.e)).sum())) if not q.over else 1;q.sk=tk(float(q.s[min(q.ns,len(q.s)-1)])) if not q.over else tk(float(q.s[len(q.s)//2]));q.out=q.P+q.N*(q.os*(q.h+V))[:,None];q.inn=q.P-q.N*(q.os*(q.h+V))[:,None]
    q.nat=hm(*q.P.T);f=q.z-np.minimum(q.nat,np.minimum(hm(*q.out.T),hm(*q.inn.T)));v=f>7.;a=q.sp
    # 一小段一小段的桥并起来；太短的用土堤
    v=minimum_filter1d(maximum_filter1d(v.astype(float),9),9)>0;v&=maximum_filter1d(minimum_filter1d(v.astype(float),9),9)>0
    for p,r in X.BRG:
        m=(q.s>=p)&(q.s<=r)&(np.arange(len(q.s))<=q.sp);v=np.where(m,True,v)          # 还贴着高速桥面的
    if q.over:v=(np.abs(q.d)<13.2+10)&(q.s>1000)|(f>7)
    tail=q.L>q.L[-1]-(q.fd if q.j==1 else 16);q.v=v&~tail
    q.vr=[(z[0],z[-1]) for z in np.split(np.flatnonzero(q.v),np.flatnonzero(np.diff(np.flatnonzero(q.v))>1)+1) if len(z)>2]
for q in E_.RAMPS:prep(q)
LANES=[]          # 高速右边那条实线换成粗虚线的地方
for q in E_.RAMPS:
    if q.over:continue
    k=np.flatnonzero(q.gap<.35);n=int(k[k<=q.sp].max()) if len(k) else q.ns;q.nose=n;a,b=sorted((float(q.s[0]),float(q.s[n])));LANES.append((a,b,q.e))
    if q.n2:k=np.flatnonzero((q.gap<.35)&(np.arange(len(q.L))>q.sp2));q.nose2=int(k.min());a,b=sorted((float(q.s[-1]),float(q.s[q.nose2])));LANES.append((a,b,int(np.sign(q.d[-1]))))
def lamplist():
    o=[]
    for q in E_.RAMPS:
        e=len(q.L)-1-int((q.fd+2)/3) if not q.over else len(q.L)-2
        if q.tip:          # 路口那盏：在外边，照着让路线和旧路
            i=int(np.searchsorted(q.L,q.L[-1]-q.tip-4.));p=q.P[i]-q.N[i]*q.rs*(q.h[i]+1.05);o.append((p[0],float(q.z[i])-.06,p[1],q.N[i][0]*q.rs,q.N[i][1]*q.rs,float(q.s[i]),0))
        for l in np.arange(6. if not q.over else 30.,q.L[e],36.):
            i=int(np.searchsorted(q.L,l));p=q.P[i]+q.N[i]*q.os*(q.h[i]+1.05)
            if q.over and abs(q.d[i])<17:continue
            o.append((p[0],float(q.z[i])-.06,p[1],-q.N[i][0]*q.os,-q.N[i][1]*q.os,float(q.s[i]),0))
    return o
def railpath(A,z,sk,nm,e_,s0=None):
    """护栏照一条线摆。A：点；零件 +Z 朝外（离路远的那边）；e_=+1：外面在走的方向的右边"""
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))];n=max(1,int(round(l[-1]/4.)));c=(np.arange(n)+.5)*l[-1]/n;f=l[-1]/n/4.;at=lambda v:np.array([np.interp(v,l,A[:,0]),np.interp(v,l,A[:,1]),np.interp(v,l,z)])
    for i,v in enumerate(c):
        a,b=at(v-l[-1]/n/2),at(v+l[-1]/n/2);d=(b-a)[:2];L_=np.hypot(*d);d=d/L_*e_;m=(a+b)/2;k=nm if nm=='桥栏' else ('护栏' if i%2==0 else '护栏无反光');T_[sk].I.setdefault(k,[]).append((m[0],m[2],m[1],math.atan2(d[1],d[0]),(b[2]-a[2])/L_*e_,L_/4.,1.,1.,1,1,1))
    if nm!='桥栏':
        m=at(l[-1] if e_>0 else 0.);a,b=(at(l[-1]-1),at(l[-1])) if e_>0 else (at(0),at(1));d=(b-a)[:2]*e_;T_[sk].I.setdefault('护栏尾柱',[]).append((m[0],m[2],m[1],math.atan2(d[1],d[0]),0,1,1,1,1,1,1))
def head(A,z,sk,i,o,e_):          # 护栏的头
    j=i+1 if i==0 else i-1;d=(A[i]-A[j]);d/=np.hypot(*d);a=d*o*1.;p=A[i];t=d;T_[sk].I.setdefault('护栏头',[]).append((p[0],z[i],p[1],math.atan2(t[1]*1.,t[0]*1.) if True else 0,0,1.,1.,(1. if e_*o>0 else -1.),1,1,1))
def ribbon(q):
    n=len(q.L);z=q.z;sp=q.sp;sk=q.sk;o,i_=q.out,q.inn;Mz=cz(q.s)
    if not q.over:
        a=slice(0,sp+1);me=xy(q.s[a],q.e*13.04);inn=np.abs(q.d[a])-q.h[a]-V;k=inn<13.19;I=np.where(k[:,None],me,i_[a]);zi=np.where(k,Mz[a]-.004,z[a]);sweepP('柏油',np.stack([W3(me,Mz[a]-.004),W3(I,zi),W3(o[a],z[a])],1),up,ASP,sk,coll=True)
        if q.n2:
            b=slice(q.sp2,n);e2=int(np.sign(q.d[-1]));me=xy(q.s[b],e2*13.04);inn=np.abs(q.d[b])-q.h[b]-V;k=inn<13.19
            far=np.where((((q.out[b]-C[KT.query(q.out[b])[1]])**2).sum(1)>((q.inn[b]-C[KT.query(q.inn[b])[1]])**2).sum(1))[:,None],q.out[b],q.inn[b]);ner=np.where((far==q.out[b]).all(1)[:,None],q.inn[b],q.out[b]);I=np.where(k[:,None],me,ner);sweepP('柏油',np.stack([W3(me,Mz[b]-.004),W3(I,np.where(k,Mz[b]-.004,z[b])),W3(far,z[b])],1),up,ASP,tk(float(q.s[-1])),coll=True)
    b=slice(sp,(q.sp2+1) if q.n2 else n);dz=np.zeros(n)
    if not q.n2 and not q.over:dz=.02*sm((q.L-q.L[-1]+q.fd+6)/8.)
    if q.n!='风口立交' or True:sweepP('柏油',np.stack([W3(i_[b],z[b]+dz[b]),W3(q.P[b],z[b]+dz[b]),W3(o[b],z[b]+dz[b])],1),up,ASP,sk,coll=True)
    # 边线
    end=n-int((q.fd if q.j==1 else 4)/3)-1 if not q.n2 and q.n!='风口立交' else n
    for sd,a0 in((q.os,0),(-q.os,q.nose if not q.over else 0)):
        b_=n-1 if q.tip and sd==-q.rs else end if not q.n2 else (n if sd==(q.os if int(np.sign(q.d[-1]))==0 else q.os) else q.nose2);r=np.arange(a0,b_)
        if len(r)<2:continue
        c=q.h[r]-.25;ln=[q.P[r]+q.N[r]*(sd*(c+w))[:,None] for w in(-.08,.08)];k=c>.2;sweepP('标线',np.stack([W3(ln[0],z[r]+dz[r]+.010),W3(ln[1],z[r]+dz[r]+.010)],1),up,LINE,sk,keep=lambda i,j:k[i]&k[i+1])
    if not q.over:
        for a,b,e in [l for l in LANES if abs(l[0]-min(q.s[0],q.s[q.nose]))<.01 and l[2]==q.e]+([l for l in LANES if abs(l[0]-min(q.s[-1],q.s[q.nose2]))<.01] if q.n2 else []):
            for v in np.arange(a+1,b-2.4,4.8):X.sweep('标线',np.array([v,v+2.4]),[e*10.7-.20,e*10.7+.20],[.010]*2,(0,1),LINE)
        # 分开的地方：斜线
        for (i0,i1,e) in [(q.nose+1,q.sp,q.e)]+([(q.nose2-1,q.sp2,int(np.sign(q.d[-1])))] if q.n2 else []):
            st=1 if i1>i0 else -1
            for i in range(i0,i1,st):
                s0=q.s[i];s1=q.s[i+st];g0=abs(q.d[i])-q.h[i]+.05
                if g0-10.95<.5:continue
                a=xy(s0,e*10.95);a2=xy(s0+(s1-s0)*.16,e*10.95);b1=xy(s1,e*(abs(q.d[i+st])-q.h[i+st]+.1));b2=xy(s1+(s1-s0)*.16,e*(abs(q.d[i+st])-q.h[i+st]+.1));P=np.stack([np.stack([a,b1]),np.stack([a2,b2])]);f=lambda p:cz(su(p[...,0],p[...,1])[0]).reshape(p.shape[:-1])+.0
                w=np.stack([[cz(s0),q.z[i+st]],[cz(s0),q.z[i+st]]])+.012;sweepP('标线',W3(P,w),up,LINE,sk)
    # 箭头
    for f in((.45,.72) if not q.over else ()):
        i=int((q.sp+(end-q.sp)*f));t=q.T[i]*(1 if q.lv else -1);nn=np.array([-t[1],t[0]]);c=q.P[i];pt=np.array([(-1.7,-.09),(.5,-.09),(.5,-.38),(1.7,0),(.5,.38),(.5,.09),(-1.7,.09)]);W_=c+pt[:,:1]*t+pt[:,1:]*nn;zz=np.interp((W_-c)@q.T[i]+q.L[i],q.L,z)+.012;Q=W3(W_,zz);tri=[(0,1,5),(0,5,6),(2,3,4)];A=np.array([Q[list(v)] for v in tri]);b=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])[:,1]<0;A[b]=A[b][:,[0,2,1]];A=A.reshape(-1,3);soup(sk,'标线',A,np.tile(up,(9,1)),A[:,[0,2]],np.tile(LINE,(9,1)),np.ones(9))
def structure(q):
    """桥：箱梁、柱子、两头的挡墙；土堤：水泥边"""
    n=len(q.L);z=q.z;sk=q.sk
    for a,b in q.vr:
        a=max(a,q.sp if not q.over else 0)
        if b-a<2:continue
        r=np.arange(a,b+1);w=(q.h+V)[r];O=lambda u,h:W3(q.P[r]+q.N[r]*u[:,None],z[r]+h);pf=[(w,0),(w+.02,-.06),(w,-.45),(w*.62,-.6),(w*.55,-1.25),(-w*.55,-1.25),(-w*.62,-.6),(-w,-.45),(-w-.02,-.06),(-w,0)];P=np.stack([O(u,h) for u,h in pf],1);N3=np.stack([q.N[r][:,0],0*w,q.N[r][:,1]],1);nd=[N3+up*.3,N3,N3*.2-up,N3-up*.3,-up+0*N3,-N3-up*.3,-N3*.2-up,-N3,-N3+up*.3]
        for j in range(9):sweepP('石',P[:,j:j+2],nd[j],GIRD,sk,ao=.9 if 2<j<6 else 1.)
        l=q.L[b]-q.L[a];m=max(1,int(round(l/24.)))
        for v in (np.arange(m)+.5)*l/m+q.L[a]:
            i=int(np.searchsorted(q.L,v));p=q.P[i]
            if q.over and abs(q.d[i])<13.2+1.6:continue
            zb=float(hm(*p));
            if z[i]-zb<3 or min(v-q.L[a],q.L[b]-v)<5:continue
            a_=math.atan2(q.T[i][1],q.T[i][0]);X.box(sk,(p[0],z[i]-1.25-.42,p[1]),a_,w.mean()*.62,.42,.75,GIRD);X.column(sk,p,.72,.72,zb-2.,z[i]-1.6,GIRD);X.column(sk,p,1.15,1.1,zb-1.5,zb+.3,hx('#b9b4a4'));COLS.append((q.i,round(float(z[i]-zb),1),p))
        for i,o in((a,1),(b,-1)):
            if 2<i<n-3 and i>(q.sp if not q.over else 0):p=q.P[i];a_=math.atan2(q.T[i][1],q.T[i][0]);hh=min(6.,max(1.5,z[i]-float(hm(*p))+1.5))/2;X.box(sk,(p[0]-q.T[i][0]*o*.3,z[i]-.47-hh,p[1]-q.T[i][1]*o*.3),a_,float(q.h[i]+V)-.02,hh,.45,hx('#c6c0ae'))
COLS=[]
def sides(q):
    n=len(q.L);z=q.z;sk=q.sk;end=n-1-int((q.fd+4)/3) if q.n!='风口立交' else n-1
    for sd in(q.os,-q.os):
        a0=0 if (sd==q.os or q.over) else q.sp;a1=end
        if q.n2:
            e2=(np.sign(q.d[-1]));o2=(q.N[-1]*(fr(q.s[-1])[2]*e2)).sum()>0;a1=n-1 if (sd>0)==o2 else q.sp2
        if q.over and False:pass
        r=np.arange(a0,a1+1);v=q.v[r].copy();cut=np.flatnonzero(np.diff(v.astype(int)));A=q.P+q.N*(sd*(q.h+.15))[:,None];B=q.P+q.N*(sd*(q.h+V))[:,None]
        for z_ in np.split(r,cut+1):
            if len(z_)<2:continue
            z_=np.arange(z_[0],min(z_[-1]+1,a1)+1)
            if len(z_)<3:continue
            br=q.v[z_[1]];l=A[z_];nn=q.N[z_]*sd;e_=1 if (np.array([-q.T[z_[0]][1],q.T[z_[0]][0]])@nn[0])>0 else -1
            railpath(A[z_],z[z_],sk,'桥栏' if br else '护栏',e_)
        a1=n-1 if not q.n2 else a1;r=np.arange(a0,a1+1)
        for z_ in np.split(r,np.flatnonzero(np.diff(q.v[r].astype(int)))+1):          # 水泥边：贴地的地方都有，一直到旧路
            if q.v[z_[0]]:continue
            z_=np.arange(max(a0,z_[0]-1),min(z_[-1]+1,a1)+1)
            if len(z_)<2:continue
            w=(q.h+V)[z_];nn=q.N[z_]*sd;P=np.stack([W3(q.P[z_]+q.N[z_]*(sd*(w+x))[:,None],z[z_]+h) for x,h in((-.35,-.03),(q.we[1 if sd>0 else -1][z_],q.zo[1 if sd>0 else -1][z_]),(q.we[1 if sd>0 else -1][z_]+.01,-.5))],1);sweepP('石',P[:,:2],up,CLN,sk,ao=.95,coll=True);sweepP('石',P[:,1:],W3(nn,0.),EDGE_,sk)
# ================= 四周的土
def zone(name):
    Q=[q for q in E_.RAMPS if q.n==name];bd=[];rib=[]
    for q in Q:
        r=np.arange(0 if not q.over else 0,len(q.L));w=q.h+V+1.2;k=~q.v
        wp,wm=q.h+V+q.we[1],q.h+V+q.we[-1];L_=np.r_[q.P+q.N*wp[:,None],(q.P-q.N*wm[:,None])[::-1]];q.poly=sh.make_valid(sh.Polygon(L_)).buffer(0)
        for z_ in np.split(r,np.flatnonzero(np.diff(k.astype(int)))+1):
            if k[z_[0]] and len(z_)>1:bd.append((q,z_));z2=np.arange(max(z_[0]-1,0),min(z_[-1]+1,len(q.L)-1)+1) if False else z_;q.gp=getattr(q,'gp',[])+[sh.make_valid(sh.Polygon(np.r_[q.P[z2]+q.N[z2]*(wp[z2]-.05)[:,None],(q.P[z2]-q.N[z2]*(wm[z2]-.05)[:,None])[::-1]]))]
    main=[(a,b) for a,b in GND];MS=[]
    for q in Q:
        if not q.over:
            for (i0,e) in [(0,q.e)]+([(len(q.L)-1,int(np.sign(q.d[-1])))] if q.n2 else []):
                k=np.flatnonzero((np.abs(q.d)<62)&(q.d*e>0)&(np.abs(q.s-q.s[i0])<500));MS.append((float(q.s[k].min())-4,float(q.s[k].max())+4,e))
    return Q,bd,MS
ZONES={};NOSL=[]
for nm in sorted(OPEN):
    Q,bd,MS=zone(nm);ZONES[nm]=(Q,bd,MS);NOSL+=MS
def main_u(pts):
    s,u=su(pts[:,0],pts[:,1]);ok=np.zeros(len(s),bool)
    for a,b in GND:ok|=(s>=a)&(s<=b)
    return s,u,ok
def ground(pts,Q,bd):
    nat=hm(pts[:,0],pts[:,1]);lo=np.full(len(pts),-1e9);hi=np.full(len(pts),1e9);near=np.full(len(pts),1e9);nz=nat.copy()
    def use(x,z,c0,f0):
        nonlocal near,nz
        l=z-.075-np.maximum(x-f0,0)/1.6;u=z-.075+np.maximum(x-c0,0)/1.25;lo[:]=np.maximum(lo,l);hi[:]=np.minimum(hi,u);k=x<near;near[k]=x[k];nz=np.where(k,np.clip(nat,l,u),nz)
    s,u,ok=main_u(pts);x=np.where(ok,np.abs(u)-APR,1e9);use(np.maximum(x,0),cz(s),.3,0.)
    for q,z_ in bd:
        a_,b_=z_[0],z_[-1];n_=max(2,int((q.L[b_]-q.L[a_])/.25));l_=np.linspace(q.L[a_],q.L[b_],n_);iz=lambda v:np.interp(l_,q.L,v);Dn=np.c_[iz(q.P[:,0]),iz(q.P[:,1])];d,i=cKDTree(Dn).query(pts);sd_=((pts-Dn[i])*np.c_[iz(q.N[:,0]),iz(q.N[:,1])][i]).sum(1)>0;hw=iz(q.h)[i]+V+np.where(sd_,iz(q.we[1])[i],iz(q.we[-1])[i]);x=np.maximum(d-hw,0);use(x,iz(q.z)[i],.3,0.)
    g_=np.clip(nat,lo,hi);g_=np.where(lo>hi,nz,g_);dr,ir=_RT.query(pts,distance_upper_bound=14.);k=np.isfinite(dr);rq=_RP[ir[k]];ex=np.maximum(np.sqrt(np.maximum(dr[k]**2-1.,0))-rq[:,3]-.3,0);g_[k]=np.minimum(g_[k],rq[:,2]-.08+ex*1.25)          # 旧路底下、路边不高过路面
    return g_,nat
def roadside(nm):
    """旧路边上我们的地比路低的地方：补一面水泥路边，不露路底"""
    Q,bd,MS=ZONES[nm];zp=sh.union_all([sh.LineString(q.P).buffer(46) for q in Q]);hz=[sh.union_all([sh.Polygon(r[0]) for r in ZP])];sh.prepare(hz[0])
    for k in clash.TR.query(zp,'intersects'):
        r=clash.RD[k]
        if r['种类'] not in('hw','main','rural','street','lane','ramp','track'):continue
        a=np.array(r['线形'],float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];t=np.arange(0,d[-1],1.5);
        if len(t)<3:continue
        P=np.stack([np.interp(t,d,a[:,j]) for j in range(3)],1);T=np.gradient(P[:,:2],axis=0);T/=np.maximum(np.hypot(*T.T),1e-9)[:,None];N=np.c_[-T[:,1],T[:,0]]
        for sd in(1,-1):
            e=P[:,:2]+N*sd*(clash.wd[k]-.03);o=e+N*sd*.3;k_=sh.contains_xy(hz[0],o[:,0],o[:,1])&sh.contains_xy(zp,o[:,0],o[:,1]);g_=np.full(len(t),1e9)
            if not k_.any():continue
            g_[k_]=ground(o[k_],Q,bd)[0];k_&=g_<P[:,2]-.06
            for z_ in np.split(np.arange(len(t)),np.flatnonzero(np.diff(k_.astype(int)))+1):
                if k_[z_[0]] and len(z_)>1:z_=np.arange(max(z_[0]-1,0),min(z_[-1]+2,len(t)));X_=np.stack([W3(e[z_],P[z_,2]+.05),W3(e[z_]+N[z_]*sd*.02,np.minimum(g_[z_],P[z_,2])-.4)],1);sweepP('石',X_,W3(N[z_]*sd,0.),EDGE_,tk(float(su(*e[z_[:1]].T)[0][0])))
def terrain(nm):
    Q,bd,MS=ZONES[nm];hole=[];zp=[]
    for q in Q:hole+=getattr(q,'gp',[]);zp.append(sh.LineString(q.P).buffer(46))
    for a,b in GND:hole.append(sh.make_valid(sh.Polygon(np.r_[xy(np.arange(a,b+4.9,5.).clip(a,b),-APR),xy(np.arange(a,b+4.9,5.).clip(a,b)[::-1],APR)])))
    for a,b,e in MS:s=np.arange(a,b,5.);zp.append(sh.Polygon(np.r_[xy(s,e*APR),xy(s,e*46.)[::-1]]))
    zp=sh.union_all(zp);keep=[]          # 高速自己的坡（另一边、前后）留着
    for a,b,e,s,u in X.EDGES:keep.append(sh.make_valid(sh.Polygon(np.r_[xy(s,0*s),xy(s,e*u)[::-1]])))
    # 桥下面不动：只留离贴地的匝道 46 米以内的
    gnd=sh.union_all([sh.LineString(q.P[z_]).buffer(46,cap_style='round') for q,z_ in bd]+[sh.Polygon(np.r_[xy(s,e*APR),xy(s,e*46.)[::-1]]) for a,b,e in MS for x,y in GND if min(b,y)-max(a,x)>6 for s in [np.arange(max(a,x),min(b,y),5.)]])
    KP=sh.union_all(keep)
    road=sh.union_all([clash.ln[k].buffer(clash.wd[k]+.6,cap_style='flat') for k in clash.TR.query(zp,'intersects')]);grandz=sh.union_all(hole)
    Z_=zp.intersection(gnd).difference(grandz).difference(KP.buffer(-.35)).buffer(-.004);Z_=sh.union_all([p for p in sh.get_parts(Z_) if p.geom_type=='Polygon' and p.area>.02])
    for p in sh.get_parts(Z_):
        p=sh.simplify(p,.03) if p.area>4 else p;V_=[];idx={};sg=[];hl=[]
        def vid(c):
            k=(round(c[0],2),round(c[1],2));
            if k not in idx:idx[k]=len(V_);V_.append(k)
            return idx[k]
        for ring in [p.exterior,*p.interiors]:
            c=sh.get_coordinates(sh.segmentize(ring,3.))
            for a,b in zip(c[:-1],c[1:]):
                i,j=vid(a),vid(b)
                if i!=j:sg.append((i,j))
        for r in p.interiors:hl.append(sh.Polygon(r).representative_point().coords[0])
        b=p.bounds;gx,gy=np.meshgrid(np.arange(b[0]+2,b[2],4.),np.arange(b[1]+2,b[3],4.));pt=np.c_[gx.ravel(),gy.ravel()];pt=pt[sh.contains_xy(p.buffer(-1.2),pt[:,0],pt[:,1])];V_+= [tuple(v) for v in pt];o=np.array(V_[0]);d=dict(vertices=np.array(V_)-o,segments=np.array(sg))
        if hl:d['holes']=np.array(hl)-o
        r=TR.triangulate(d,'pYY');v=r['vertices']+o;F=r['triangles'];h,nat=ground(v,Q,bd);h=h-.05*sh.contains_xy(KP.buffer(-.02),v[:,0],v[:,1]);P=np.c_[v[:,0],h,v[:,1]];q=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);b=q[:,1]<0;F[b]=F[b][:,[0,2,1]];q[b]*=-1;vn=np.zeros_like(P);[np.add.at(vn,F[:,j],q) for j in range(3)];vn/=np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None]
        s=su(*v.mean(0)[:,None])[0][0];sw=X.SANDW(su(v[:,0],v[:,1])[0]);tc=X.tint(v[:,0],v[:,1]);cv=hx('#83aa58')*tc*(1-sw)[:,None]+hx('#d6ad7c')*tc*sw[:,None];ks=np.minimum(X.NT-1,(su(*v[F].mean(1).T)[0]//X.TL).astype(int)).clip(0);f=F
        for k in np.unique(ks):
            z=f[ks==k].ravel()
            soup(int(k),'沙地' if sw.mean()>.5 else '草地',P[z],vn[z],v[z]/2.4,cv[z],np.ones(len(z)));T_[int(k)].C.append(P[z])
        ZP.append([[[round(c,2) for c in q_] for q_ in sh.get_coordinates(r_)] for r_ in [p.exterior,*p.interiors]]);FILL.append((nm,round(float((h-nat).max()),1),round(float((h-nat).min()),1)))
ZP=[];FILL=[]
NAME={'渡口村口':'1','绿洲北口':'8','风口立交':'风口'}
def exsigns():
    for q in E_.RAMPS:
        if q.over:continue
        e=q.e;dr=q.dir;nm=q.n+('2' if q.i==65 else '')
        if q.lv:
            s0=float(q.s[0]);a=s0-dr*450.;b=s0-dr*6.
            for s_,k in((a,'预告'),(b,'出口')):
                if not S0+5<s_<S1-5:s_=float(np.clip(s_,S0+30,S1-30))
                for o in sorted(np.arange(-40,41,2),key=abs):
                    if min(abs(s_+o-t) for t in X.LS_)>3.5 and all(abs(s_+o-t)>9 for t,_ in X.ABUT) and not any(f==e and x<s_+o<y for x,y,f in E_.OPENS) and du(np.array([s_+o]),e)[0]<.01:s_=s_+o;break
                put(s_,'悬臂牌架',13.55,e,flip=True);X.onbr(s_) and put(s_,'桥灯托座',13.40,e,sx=1.6);X.plate(s_,e,7.45,5.9+1.35,k+nm,dr,back=.155);X.SIGN.append((s_,e,[k+nm]))
        else:
            s_=float(q.s[q.sp])-dr*90;X.sidesign(s_,e,[('汇入','三角')],dr)
def ramp_signs():
    for q in E_.RAMPS:
        if q.over or q.n2:continue
        i=q.sp+7;sd=q.os;p=q.P[i]+q.N[i]*sd*(q.h[i]+1.0);t=q.T[i]*(1 if q.lv else -1);X.freesign(q.sk,p,float(q.z[i]),t,[('限速50','圆')])
def joint(q):
    """标准路口（匝道接旧路）：并排那段用粗虚线，让路线、让路牌；上高速的有绿底指路牌"""
    if not q.tip:return
    n=len(q.L);z=q.z+.032;sk=q.sk;rs=q.rs;L1=q.L[-1];a=L1-q.fd+2;at=lambda l,u:(lambda p:p)(np.array([np.interp(l,q.L,q.P[:,0]+q.N[:,0]*u),np.interp(l,q.L,q.P[:,1]+q.N[:,1]*u)]));zz=lambda l:float(np.interp(l,q.L,z))
    gp=sh.distance(sh.points(q.P),clash.ln[q.road])-clash.wd[q.road]-q.h;i0=int(np.flatnonzero(gp>.5).max())+1 if (gp>.5).any() else 0;ls=float(q.L[min(i0,n-2)])          # 从这里开始贴着旧路
    for l in np.arange(ls+.5,L1-6.,4.8):          # 粗虚线画在两条路的接缝上
        e=rs*(q.h);P=np.array([[at(l,e-rs*.02),at(l,e-rs*.32)],[at(l+2.4,np.interp(l+2.4,q.L,e)-rs*.02),at(l+2.4,np.interp(l+2.4,q.L,e)-rs*.32)]]) if False else None
        o=[];
        for v in(l,l+2.4):h_=float(np.interp(v,q.L,q.h));o.append([at(v,rs*(h_-.01)),at(v,rs*(h_-.27))])
        sweepP('标线',np.array([[W3(x,zz(v)) for x in r] for r,v in zip(o,(l,l+2.4))]),up,LINE,sk)
    t=lambda l:np.array([np.interp(l,q.L,q.T[:,0]),np.interp(l,q.L,q.T[:,1])]);side=lambda l,u:at(l,-rs*(float(np.interp(l,q.L,q.h))+u))
    if q.lv:          # 下高速：让路线（一排白三角，尖朝着来车）和让路牌；反方向看到禁止驶入
        l=max(ls-4.,a-10.);h_=float(np.interp(l,q.L,q.h))-.35;m_=int(2*h_/.75);A=[]
        for j in range(m_):
            u=-h_+(j+.5)*2*h_/m_;p=[at(l,u-.26),at(l,u+.26),at(l-.85,u)];T=np.stack([W3(x,zz(l)-.012) for x in p]);A.append(T if np.cross(T[1]-T[0],T[2]-T[0])[1]>0 else T[[0,2,1]])
        A=np.concatenate(A);soup(sk,'标线',A,np.tile(up,(len(A),1)),A[:,[0,2]],np.tile(LINE,(len(A),1)),np.ones(len(A)))
        X.freesign(sk,side(l-2.,1.),zz(l-2.),t(l),[('让路','倒三角')]);X.freesign(sk,at(l-14.,rs*(float(np.interp(l-14.,q.L,q.h))+1.)),zz(l-14.),-t(l-14.),[('禁止驶入','圆')])
    else:          # 上高速：旧路上先看到绿牌，匝道口再一块
        d=-1 if q.e<0 else 1;nm=q.n+('前' if q.dir>0 else '后');l_=clash.ln[q.road];s0=l_.project(sh.Point(*q.P[-1]));tg=t(L1);f=lambda s:np.array(l_.interpolate(s).coords[0]);sg=1 if (f(min(s0+2,l_.length))-f(max(s0-2,0)))@tg>0 else -1;s1=s0+sg*26.
        if 3<s1<l_.length-3:
            c=f(s1);tt=(f(min(s1+1.5,l_.length))-f(max(s1-1.5,0)));tt/=np.hypot(*tt);nn=np.array([-tt[1],tt[0]]);nn*=np.sign(nn@(q.P[-1]-f(s0)));p=c+nn*(clash.wd[q.road]+1.2);X.freesign(sk,p,float(E_.rz(q.road,c)[0]),-tt*sg,[('入口'+nm,'方')])
        l=max(ls-16.,2.);X.freesign(sk,side(l,1.),zz(l),-t(l),[('高速起','方')])
def build():
    for q in E_.RAMPS:ribbon(q);structure(q);sides(q);joint(q)
    for nm in ZONES:terrain(nm)
    for nm in ZONES:roadside(nm)
    exsigns();ramp_signs()
