"""木桥、梯子、枝上的路:真的木板、弯的木梁、分叉的柱子、藤编的扶手、花灯。
用法: qiao5.py <精细 0近 1中 2远> <输出.npz>  做全部 40 座木桥和两根大枝旁边的侧路  路的位置和每一级的高度照 位置.json 的 走法.段,不改"""
import json,sys,numpy as np
from scipy.spatial import cKDTree
D=json.load(open('/mnt/project-files/story/精灵古树_树形/第十四次_定稿/位置.json'));LOD=int(sys.argv[1]);O=np.zeros(3);RAD=1e9;g=np.random.default_rng(3);UP=np.array([0,0,1.])
un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
B={k:[] for k in('ElderBough','ElderPlank','ElderNearLeaf','ElderGlow','ElderVine')}
def tube(key,q,r,m,col,moss=0.,flat=1.):
    q=np.asarray(q,float);r=np.broadcast_to(np.asarray(r,float),(len(q),)).copy();T=un(np.gradient(q,axis=0));a=np.cross(T[0],[.31,.22,.92]);a=un(a);A=[]
    for t in T:a=un(a-t*(a@t));A.append(a)
    A=np.array(A);C=np.cross(T,A);p=np.linspace(0,2*np.pi,m+1);e=np.cos(p)[None,:,None]*A[:,None]+np.sin(p)[None,:,None]*C[:,None];kn=1+(.08*np.sin(3*p+np.arange(len(q))[:,None]*.7) if m>6 else 0*p[None]);X=q[:,None]+e*(r[:,None]*kn)[...,None];X[:,-1]=X[:,0]
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];uv=np.stack(np.broadcast_arrays(p[None]/6.2832+g.random(),u[:,None]/(4*np.pi*max(r.max(),.02))+g.random()),-1);al=np.clip(e[...,2]*.9,0,1)*moss
    if key=='ElderVine' and LOD==2:return
    if LOD:
        ri=np.unique(np.linspace(0,len(q)-1,max(int(np.ceil((len(q)-1)/(3 if LOD==1 else 8))),1)+1).round().astype(int));ci=np.unique(np.linspace(0,m,(5 if m>7 else 4 if m>5 else 3) if LOD==1 else 3).round().astype(int));ix=np.ix_(ri,ci);X,e,uv,al=X[ix],e[ix],uv[ix],al[ix];q=q[ri];m=len(ci)-1;T=T[ri]
    I=np.arange(len(q)*(m+1)).reshape(len(q),-1);f=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]);v=X.reshape(-1,3);n=e.reshape(-1,3);nc=len(v)
    # 两头封口
    caps=[]
    for k,s in((0,-1),(len(q)-1,1)) if not LOD else ():caps.append((np.vstack([q[k],X[k]]),np.tile(T[k]*s,(m+2,1)),np.array([[0,j+1,j+2] for j in range(m)])))
    V=[v];N=[n];F=[f];o=nc
    for cv,cn,cf in caps:V.append(cv);N.append(cn);F.append(cf+o);o+=len(cv)
    V=np.vstack(V);k=len(V)-nc;cc=np.tile(np.asarray(col,float),(len(V),1));cc[nc:]*=1.2;B[key].append((V,np.vstack(N),np.vstack(F),cc,np.r_[al.ravel(),np.zeros(k)],np.vstack([uv.reshape(-1,2),np.zeros((k,2))]),CUR))
def leaf(q,al,nn,sz):
    if LOD==2:return
    x=np.array([0,.12,.32,.62,1.]);wd=np.array([.05,.33,.41,.24,0]);w=np.cross(al,nn);M=len(q);V=[];N=[];C=[];ti=g.random(M);
    if LOD==1:x=x[[0,2,4]];wd=wd[[0,2,4]]
    sz=np.asarray(sz)[:,None]
    for a,b in zip(x,wd):
        for s in(-1,0,1):V.append(q+al*sz*(a+.25)+w*sz*b*s+nn*sz*(.12*abs(s)*b-.2*a*a));N.append(un(nn-w*s*.35));C.append(np.column_stack([np.full(M,.5+.5*s),np.full(M,max(a,.01)),ti,np.ones(M)]))
    f=[[3*k+j+a,3*k+j+b,3*k+j+c] for k in range(len(x)-1) for j in(0,1) for a,b,c in((0,1,4),(0,4,3))];V=np.stack(V,1);nv=V.shape[1];C=np.stack(C,1).reshape(-1,4)
    B['ElderNearLeaf'].append((V.reshape(-1,3),np.stack(N,1).reshape(-1,3),(np.arange(M)[:,None,None]*nv+np.array(f)).reshape(-1,3),C[:,:3]*255.,C[:,3],None,CUR))
def plank(c,t,s,hw,d,th,col):
    """一块板:c 中心(面上) t 走的方向 s 横的方向;边削圆,两头长短不一"""
    e0,e1=hw+g.uniform(-.05,.09),hw+g.uniform(-.05,.09);n=UP;xs=np.array([-e0,0,e1]);sk=g.normal(0,.02);b=min(.022,d*.2)
    pr=np.array([[-d/2,-th],[-d/2,-b],[-d/2+b,0],[d/2-b,0],[d/2,-b],[d/2,-th]]);wob=g.normal(0,.007,(3,6));wob[:,:2]*=1;wob[:,2:4]=0
    X=c+s*xs[:,None,None]+t*(pr[None,:,:1]+wob[...,None]+sk*xs[:,None,None])+n*pr[None,:,1:];V=[];N=[];F=[];U=[];o=0;r0=g.random(2)
    if LOD:
        X=X[[0,2]][:,[0,2,3,5]] if LOD==1 else X[[0,2]][:,[2,3]];pr=pr[[0,2,3,5]] if LOD==1 else pr[[2,3]];xs=xs[[0,2]]
    np_=len(pr);nx=len(xs)
    for k in range(np_ if LOD<2 else 1):
        k2=(k+1)%np_;q=np.stack([X[:,k],X[:,k2]],1).reshape(-1,3);e=pr[k2]-pr[k];nn=un(t*(-e[1])+n*e[0]);nn=nn if k!=5 else -UP;V.append(q);N.append(np.tile(nn,(2*nx,1)));u=np.stack([np.repeat(xs,2),np.tile([pr[k,0]-(pr[k,1]),pr[k2,0]-pr[k2,1]],nx)],1);U.append(u);F+=[[o+2*i+a for a in tr] for i in range(nx-1) for tr in((0,1,3),(0,3,2))];o+=2*nx
    for i,sg in((0,-1),(2,1)) if not LOD else ():V.append(X[i]);N.append(np.tile(s*sg,(6,1)));U.append(np.column_stack([np.full(6,9.),pr[:,0]]));F+=[[o,o+a,o+a+1] for a in range(1,5)];o+=6
    V=np.vstack(V);U=np.vstack(U);edge=np.clip((np.abs((V-c)@s)/hw-.55)/.45,0,1);U=np.column_stack([U[:,0]+r0[0]*7,U[:,1]/d+.5+np.floor(r0[1]*50)]);B['ElderPlank'].append((V,np.vstack(N),np.array(F),np.tile(col,(len(V),1)),edge,U,CUR))
LM=[]
for nm,a,b in(('B2',.50,.86),('G10',.52,.94)):
    p_=np.array(next(w['点'] for w in D['木头'] if w['名']==nm),float);k=np.linspace(a,b,60)*(len(p_)-1);p_=np.stack([np.interp(k,np.arange(len(p_)),p_[:,j]) for j in range(4)],1);LM.append((p_[:,:3],p_[:,3]))
W=[]
for y in D['走法']:
    m=np.array(y['中线'])
    if y['类'] not in('木桥','侧路','门前','枝路','接头','门阶','家路','主路'):continue
    if y['类']=='侧路' and not any(np.min(np.linalg.norm(m[::4,None,1:]-A_[None],axis=2)-R_[None])<30 for A_,R_ in LM):y=dict(y,类='旁')
    W.append((y,m))
AP=[];AW=[]
for i,(y,m) in enumerate(W):t=np.arange(0,m[-1,0]+.2,.2);AP.append(np.column_stack([np.interp(t,m[:,0],m[:,k]) for k in(1,2,3)]));AW.append(np.column_stack([np.full(len(t),i),np.full(len(t),y['宽']/2)]))
AP=np.vstack(AP);AW=np.vstack(AW);KA=cKDTree(AP)
def other(p,i,extra=.12):
    j=[a for a in KA.query_ball_point(p,2.2) if AW[a,0]!=i and abs(AP[a,2]-p[2])<.75 and np.hypot(*(AP[a,:2]-p[:2]))<AW[a,1]+extra];return bool(j)
P0=np.array([[196,150,98.],[214,170,114.],[178,133,88.],[205,158,102.],[188,146,104.]]);BK=np.array([158,120,82.]);used=[]
for i,(y,m) in enumerate(W):
    if y['类'] not in('木桥','侧路'):continue
    CUR=i;L=m[-1,0];hw=y['宽']/2;f=lambda t:np.array([np.interp(t,m[:,0],m[:,k]) for k in(1,2,3)])
    def dr(t):
        a=f(min(t+.35,L))-f(max(t-.35,0));a[2]=0;a=un(a);return a,np.array([-a[1],a[0],0])
    if np.linalg.norm(f(L/2)-O)>RAD*1.6 and L<40:continue
    # 板
    for s0,s1,z0,z1,n in y['段']:
        if s1-s0<.05:continue
        if n:
            for a in range(int(n)):
                d=(s1-s0)/n;t=s0+(a+.5)*d;c=f(t);c[2]=z0+(z1-z0)*(a+1)/n if z1>z0 else z0+(z1-z0)*a/n
                if z1<z0:c[2]=z0+(z1-z0)*(a+1)/n
                if np.linalg.norm(c-O)>RAD:continue
                T,S=dr(t);plank(c,T,S,hw,d+.05,.085,P0[g.integers(5)]*g.uniform(.92,1.06));plank(c-UP*.09,T,S,hw-.12,.09,.12,P0[2]*.62)
        else:
            t=s0
            while t<s1-.03:
                d=min(g.uniform(.19,.36),s1-t);d=s1-t if s1-t-d<.12 else d;c=f(t+d/2);c[2]=z0+(z1-z0)*(t+d/2-s0)/(s1-s0)+g.normal(0,.003)
                if np.linalg.norm(c-O)<RAD and not (y['类']!='木桥' and other(c,i,-.25) and any(a<i for a in [])):T,S=dr(t+d/2);plank(c,T,S,hw,d-.016,.06,P0[g.integers(5)]*g.uniform(.9,1.08))
                t+=d
    # 平滑的高低,给木梁和扶手用
    ts=np.arange(0,L+.01,.3);z=np.array([f(t)[2] for t in ts]);k=np.ones(9)/9;zs=np.convolve(np.pad(z,4,mode='edge'),k,'valid');lo=np.array([zs[max(a-3,0):a+4].min() for a in range(len(ts))]);lo=np.convolve(np.pad(np.minimum(lo,zs),4,mode='edge'),k,'valid')
    Q=np.array([[*f(t)[:2],a] for t,a in zip(ts,zs)]);DS=[dr(t) for t in ts];S=np.array([a[1] for a in DS]);inn=np.linalg.norm(Q-O,axis=1)<RAD
    if inn.sum()<4 or L<2:continue
    a0,a1=np.flatnonzero(inn)[[0,-1]]
    for sg in(-1,1):
        ph=g.uniform(0,7);q=Q[a0:a1+1]+S[a0:a1+1]*(sg*hw*.66+.035*np.sin(ts[a0:a1+1]*.9+ph))[:,None];q[:,2]=lo[a0:a1+1]-.25+.02*np.sin(ts[a0:a1+1]*1.3+ph);ev=np.unique(np.r_[np.arange(0,len(q),2),len(q)-1]);tube('ElderBough',q[ev],(.10+.02*np.sin(ts[a0:a1+1]*.35+ph))[ev],7,BK*.85,.35)
    # 横木、柱子
    t=.5+g.uniform(0,.3);post={-1:[],1:[]};nb=0
    while t<L-.2:
        j=int(round(t/.3));c=Q[j]
        if inn[j]:
            Sd=S[j];x=np.linspace(-hw-.24,hw+.24,3);tube('ElderBough',np.array([c[0],c[1],lo[j]-.12])+Sd*x[:,None],.055,7,BK*.8,.2)
            for sg in(-1,1):
                b=c+Sd*sg*(hw+.13)
                if other(b,i) or other(b-Sd*sg*.15,i):post[sg].append(None);continue
                h=1.08+g.normal(0,.03);u=np.linspace(0,1,5);T=DS[j][0];ln=g.normal(0,.04);q=np.array([b[0],b[1],lo[j]-.26])+UP*(u*(h-.04+zs[j]-lo[j]+.26))[:,None]+Sd*sg*(.05*u+.035*np.sin(u*3.1))[:,None]+T*(ln*u+.02*np.sin(u*5+t))[:,None]
                tube('ElderBough',q,.047-.013*u,6,BK*g.uniform(.9,1.08),.5);tp=q[-1]
                for s2 in(-1,1):v=np.linspace(0,1,3);tube('ElderBough',tp-UP*.05+T*(s2*(.02+.075*v**.7))[:,None]+UP*(v*.17)[:,None],.024-.013*v,5,BK)
                post[sg].append((j,tp+UP*.03))
                nb+=1
                if sg==(1 if int(t/9)%2 else -1) and int(t/9)!=int((t-1.6)/9): # 花灯:一根弯枝挂一朵发光的花
                    v=np.linspace(0,1,14);an=v*2.5;q=tp+UP*(1.02*np.minimum(v*1.45,1)+.0-.22*np.clip(v-.7,0,1)**1.0)[:,None]-Sd*sg*(.42*np.clip(v-.35,0,1)**1.5*1.9)[:,None];tube('ElderBough',q,.026-.016*v,6,BK);e=q[-1];tube('ElderVine',np.array([e,e-UP*.1,e-UP*.2]),.006,4,[112,132,62.]);z_=np.array([0,.05,.12,.2,.245]);r_=np.array([.015,.07,.092,.10,.135]);p=np.linspace(0,2*np.pi,21);X=(e-UP*.2)+np.stack([np.cos(p)[None]*r_[:,None]*(1+.16*np.cos(5*p)*(z_[:,None]/.245)**2),np.sin(p)[None]*r_[:,None]*(1+.16*np.cos(5*p)*(z_[:,None]/.245)**2),-z_[:,None]-.03*np.cos(5*p)*(z_[:,None]/.245)**3],-1);I=np.arange(105).reshape(5,21);F=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]);cw=np.linspace(0,1,5)[:,None,None]*[[[25,-25,-95.]]]+np.array([228,232,190.]);B['ElderGlow'].append((X.reshape(-1,3),un(X-(e-UP*.32)).reshape(-1,3),F,np.broadcast_to(cw,X.shape).reshape(-1,3),np.ones(105),None,CUR))
        else:
            for sg in(-1,1):post[sg].append(None)
        t+=g.uniform(1.35,1.75)
    # 扶手:两股活藤拧在一起;下面两条细藤一上一下地编
    for sg in(-1,1):
        run=[];runs=[]
        for a in post[sg]+[None]:
            if a is None:
                if len(run)>1:runs.append(run)
                run=[]
            else:run.append(a)
        for run in runs:
            K=np.array([a[1] for a in run]);J=[a[0] for a in run];pt=[];h1=[];h2=[]
            for a in range(len(K)-1):
                n=6;v=np.linspace(0,1,n,endpoint=False);js=np.linspace(J[a],J[a+1],n,endpoint=False);base=np.stack([np.interp(js,np.arange(len(Q)),Q[:,k]) for k in range(3)],1);sd=np.stack([np.interp(js,np.arange(len(Q)),S[:,k]) for k in range(3)],1)*sg;top=K[a]*(1-v)[:,None]+K[a+1]*v[:,None]-UP*(.24*v*(1-v))[:,None];pt.append(top);out=base+sd*(hw+.16);w=np.sin(np.pi*v);s_=1 if a%2 else -1;h1.append(out+UP*(.55+s_*.27*w)[:,None]);h2.append(out+UP*(.55-s_*.27*w)[:,None])
            pt=np.vstack(pt+[K[-1:]]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pt,axis=0),axis=1))];h1=np.vstack(h1);h2=np.vstack(h2);sd=un(np.cross(np.gradient(pt,axis=0),UP))
            for ph,r in((0,.034),(np.pi,.027)):an=u*3.4+ph;tube('ElderBough',pt+sd*(.026*np.cos(an))[:,None]+UP*(.026*np.sin(an))[:,None],r,6,np.array([150,128,78.]),.75)
            for h in(h1,h2):
                if len(h)>3:tube('ElderVine',h,.013,3,[104,112,58.])
            # 叶子一小段一小段地长,不是每处都有
            A=[]
            x=g.uniform(0,2)
            while x<u[-1]:
                ln=g.uniform(.5,1.6)
                for xx in np.arange(x,min(x+ln,u[-1]),.07):A.append(np.array([np.interp(xx,u,pt[:,k]) for k in range(3)]))
                x+=ln+g.uniform(1.2,4.5)
            if A:
                A=np.array(A);M=len(A);n=un(g.normal(0,1,(M,3))*[1,1,.5]+UP*.7);al=un(g.normal(0,1,(M,3))*[1,1,.4]-UP*.25);n=un(n-al*(n*al).sum(1)[:,None]);leaf(A,al,n,g.uniform(.07,.14,M))
# 按每条路、每 50 米分开
out={};tot=0
KP={}
for key,L in B.items():
    if not L:continue
    for a in L:
        v,n,f=a[0],a[1],a[2].copy();fl=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*n[f].mean(1)).sum(1)<0;f[fl]=f[fl][:,::-1];pc=a[6];mm=W[pc][1];t=mm[np.linalg.norm(mm[:,1:]-v.mean(0),axis=1).argmin(),0];KP.setdefault((pc,int(t//50),key),[]).append((v,n,f,a[3],a[4],a[5]))
nm=[]
for (pc,b,key),L in KP.items():
    o=np.r_[0,np.cumsum([len(a[0]) for a in L])[:-1]];K=f'{LOD}_{pc}.{b}_{key}_';F=np.vstack([a[2]+c for a,c in zip(L,o)]);tot+=len(F);out.update({K+'v':np.vstack([a[0] for a in L]).astype('f4'),K+'n':np.vstack([a[1] for a in L]).astype('f4'),K+'f':F.astype('i4'),K+'c':np.column_stack([np.vstack([a[3] for a in L])/255.,np.concatenate([a[4] for a in L])]).astype('f4')})
    if L[0][5] is not None:out[K+'u']=np.vstack([a[5] for a in L]).astype('f4')
print('精细',LOD,'三角',tot,'条',len({k[0] for k in KP}),'长',round(sum(W[k][1][-1,0] for k in {k[0] for k in KP})))
bm=np.isin(AW[:,0],[k[0] for k in KP]);np.savez_compressed(sys.argv[2],路=AP[bm],宽=AW[bm,1],条=np.array([[k,W[k][1][-1,0]] for k in sorted({k[0] for k in KP})]),**out)
