# 院子大门的木门扇：外框、一块一块的竖板、后面的斜撑、铁件。原点在铰链，x 往门缝，y 往上，z=街的那一边乘 yn
import numpy as np,math
def box(S,x0,x1,y0,y1,z0,z1,b,col,uo=(0,0),top=None,gr='y'):
    """磨圆边的木条。top(x)：上面跟着弧线。gr：木纹方向"""
    xs=np.linspace(x0,x1,max(2,int((x1-x0)/.2)+1)) if top else np.array([x0,x1]);n=len(xs);T=[top(x) if top else y1 for x in xs]
    bot=(lambda x:y0) if not callable(y0) else y0
    P=[(x,bot(x)) for x in xs]+[(x,t) for x,t in zip(xs[::-1],T[::-1])];P=np.array(P);N=len(P);c=P.mean(0)
    d=np.roll(P,-1,0)-P;d/=np.hypot(*d.T)[:,None];e=np.c_[d[:,1],-d[:,0]];m=e+np.roll(e,1,0);m/=(m*e).sum(1)[:,None];I=P-m*b
    def face(V,N_,C=1.):
        V=np.array(V);k=len(S['v']);S['v']+=V.tolist();S['n']+=[list(N_)]*len(V);u=V[:,[0,1]] if abs(N_[0])<.7 else V[:,[2,1]];u=u if abs(N_[1])<.7 else V[:,[0,2]];u=u[:,::-1] if gr=='y' else u;S['u']+=(u*np.array((1,-1))+uo).tolist();S['c']+=[[c_*C for c_ in col]]*len(V);return k
    def tri(k,i,j,l,N_):
        a,b_,c_=[np.array(S['v'][k+q]) for q in(i,j,l)];f=(i,j,l) if np.cross(b_-a,c_-a)@np.array(N_)>0 else (i,l,j);S['f']+=[k+q for q in f]
    for z,zi,s in((z0,z0+b,-1),(z1,z1-b,1)):
        k=face([(x,y,z) for x,y in I],(0,0,s));h=N//2
        for i in range(h-1):tri(k,i,i+1,N-1-i,(0,0,s));tri(k,i+1,N-2-i,N-1-i,(0,0,s))
        for i in range(N):
            j=(i+1)%N;nn=np.array((e[i][0]*.7,e[i][1]*.7,s*.7));k=face([(*I[i],z),(*I[j],z),(*P[j],zi),(*P[i],zi)],nn,1.06);tri(k,0,1,2,nn);tri(k,0,2,3,nn)
    for i in range(N):
        j=(i+1)%N;nn=(e[i][0],e[i][1],0);k=face([(*P[i],z0+b),(*P[j],z0+b),(*P[j],z1-b),(*P[i],z1-b)],nn,.9);tri(k,0,1,2,nn);tri(k,0,2,3,nn)
new=lambda:dict(v=[],n=[],u=[],c=[],f=[])
def leaf(W,H,yn,small=False,seed=1,handle=True):
    """W 门扇宽，H 门缝那边的高（不含离地 .07），yn=+1/-1 街在 z 的哪一边"""
    r=np.random.default_rng(seed);A,B,M=new(),new(),new();y0=.06;arc=lambda x:y0+H+.05*(math.sin(math.pi*x/W) if small else math.sin(math.pi/2*x/W))
    def bz(S,x0,x1,a,b,za,zb,*k,**q):za,zb=sorted((za*yn,zb*yn));box(S,x0,x1,a,b,za,zb,*k,**q)
    t=lambda a=.9,b=1.12:[r.uniform(a,b)*q for q in(1,r.uniform(.97,1.0),r.uniform(.93,1.))]
    fw,rw=.095,.10
    for x0,x1 in((.004,fw),(W-fw,W-.004)):bz(B,x0,x1,y0,None,.0,.044,.006,t(.98,1.1),(r.uniform(0,3),r.uniform(0,3)),top=arc)
    ins=(fw+.001,W-fw-.001);ya=arc
    bz(B,*ins,lambda x:ya(x)-rw,None,.002,.040,.006,t(.98,1.1),(r.uniform(0,3),1.),top=ya,gr='x')
    bz(B,*ins,y0,y0+.13,.002,.040,.006,t(.92,1.05),(r.uniform(0,3),2.),gr='x')
    mid=y0+H*.52 if H>.8 else None
    n=max(3,round((W-2*fw)/.135));w=(W-2*fw)/n
    for k in range(n):
        x=fw+k*w;q=r.uniform(.78,1.2);bz(A,x+.0005,x+w-.0005,y0+.02,None,.008,.030,.006,[q,q*r.uniform(.97,1.01),q*r.uniform(.92,1.)],(r.uniform(0,3),r.uniform(0,3)),top=lambda x_:arc(x_)-.03)
    for i_,n_ in enumerate(A['n']):          # 板与板拼紧，只有两边磨斜的浅凹线，颜色深一点
        if abs(n_[0])>.3 and abs(n_[2])>.3:A['c'][i_]=[v*.5 for v in A['c'][i_]]
    bz(A,fw-.02,W-fw+.02,y0+.03,y0+H-.05,.004,.010,.001,[.34,.32,.32])       # 板缝后面的薄板，不透光
    for y in(y0+.17,y0+H-.20):bz(B,.02,W-.02,y-.05,y+.05,-.030,.004,.006,t(),(r.uniform(0,3),0),gr='x')
    # 斜撑：从铰链底下往门缝上面
    L=math.hypot(W-.16,H-.52);an=math.atan2(H-.52,W-.16);T=new();bz(T,0,L,-.045,.045,-.026,.0,.006,t(),(0,1.5),gr='x');v=np.array(T['v']);c,s=math.cos(an),math.sin(an);R=np.array([[c,-s],[s,c]])
    k=len(B['v']);B['v']+=np.c_[v[:,:2]@R.T+np.array((.08,y0+.26)),v[:,2]].tolist();nn=np.array(T['n']);B['n']+=np.c_[nn[:,:2]@R.T,nn[:,2]].tolist();B['u']+=T['u'];B['c']+=T['c'];B['f']+=[k+q for q in T['f']]
    # 铁：长铰链、螺钉、门轴、门扣
    for y in(y0+.17,y0+H-.20):
        bz(M,-.012,W*.46,y-.019,y+.019,.0445,.051,.0025,[1,1,1]);bz(M,W*.46,W*.46+.03,y-.011,y+.011,.0445,.050,.0025,[1,1,1])
        bz(M,-.024,.012,y-.045,y+.045,-.006,.052,.004,[.9,.9,.9])
        for q in(.04,.05+W*.13,.05+W*.27,W*.43):bz(M,q-.009,q+.009,y-.009,y+.009,.050,.058,.0035,[1.35,1.35,1.35])
    if handle:
        y=y0+H*.62;bz(M,W-.075,W-.035,y-.055,y+.055,.0445,.050,.002,[1,1,1]);bz(M,W-.064,W-.046,y-.040,y-.022,.050,.080,.003,[1.2]*3);bz(M,W-.064,W-.046,y+.022,y+.040,.050,.080,.003,[1.2]*3);bz(M,W-.064,W-.046,y-.040,y+.040,.074,.088,.004,[1.25]*3)
    return dict(门_木=A,门_横木=B,门_铁=M)
