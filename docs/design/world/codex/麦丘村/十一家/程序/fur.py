# 毛和羽毛：照芝麻立绘的头发画法。身体先上深浅，再铺一片片尖尖的毛束，根部深、尖上浅
_L=lambda c:np.array(lin(c) if isinstance(c,str) else c,float)
def _mix(a,b,t):return a+(b-a)*t
def tone(b,dark,base,light,z0,z1,y=None):
    """从第 b 个点起按高低重新上色：下面暖暗、上面亮"""
    D,B,L_=_L(dark),_L(base),_L(light)
    for i in range(b,len(H.v)):
        t=float(np.clip((H.v[i][2]-z0)/max(z1-z0,1e-6),0,1));t=t*t*(3-2*t);c=_mix(D,B,t/.55) if t<.55 else _mix(B,L_,(t-.55)/.45*.8);H.c[i]=(*c,1.)
def fur(P,R,n,flow,L,W,dark,base,light,seed=1,lift=.010,skip=(),keep=None,blunt=0.,jit=.25,z0=None,z1=None,rows=0):
    """沿一段身体（跟 sm 同样的 P、R）铺毛。flow 毛往哪边顺，skip [(点,半径)] 不长毛的地方，blunt 1 是圆头的羽毛"""
    q=np.random.default_rng(seed);S,RR=smooth(P,R,6);S=np.array(S);RR=np.array(RR);seg=np.linalg.norm(np.diff(S,axis=0),axis=1);w_=seg*(RR[1:,0]+RR[:-1,0]);w_/=w_.sum();D,B,L_=_L(dark),_L(base),_L(light);zs=S[:,2];z0=zs.min()-.05 if z0 is None else z0;z1=zs.max()+.06 if z1 is None else z1
    out=[]
    cand=[(int(q.choice(len(seg),p=w_)),q.random(),q.uniform(0,2*pi)) for _ in range(n*3)];got=[]
    for i,t,a in cand:
        if len(out)>=n:break
        c=S[i]+(S[i+1]-S[i])*t;r=RR[i]+(RR[i+1]-RR[i])*t;ax=S[i+1]-S[i];ax/=np.linalg.norm(ax)+1e-9;up=np.array((0,0,1.)) if abs(ax[2])<.93 else np.array((0,1.,0));e1=np.cross(up,ax);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1)
        p=c+e1*r[0]*math.cos(a)+e2*r[1]*math.sin(a);nn=e1*math.cos(a)/max(r[0],1e-4)+e2*math.sin(a)/max(r[1],1e-4);nn/=np.linalg.norm(nn)
        if p[2]<.012 or any(np.linalg.norm(p-np.array(s_[0]))<s_[1] for s_ in skip) or (keep and not keep(p)):continue
        if any(np.linalg.norm(p-g)<W*.62 for g in got):continue
        got.append(p);f=np.array(flow(p) if callable(flow) else flow,float)+q.normal(0,jit,3);f-=nn*(f@nn)
        if np.linalg.norm(f)<.15:continue
        f/=np.linalg.norm(f);l=L*q.uniform(.75,1.2);w=W*q.uniform(.8,1.15)/2;k=float(np.clip((p[2]-z0)/(z1-z0),0,1));g=q.uniform(-.06,.06)
        def on(m): # 贴回身体表面：返回表面上的点和朝外的方向
            d=S[:-1]+(S[1:]-S[:-1])*np.clip(((m-S[:-1])*(S[1:]-S[:-1])).sum(1)/np.maximum((seg**2),1e-9),0,1)[:,None];j=int(np.argmin(np.linalg.norm(m-d,axis=1)));tt=np.linalg.norm(d[j]-S[j])/max(seg[j],1e-6);r_=np.maximum(RR[j]+(RR[j+1]-RR[j])*tt,.002);X=S[j+1]-S[j];X/=np.linalg.norm(X)+1e-9;U=np.array((0,0,1.)) if abs(X[2])<.93 else np.array((0,1.,0));a1=np.cross(U,X);a1/=np.linalg.norm(a1);a2=np.cross(X,a1);o=m-d[j];x_,y_=o@a1/r_[0],o@a2/r_[1];rho=math.hypot(x_,y_)+1e-9;nv=a1*x_/r_[0]+a2*y_/r_[1];nv/=np.linalg.norm(nv)+1e-9
            return d[j]+(a1*x_*r_[0]+a2*y_*r_[1])/rho+X*(o@X),nv
        prof=[(0,.50),(.30,1.),(.68,.66+.32*blunt),(1.,.03+.40*blunt)];P_=[];C_=[];m=p.copy();pt=0.;mn=nn;fd=f
        for (t_,ww),hh in zip(prof,(-.10,.75,1.,.55)):
            if t_>pt:
                m,mn=on(m+fd*l*(t_-pt)*.5);fd=fd-mn*(fd@mn);fd/=np.linalg.norm(fd)+1e-9;m,mn=on(m+fd*l*(t_-pt)*.5);fd=fd-mn*(fd@mn);fd/=np.linalg.norm(fd)+1e-9;pt=t_
            sd=np.cross(mn,fd);h_=mn*lift*hh;dn=mn*w*.30*ww;P_+=[m+h_-sd*w*ww-dn,m+h_+mn*w*.10*ww,m+h_+sd*w*ww-dn,m-mn*.006];cc=_mix(D,B,min(1,.12+k*.9+.45*t_));cc=_mix(cc,L_,max(0,t_-.2)*(.25+.75*k))*(1+g);C_+=[cc]*4
        out.append((P_,C_))
    for P_,C_ in out:
        b=len(H.v);F=[(4*j+a,4*j+(a+1)%4,4*j+4+(a+1)%4,4*j+4+a) for j in range(3) for a in range(4)]+[(3,2,1,0),(12,13,14,15)]
        H.add([V(x) for x in P_],F,(1,1,1),[(0,0,0)]*16,.6)
        for i,c in enumerate(C_):H.c[b+i]=(*np.clip(c,0,1),1.)
def smf(P,R,cols,n=20,f=None,**k):
    """圆身体加深浅，f 是 fur 的参数"""
    b=len(H.v);sm(P,R,cols[1],n);z=[p[2] for p in P];r=max(max(q) for q in R);tone(b,*cols,min(z)-r*.6,max(z)+r*.5)
    if f:fur(P,R,f.pop('n'),f.pop('flow'),f.pop('L'),f.pop('W'),*cols,**f)
def ell3(c,r,cols,n=18,tilt=0.):b=len(H.v);ell(c,r,cols[1],n,tilt=tilt);tone(b,*cols,c[2]-r[2],c[2]+r[2])
def eye3(c,rx,rz,nrm,iris=('4a2c22','8a4f2a','e0a04c'),lid='3a2826',sx=1,white=None):
    """动漫的眼睛：深色外圈、上暗下亮的虹膜、瞳孔、一大一小两点高光，上眼线压一道。nrm 朝外"""
    nv=np.array(nrm,float);nv/=np.linalg.norm(nv);u=np.cross((0,0,1.),nv);u/=np.linalg.norm(u);w=np.cross(nv,u);c=np.array(c,float);A,B_,C_=[_L(x) for x in iris];LD=_L(lid)
    def patch(ox,oz,a,b_,h,col,nr=7,na=28):
        P=[];C=[]
        for i in range(nr+1):
            for j in range(na):
                r=i/nr;t=2*pi*j/na;x,z=r*math.cos(t),r*math.sin(t);P.append(V(c+u*(ox+x*a)+w*(oz+z*b_)+nv*(h*(1-r*r)+h*.2)));C.append(col(x,z,r))
        F=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nr) for j in range(na)];b=len(H.v);H.add(P,F,(1,1,1),[(0,0,0)]*len(P),.6)
        for i,q in enumerate(C):H.c[b+i]=(*q,1.)
    def ir(x,z,r):
        if r>.84:return LD
        t=np.clip(.5-z*.75,0,1);k=_mix(A,B_,min(1,t*2)) if t<.5 else _mix(B_,C_,(t-.5)*2);return LD*1.1 if math.hypot(x,z*.9-.05)<.34 else k
    patch(0,0,rx,rz,rx*.42,ir,13,32);patch(-rx*.30,rz*.38,rx*.27,rz*.24,rx*.56,lambda *a:_L('ffffff'),2,14);patch(rx*.34,-rz*.42,rx*.13,rz*.11,rx*.50,lambda *a:_L('fff1d8'),2,10)
    T=np.linspace(.12*pi,.95*pi,9) if sx<0 else np.linspace(.05*pi,.88*pi,9);tube([V(c+u*rx*1.10*math.cos(t)+w*rz*1.06*math.sin(t)+nv*rx*.14) for t in T],[rx*(.05+.17*math.sin((i+.5)/9*pi)) for i in range(9)],tuple(LD),.6,6)
