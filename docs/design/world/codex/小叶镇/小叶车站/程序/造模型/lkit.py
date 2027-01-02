# 小叶镇车站用的零件：在 parts.py 上加铁栏杆、红瓦、玻璃拱顶、木雨棚
import sys;sys.path.insert(0,'/tmp/t/kitst');import json,math
S0=open('/tmp/t/stmesh.py').read().split("exec(compile(S,'sakura','exec'))")[0].replace("['x','/tmp/g','/tmp/t']","['x','/tmp/g','/tmp/t']").replace("col('#ddd3c4')","col('#dcd3c0')").replace("col('#cdc3b4')","col('#d2bfa2')").replace("parts.col('#b5835c'),parts.col('#cc9a6a')","parts.col('#b98a5e'),parts.col('#cf9f6c')")
exec(compile(S0,'pre','exec'))
parts.IRON=parts.col('#5f9078')
from parts import *
from parts import _slat,_curve
for n in dir(parts):
    f=getattr(parts,n)
    if callable(f) and getattr(f,'__defaults__',None):f.__defaults__=tuple(parts.IRON if isinstance(d,np.ndarray) and d.shape==(3,) and np.allclose(d,parts.col('#47685f')) else d for d in f.__defaults__)
IR=col('#5f9078');IR2=col('#527e69');CREAM=col('#f9eed8');CORAL=col('#e0a48a');TILE=col('#d2705a');WHITE=col('#fbf6ea');LGLASS=col('#cfe4e6')
M={}
def mesh(n,shade='trim'):return M.setdefault(n,Mesh(n,shade))
UP=np.array([0,1.,0])
def leafpair(m,p,d,s=.11,c=IR2):              # 栏杆中间一对小铁叶
    d=np.asarray(d,float);n=np.cross(d,UP)
    for e in(-1,1):
        q=[(0,0),(.35,.42),(.75,.62),(1.15,.78),(.95,.35),(.55,.02)]
        for o in(-1,1):
            P=[p+d*e*a*s+UP*b*s+n*o*.006 for a,b in q]
            for i in range(1,5):m.tri([P[0],P[i],P[i+1]],n*o,c,np.zeros((3,2)),0.)
def irail(m,path,h=1.10,bay=1.9,gap=.125,first=True,last=True,leaf=True,foot=True):
    P=[np.asarray(p,float) for p in path]
    for s,(a,b) in enumerate(zip(P[:-1],P[1:])):
        fl=(b-a)*[1,0,1];L=np.linalg.norm(fl);n=max(1,round(L/bay));d=fl/L;side_=np.cross(d,UP)
        for i in range(n+1):
            if (i==n and s<len(P)-2) or (i==0 and s==0 and not first) or (i==n and s==len(P)-2 and not last):continue
            p=a+(b-a)*i/n
            if foot:m.lathe([(0,0),(.06,0),(.06,.03),(.04,.05),(.03,.10)],p,IR2,0.,12)
            m.tube([p,p+UP*(h+.0)],.027,vary(IR,.02),0.,10,False);m.lathe([(.027,h),(.034,h+.03),(.03,h+.06),(.018,h+.075),(.036,h+.10),(.038,h+.125),(.024,h+.15),(0,h+.156)],p,IR,0.,12)
        for i in range(n):
            p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n;u=unit(q-p);e=u*.03
            m.beam(p+e+UP*(h-.01),q-e+UP*(h-.01),.066,.042,vary(RAIL,.03),1.05,.014)
            m.beam(p+e+UP*(h-.045),q-e+UP*(h-.045),.040,.016,IR,0.,.003);m.beam(p+e+UP*(h-.235),q-e+UP*(h-.235),.022,.022,IR,0.,.003);m.beam(p+e+UP*.10,q-e+UP*.10,.028,.028,IR,0.,.004)
            run=np.linalg.norm((q-p)*[1,0,1]);k=max(2,round(run/gap))
            for j in range(1,k):o=p+(q-p)*j/k;m.box((.016,h-.335,.016),o+UP*(.10+(h-.335)/2),IR,0.,.002,(d,UP,side_),1,('-y','+y'))
            if leaf:leafpair(m,(p+q)/2+UP*(h-.205),d,.105);[leafpair(m,p+(q-p)*t+UP*(h-.205),d,.07) for t in(.25,.75)]
TMODE='full'
def tiles(m,a,b,up,L,c=TILE,w=.24,e=.27,n=None):    # 一面瓦：a->b 是檐口，up 是往屋脊的单位方向，L 是坡长
    a,b,up=[np.asarray(v,float) for v in(a,b,up)];ln=np.linalg.norm(b-a);d=(b-a)/ln;N=unit(np.cross(d,up));N=N if N[1]>0 else -N
    m.quad([a,b,b+up*L,a+up*L],c*.62,0.,N)
    nc=round(ln/w);w=ln/nc;nr=math.ceil(L/e)
    if TMODE=='far':return
    I,J=np.meshgrid(np.arange(-1,nc),np.arange(nr));I,J=I.ravel(),J.ravel();o=I*w+(J%2)*w/2+(0)
    s0=J*e-.02;s1=np.minimum(s0+e*1.25,L)
    X=[(0,.07),(.10,.022),(.5,-.0),(.90,.022),(1,.07)]
    lo=[(np.clip(o+q*w*.97+.004,0,ln),s0+t) for q,t in X];hi=[(np.clip(o+w*.97+.004,0,ln),s1),(np.clip(o+.004,0,ln),s1)]
    lift=lambda s:.052-(s-s0)/(e*1.25)*.034
    P=[a+d*u[:,None]+up*s[:,None]+N*lift(s)[:,None] for u,s in lo+hi];B=[a+d*u[:,None]+up*s[:,None]+N*(lift(s)-.026)[:,None] for u,s in lo]
    keep=(hi[0][0]-hi[1][0])>.02;k=1+rng.normal(0,.045,len(I));t=rng.random(len(I));k*=np.where(t<.07,.88,np.where(t>.94,1.08,1.));hue=rng.normal(0,.018,len(I));C=np.clip(c[None]*np.stack([k*(1+hue*.4),k*(1+hue),k*(1+hue*.6)],1),0,1)
    def add(p,q,r,cc,nn):
        v=np.stack([p,q,r],1)[keep].reshape(-1,3);m.tri(v,nn if np.ndim(nn)==1 else np.repeat(nn[keep],3,0),np.repeat(cc[keep],3,0),np.zeros((len(v),2)),.35)
    if TMODE=='game':          # 给游戏：每片瓦十个三角形，瓦缝和层次还在
        for i,j in((1,3),(3,4),(4,5),(5,6)):add(P[0],P[i],P[j],C,N)      # 圆头，跟设计图一样
        for i,j,q in((0,1,-.25),(1,3,0.),(3,4,.25)):f=unit(-up+N*.3+d*q);add(P[i],P[j],B[j],C*.80,f);add(P[i],B[j],B[i],C*.80,f)
        return
    for i in range(1,6):add(P[0],P[i],P[i+1],C,N)
    for i in range(4):f=unit(-up*1.+N*.3+d*(X[i][0]-.4)*.6);add(P[i],P[i+1],B[i+1],C*.80,f);add(P[i],B[i+1],B[i],C*.80,f)
def ridge(m,a,b,c=TILE*.97):
    a,b=np.asarray(a,float),np.asarray(b,float);L=np.linalg.norm(b-a);n=round(L/.38);d=(b-a)/L;q=np.cross(d,UP);A=np.linspace(-.15,PI+.15,9)
    for i in range(n):
        p0,p1=a+d*(L*i/n),a+d*(L*(i+1)/n+.04);k=vary(c,.05);N=[q*math.cos(t)+UP*math.sin(t) for t in A];m.strip([[p0+v*.125 for v in N],[p1+v*.108 for v in N]],k,.35,[N,N])
        m.strip([[p0+v*.10 for v in N],[p0+v*.125 for v in N]],k*.8,.35,[np.tile(-d,(9,1))]*2)
def gvault(m,g,x0,x1,z0,z1,eave,rise,along='x',step=1.6,nz=6,rim=True,seg=.6):   # 玻璃拱顶，绿铁肋
    put=(lambda x,z,h:np.array([x,eave(x)+h,z])) if along=='x' else (lambda x,z,h:np.array([z,eave(x)+h,x]))
    z,h,t=arch(z0,z1,rise,18);vec=(lambda a,b:np.array([0,b,a])) if along=='x' else (lambda a,b:np.array([a,b,0]))
    N=np.array([vec(math.sin(k),math.cos(k)) for k in t]);ax=np.array([1.,0,0]) if along=='x' else np.array([0,0,1.])
    n=max(1,round((x1-x0)/step));xs=np.linspace(x0,x1,n+1);line=lambda x,o=0.:np.array([put(x,z[i],h[i])+N[i]*o for i in range(19)])
    for a,b in zip(xs,xs[1:]):
        for p,q in zip(np.linspace(a,b,3),np.linspace(a,b,3)[1:]):g.strip([line(p,.02),line(q,.02)],LGLASS,0.,[N,N])
    for i,x in enumerate(xs):
        w,o1,o2=(.045,.055,-.10) if i in(0,n) else (.028,.05,-.06)
        for s in(-1,1):m.strip([line(x,o1)+ax*s*w,line(x,o2)+ax*s*w],IR,0.,[np.tile(s*ax,(19,1))]*2)
        m.strip([line(x,o1)-ax*w,line(x,o1)+ax*w],IR*1.05,0.,[N,N]);m.strip([line(x,o2)-ax*w,line(x,o2)+ax*w],IR*.95,0.,[-N,-N])
    for a,b in zip(xs,xs[1:]):          # 两根大肋中间的细窗条
        for f in np.linspace(0,1,max(2,round((b-a)/.62))+1)[1:-1]:
            x=a+(b-a)*f;m.strip([line(x,.045)-ax*.011,line(x,.045)+ax*.011],IR,0.,[N,N]);m.strip([line(x,-.012)-ax*.011,line(x,-.012)+ax*.011],IR*.95,0.,[-N,-N]);[m.strip([line(x,.045)+ax*q*.011,line(x,-.012)+ax*q*.011],IR,0.,[np.tile(q*ax,(19,1))]*2) for q in(-1,1)]
    for j in np.linspace(0,18,nz+1).round().astype(int):
        r=.045 if j in(0,18) else .035 if j==9 else .018
        for a,b in zip(xs,xs[1:]):m.tube([put(a,z[j],h[j])+N[j]*.03,put(b,z[j],h[j])+N[j]*.03],r,IR,0.,8,False)
    if rim:
        for j,s in((0,-1),(18,1)):
            for a,b in zip(xs,xs[1:]):A=np.linspace(0,PI,7);nn=[vec(math.cos(q),-math.sin(q)) for q in A];m.strip([[put(x,z[j]+s*.09,-.02)+k*.075 for k in nn] for x in(a,b)],IR2,0.,[nn,nn]);m.strip([[put(x,z[j]+s*.09,-.02)+k*.062 for k in nn] for x in(a,b)],IR2*.8,0.,[[-k for k in nn]]*2)
def fan(m,g,at,z0,z1,h,rise,o,ax='x',glass=True):    # 拱顶两头的玻璃扇面
    V=lambda a,b,q=0.:np.array([at+o*q,h+b,a] if ax=='x' else [a,h+b,at+o*q]);z,y,_=arch(z0,z1,rise,18);n3=(o,0,0) if ax=='x' else (0,0,o);c=(z0+z1)/2
    for i in range(18):g.quad([V(z[i],0),V(z[i+1],0),V(z[i+1],y[i+1]),V(z[i],y[i])],LGLASS,0.,n3)
    m.tube([V(z0,0),V(z1,0)],.05,IR,0.,8);m.tube([V(a,b) for a,b in zip(z,y)],.05,IR,0.,8,False)
    for f in(.45,):m.tube([V(c+(a-c)*f,b*f*1.15) for a,b in zip(z,y)],.028,IR,0.,6,False)
    for k in(2,5,9,13,16):m.tube([V(c,0),V(z[k],y[k])],.024,IR,0.,6,False)
def column(m,foot,top,r=.095,st=STONE):
    x,y,z=foot;m.box((.38,.30,.38),(x,y+.12,z),vary(st,.03),.2,.03,None,0,('-y',))
    m.lathe([(r*1.7,.27),(r*1.75,.33),(r*1.35,.37),(r*1.30,.62),(r*1.42,.66),(r*1.1,.70),(r,.74)],foot,IR,0.,16);m.tube([(x,y+.7,z),(x,top-.30,z)],[r,r*.88],vary(IR,.02),0.,16,False)
    m.lathe([(r*.88,top-y-.34),(r*1.2,top-y-.31),(r*.95,top-y-.27),(r*1.05,top-y-.18),(r*1.6,top-y-.06),(r*1.7,top-y)],foot,IR,0.,16)
def curl(m,X,z,h,s,L=.85,D=.75,w=.045):          # 柱头往外长的弯铁，像一片卷叶（Y-Z 平面）
    cast(m,X,[(z+s*.09,h-D),(z+s*.16,h-D*.55),(z+s*L*.52,h-D*.18),(z+s*L,h-.04)],w,[.05,.042,.036,.034],IR)
    cast(m,X,[(z+s*.12,h-.10),(z+s*.26,h-.12),(z+s*.36,h-.22),(z+s*.31,h-.32),(z+s*.22,h-.29),(z+s*.235,h-.225)],w*.7,[.03,.028,.024,.022,.02,.016],IR)
def curlx(m,x,z,h,s,L=.85,D=.75,w=.045):         # 同一个，顺着月台
    q=Mesh('q');curl(q,z,0,h,s,L,D,w)
    for v,n,c,uv,k in zip(q.v,q.n,q.c,q.uv,q.kd):
        f=lambda a:np.stack([a[:,2],a[:,1],a[:,0]],1);r=len(v)//3;i=np.arange(len(v)).reshape(-1,3)[:,::-1].ravel();m.v.append((f(v)+[x,0,0])[i]);m.n.append(f(n)[i]);m.c.append(c[i]);m.uv.append(uv[i]);m.kd.append(k[i])
def gcanopy(tag,xs,zc,half,base,over=.95,eh=3.12,pitch=.45,light=.62):   # 两排柱子、红瓦、屋脊一条玻璃、边上一圈木板
    m,g,t=mesh(tag),mesh(tag+'_clear','clear'),mesh(tag+'_tiles')
    X0,X1=xs[0]-1.1,xs[-1]+1.1;W=half+over;rh=W*pitch;y0=base+eh;yr=lambda q:y0+(W-abs(q))*pitch
    for x in xs:
        for s in(-1,1):
            z=zc+s*half;top=yr(half)-.16;column(m,(x,base,z),top);curl(m,x,z,top,s,.88,.62);curl(m,x,z,top,-s,.9,.7)
            for e in(-1,1):
                if (x==xs[0] and e<0) or (x==xs[-1] and e>0):continue
                curlx(m,x,z,top,e,.95,.72)
        m.beam((x,yr(half)-.10,zc-half-.1),(x,yr(half)-.10,zc+half+.1),.075,.14,IR,0.,.008)
        for s in(-1,1):m.beam((x,y0+.02,zc+s*(W-.05)),(x,yr(0)-.02,zc),.07,.13,IR,0.,.008)
        m.tube([(x,yr(half)-.08,zc),(x,yr(0)-.05,zc)],.028,IR,0.,8)
    for s in(-1,1):m.beam((X0+.05,yr(half)-.03,zc+s*half),(X1-.05,yr(half)-.03,zc+s*half),.08,.15,IR,0.,.008)
    for q in(-(W-.12),-W*.42,W*.42,W-.12):m.beam((X0+.05,yr(q)-.055,zc+q),(X1-.05,yr(q)-.055,zc+q),.055,.09,vary(POST),1.,.008)
    k=math.hypot(1,pitch)
    for s in(-1,1):
        P=lambda x,q,o=0.:np.array([x,yr(q)+o,zc+s*q]);n=np.array([0,1,s*pitch])/k
        uv=lambda x,q:(x,q*k)
        for a,b in zip(np.linspace(X0,X1,round((X1-X0)/2.8)+1)[:-1],np.linspace(X0,X1,round((X1-X0)/2.8)+1)[1:]):m.quad([P(a,W),P(b,W),P(b,light),P(a,light)],vary(BOARD,.02),1.3+.125,-n,uv=np.array([(a,W*k),(b,W*k),(b,light*k),(a,light*k)]))
        for x in(X0,X1):m.quad([P(x,W),P(x,light),P(x,light,.10),P(x,W,.10)],vary(POST),1.,(1 if x>0 else 1,0,0))
        tiles(t,P(X0,W+.05,.07),P(X1,W+.05,.07),np.array([0,pitch,-s])/k,(W+.05-light)*k)
        g.quad([P(X0+.05,light,.10),P(X1-.05,light,.10),P(X1-.05,0,.10),P(X0+.05,0,.10)],LGLASS,0.,n)
        for x in np.linspace(X0+.05,X1-.05,round((X1-X0)/.8)+1):m.beam(P(x,light+.04,.11),P(x,0,.11),.035,.045,IR,0.,.004,up=n)
        m.beam(P(X0,light,.12),P(X1,light,.12),.10,.06,IR,0.,.006,up=n)
        # 檐口木板：一片一片，下边是圆的
        w=.165;cnt=round((X1-X0)/w);w=(X1-X0)/cnt;zz=zc+s*(W+.045)
        for i in range(cnt):
            x=X0+i*w;kk=vary(CREAM,.022);y=y0+.10;q=[(x+.004,y),(x+w-.004,y),(x+w-.004,y-.22),(x+w*.78,y-.275),(x+w*.5,y-.295),(x+w*.22,y-.275),(x+.004,y-.22)]
            for o in(-1,1):
                for j in range(1,6):m.tri([(a,b,zz+o*.011) for a,b in(q[0],q[j],q[j+1])],(0,0,o),kk,np.zeros((3,2)),0.)
        m.beam((X0,y0+.115,zz),(X1,y0+.115,zz),.075,.045,IR,0.,.006)
        A=np.linspace(0,PI,7);nn=[np.array([0,-math.sin(q),math.cos(q)]) for q in A];m.strip([[np.array([x,y0+.12,zz+s*.085])+v*.07 for v in nn] for x in(X0,X1)],IR2,0.,[nn,nn])
    m.beam((X0,yr(0)+.13,zc),(X1,yr(0)+.13,zc),.12,.07,IR,0.,.01)
    for x,e in((X0,-1),(X1,1)):                # 两头的三角：木板 + 一片小叶子的洞
        cnt=round(2*W/.165)
        for i in range(cnt):
            a,b=-W+2*W*i/cnt+.004,-W+2*W*(i+1)/cnt-.004;c=(a+b)/2;kk=vary(CREAM,.022);lo=y0-.12+(.10*math.cos(c/W*PI*.5));r=(b-a)/2
            for o in(-1,1):
                m.quad([(x+e*.02+o*.011,lo,zc+a),(x+e*.02+o*.011,lo,zc+b),(x+e*.02+o*.011,yr(b)+.09,zc+b),(x+e*.02+o*.011,yr(a)+.09,zc+a)],kk,0.,(o,0,0))
                m.tri([(x+e*.02+o*.011,lo,zc+a),(x+e*.02+o*.011,lo,zc+b),(x+e*.02+o*.011,lo-.05,zc+c)],(o,0,0),kk,np.zeros((3,2)),0.)
        for s in(-1,1):m.beam((x+e*.03,y0+.08,zc+s*(W+.06)),(x+e*.03,yr(0)+.18,zc),.075,.15,IR,0.,.01)
        m.lathe([(0,0),(.05,.02),(.03,.10),(.055,.20),(.03,.34),(0,.46)],(x,yr(0)+.16,zc),IR,0.,10)
    return yr
def panel(m,a,b,out,h0,h1,c,kind,holes=(),t=0.):
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array(out,float)
    P=lambda s,h,q=0.:np.array((a[0]+d[0]*s+o[0]*(q+t),h,a[1]+d[1]*s+o[1]*(q+t)))
    ss=sorted({0,L,*[v for q in holes for v in q[:2]]});hh=sorted({h0,h1,*[min(max(v,h0),h1) for q in holes for v in q[2:]]})
    for s0,s1 in zip(ss,ss[1:]):
        for u,v in zip(hh,hh[1:]):
            if v-u<1e-6 or any(q[0]<=s0+1e-6 and s1<=q[1]+1e-6 and q[2]<=u+1e-6 and v<=q[3]+1e-6 for q in holes):continue
            m.quad([P(s0,u),P(s1,u),P(s1,v),P(s0,v)],c,kind,(o[0],0,o[1]),grain=(d[0],0,d[1]))
    return P,np.array((d[0],0,d[1]))
def win(m,g,P,d,o,q,shut=True,box=False,wc=CREAM):       # 白框十字窗，绿窗板
    s0,s1,h0,h1=q;n3=np.array([o[0],0,o[1]]);g.quad([P(s0,h0,-.13),P(s1,h0,-.13),P(s1,h1,-.13),P(s0,h1,-.13)],col('#8fa8bc'),0.,n3)
    for s,e in((s0,1),(s1,-1)):m.quad([P(s,h0,0),P(s,h1,0),P(s,h1,-.14),P(s,h0,-.14)],WHITE*.94,0.,d*e)
    m.quad([P(s0,h1,0),P(s1,h1,0),P(s1,h1,-.14),P(s0,h1,-.14)],WHITE*.9,0.,(0,-1,0))
    B=lambda sa,ha,sb,hb,w,k,z,c=WHITE:m.beam(P(sa,ha,z),P(sb,hb,z),w,k,c,0.,.008,up=n3)
    for s in(s0-.03,s1+.03):B(s,h0-.04,s,h1+.06,.12,.05,.015)
    B(s0-.09,h1+.07,s1+.09,h1+.07,.15,.07,.02);B(s0-.14,h1+.165,s1+.14,h1+.165,.05,.13,.045);B(s0-.13,h0-.05,s1+.13,h0-.05,.08,.20,.06,STONE*1.02)
    c=(s0+s1)/2;B(c,h0,c,h1,.06,.05,-.09);hm=h0+(h1-h0)*.66;B(s0,hm,s1,hm,.06,.05,-.09)
    for s in(s0+.03,s1-.03):B(s,h0,s,h1,.06,.05,-.09)
    for h in(h0+.03,h1-.03):B(s0,h,s1,h,.06,.05,-.09)
    if shut:
        w=(s1-s0)*.46
        for e,s in((-1,s0-.10),(1,s1+.10)):
            a,b=sorted((s,s+e*w));z=.05;k=vary(IR,.03)
            for u in(a+.035,b-.035):B(u,h0-.02,u,h1+.02,.07,.04,z,k)
            for h in(h0+.02,(h0+h1)/2,h1-.02):B(a,h,b,h,.08,.04,z,k)
            m.quad([P(a,h0,z-.012),P(b,h0,z-.012),P(b,h1,z-.012),P(a,h1,z-.012)],k*.82,0.,n3);nl=round((h1-h0)/.095)
            for i in range(nl):h=h0+(h1-h0)*(i+.5)/nl;m.quad([P(a+.06,h-.045,z+.018),P(b-.06,h-.045,z+.018),P(b-.06,h+.035,z-.006),P(a+.06,h+.035,z-.006)],k,0.,unit(n3+UP*.35))
    if box:flowers(m,P,d,n3,s0-.05,s1+.05,h0-.02)
LEAFG=[col(c) for c in('#7fae5c','#93bd66','#6c9c55','#a8c874')];FLO=[col(c) for c in('#e8776a','#f08f84','#d95f6a','#fff3e6')]
PD=dict(n=1.9,s=.74)          # 比以前多、比以前小
def leafblob(m,c,r,n,size=.06,cols=LEAFG,up=.35,leaf=False):          # 一团叶子：整团像圆的那样受光，叶子是圆头的小片
    c=np.asarray(c,float);r=np.asarray(r,float);fl=cols is not LEAFG and not leaf;n=int(n*PD['n'] if not fl else n*.8);size=size*(PD['s'] if not fl else .9)
    bl=[(unit(rng.normal(size=3)*[1,.6,1])*r*.5*[1,.8,1],rng.uniform(.42,.62)) for _ in range(5)]+[(np.zeros(3),.8)]
    for _ in range(n):
        o,k_=bl[rng.integers(6)];q=unit(rng.normal(size=3)*[1,.9,1]);p=c+o+q*r*k_*rng.uniform(.82,1.04)*(1.06 if fl else 1);puff=unit((p-c)/r*.7+q*.6+UP*.12);nn=unit(q+rng.normal(0,.5,3)+UP*up);u=unit(np.cross(nn,rng.normal(size=3)));v=np.cross(nn,u);s=size*rng.uniform(.7,1.25);d=np.clip(np.linalg.norm((p-c)/r),.5,1.1)
        k=vary(cols[rng.integers(len(cols))],.05)*(.70+.30*(d-.5)/.6 if not fl else 1.)
        if fl:          # 花：五瓣一圈加花心
            A=np.arange(5)*1.2566+rng.uniform(0,6);R_=[p+(u*math.cos(a)+v*math.sin(a))*s*.62 for a in A];B_=[p+(u*math.cos(a+.628)+v*math.sin(a+.628))*s*.36 for a in A]
            for a in range(5):m.tri([p,B_[a-1],R_[a]],puff,k,np.zeros((3,2)),0.);m.tri([p,R_[a],B_[a]],puff,k*.96,np.zeros((3,2)),0.)
            e=p+nn*.004;m.tri([e+u*s*.17,e-u*s*.1+v*s*.15,e-u*s*.1-v*s*.15],puff,col('#f6cf63'),np.zeros((3,2)),0.);continue
        L=[p-u*s,p-u*s*.25+v*s*.50,p+u*s*.45+v*s*.44,p+u*s*1.0,p+u*s*.45-v*s*.44,p-u*s*.25-v*s*.50]
        for i in((0,1,5),(1,2,5),(2,4,5),(2,3,4)):m.tri([L[q_] for q_ in i],puff,k*(1. if i!=(2,3,4) else 1.05),np.zeros((3,2)),0.)
def flowers(m,P,d,n3,s0,s1,h,dens=1.):
    m.beam(P(s0,h+.0,.20),P(s1,h+.0,.20),.20,.17,vary(POST,.04),1.,.012);L=s1-s0;f=mesh('plants','leaf')
    for i in range(max(2,round(L/.20))):
        s=s0+.1+(L-.2)*i/max(1,round(L/.20)-1);p=P(s,h+.17+rng.uniform(-.02,.04),.21);leafblob(f,p,(.13,.11,.13),int(26*dens),.045);leafblob(f,p+UP*.07,(.13,.09,.13),int(13*dens),.034,FLO[:3] if i%3 else FLO)
def ivy(m,P,s0,s1,h0,h1,n,o,seed=1):           # 爬在石墙上的藤
    R=np.random.RandomState(seed);n3=np.asarray(o,float)
    st=[(R.uniform(s0,s1),h0) for _ in range(max(2,int((s1-s0)/1.6)))];pts=[]
    for s,h in st:
        top=h0+(h1-h0)*R.uniform(.45,1.);a=R.uniform(-.25,.25);q=[]
        while h<top and s0<s<s1:q.append((s,h));a+=R.normal(0,.25);a=np.clip(a,-.8,.8);s+=.12*math.sin(a)*1.3;h+=.12
        if len(q)>3:m.tube([P(a_,b_,.02) for a_,b_ in q],np.linspace(.018,.007,len(q)),col('#8a6f55'),1.,6);pts+=[(a_+R.normal(0,.22),b_+R.normal(0,.12)) for a_,b_ in q for _ in range(5)]
    f=mesh('plants','leaf');pts=np.array(pts);ix=R.randint(0,len(pts),n)
    for i in ix:
        s,h=pts[i]+R.normal(0,.10,2)
        if not(s0-.2<s<s1+.2) or h>h1+.05 or h<h0:continue
        p=P(s,h,R.uniform(.03,.15));nn=unit(n3+R.normal(0,.28,3)+UP*.35);u=unit(np.cross(nn,UP)+R.normal(0,.25,3));v=-unit(np.cross(nn,u));v=v if v[1]<0 else -v;z=R.uniform(.040,.078);k=vary(LEAFG[R.choice([0,0,1,2,2,3])],.06)
        L=[p-v*z*.35,p+u*z*.62-v*z*.25,p+u*z*.45+v*z*.35,p+v*z,p-u*z*.45+v*z*.35,p-u*z*.62-v*z*.25]
        for j in range(1,5):f.tri([L[0],L[j],L[j+1]],nn,k,np.zeros((3,2)),0.)
def awall(x0,x1,z,top,name='wall',bay=5.2,face=-1,rec=.32):   # 石挡土墙，一格一个盲拱
    m=mesh(name);n=round((x1-x0)/bay);bay=(x1-x0)/n;pw=.62;zf=z+face*rec;o=(0,face);n3=np.array([0,0,face])
    masonry(m,(x0,z),(x1,z),lambda x,y:top(x)-.2,lambda x,y:-.15,o,.42,STONE2*.96,(.7,1.25))
    for i in range(n+1):
        x=x0+bay*i;masonry(m,(max(x0,x-pw),zf),(min(x1,x+pw),zf),lambda a,y:top(a)-.25,lambda a,y:-.1,o,.42,STONE2*1.05,(.55,1.3));[m.quad([(min(x1,max(x0,x+s*pw)),-.1,zf),(min(x1,max(x0,x+s*pw)),-.1,z),(min(x1,max(x0,x+s*pw)),top(x),z),(min(x1,max(x0,x+s*pw)),top(x),zf)],STONE2*.9,.2,(s,0,0)) for s in(-1,1)]
        m.box((pw*2+.10,.30,.14),(min(x1-pw,max(x0+pw,x)),.15,zf+face*.05),STONE*.95,.2,.03)
    for i in range(n):
        a,b=x0+bay*i+pw,x0+bay*(i+1)-pw;c=(a+b)/2;r=(b-a)/2;T=min(top(a),top(b));sp=T-.95-r*.62;A=np.linspace(PI,0,17);Q=[(c+r*math.cos(t),sp+r*.62*math.sin(t)) for t in A]
        for (u,h),(v,k) in zip(Q,Q[1:]):
            m.quad([(u,h,zf),(v,k,zf),(v,top(v)-.25,zf),(u,top(u)-.25,zf)],vary(STONE2,.03)*1.02,.2,n3);nn=unit(np.array([c-(u+v)/2,-.3,0]));m.quad([(u,h,zf),(v,k,zf),(v,k,z),(u,h,z)],STONE2*.8,.2,nn)
        nv=15;A=np.linspace(PI,0,nv+1)
        for j in range(nv):          # 拱石
            t0,t1=A[j]-.008,A[j+1]+.008;E=lambda t,q:(c+(r+q)*math.cos(t),sp+(r*.62+q)*math.sin(t));q=.44 if j==nv//2 else .32;P4=[E(t0,0),E(t1,0),E(t1,q),E(t0,q)];k=vary(STONE,.05);zz=zf+face*(.055 if j==nv//2 else .03)
            m.quad([(u,v,zz) for u,v in P4],k,.2,n3)
            for s in range(4):u,v=P4[s],P4[(s+1)%4];cc=np.mean(P4,0);w=np.array([(u[0]+v[0])/2-cc[0],(u[1]+v[1])/2-cc[1],0]);m.quad([(*u,zz),(*v,zz),(*v,zf-face*.01),(*u,zf-face*.01)],k*.86,.2,unit(w))
    k=round((x1-x0)/1.25)
    for i in range(k):a,b=x0+(x1-x0)*i/k+.004,x0+(x1-x0)*(i+1)/k-.004;m.beam((a,top(a)-.12,z+face*.10),(b,top(b)-.12,z+face*.10),.66,.24,vary(STONE,.04),.2,.03)
exec(open('/tmp/t/liftdoor.py').read())
LSM=dict(W=.92,H=2.10,LEAF=.485,LT=.05,IH=.99,SL=.47,K=.72)          # 小一点的玻璃井：净门洞 0.92，轿厢里面 1.50 x 1.50
LIFT=dict(wood=None,met=None,bg=col('#3a6f9c'),open=0.)
def lift(tag,cx,cz,base,h1,h2,s=1.05,door=(0,-1),up=None,roof=True,wood=False):   # 玻璃电梯井；door = 下面的门朝外的方向，up = 上面的门
    global LFD
    up=up or door;keep=LFD;LFD=dict(LSM,TOP=h2-base-.1);m,g=mesh(tag),mesh(tag+'_clear','clear');B=.12;MET=LIFT['met'] if LIFT['met'] is not None else col('#c8c4b4');WD_=LIFT['wood'] if LIFT['wood'] is not None else col('#a9764c');FR=LIFT.get('frame',IR)
    m.box((2*s+.24,.16,2*s+.24),(cx,base-.08,cz),STONE,.2,.02)
    for a in(-1,1):
        for b in(-1,1):m.box((.12,h2-base,.12),(cx+a*s,(h2+base)/2,cz+b*s),FR,0.,.014,None,1)
    H=LFD['H'];lh=.20;W2=LFD['W']/2
    for o in((0,1),(0,-1),(1,0),(-1,0)):
        n=np.array([o[0],0,o[1]],float);r=np.array([o[1],0,-o[0]],float);put=lambda u,h,t:np.array([cx,0,cz])+r*u+UP*h+n*(s+.06+t);DL=[v for v,d in((base,door),(h1,up)) if tuple(d)==o]
        lv=sorted({base+.12,h2}|set(np.linspace(base+.12,h2,max(3,round((h2-base)/LIFT.get('gap',1.25))+1))));sp=[(v-.02,v+H+lh) for v in DL]
        for h in lv:
            if any(a+.03<h<b-.02 for a,b in sp):
                for e in(-1,1):a,b=sorted((e*(W2+.10),e*(s-.05)));lbx(m,put,a,b,h-.04,h+.04,-.105,-.015,FR)
            else:lbx(m,put,-s+.05,s-.05,h-.04,h+.04,-.105,-.015,FR)
        y=base+.08
        for a,b in sp+[(h2,h2)]:
            if a-y>.05:
                g.quad([put(-s,y,-.06),put(s,y,-.06),put(s,a,-.06),put(-s,a,-.06)],LGLASS,0.,n);lbx(m,put,-.025,.025,y,a,-.085,-.035,FR)
            if b>a:
                for e in(-1,1):g.quad([put(e*W2,a,-.06),put(e*s,a,-.06),put(e*s,b,-.06),put(e*W2,b,-.06)],LGLASS,0.,n)
            y=b
        for k,v in enumerate((base,h1)):
            if v in DL and (k==0 or h1!=base):ldoor(put,.12,v,k+1,WD_,FR*1.02,MET,IR,LIFT['bg'],LIFT['open'] if k==0 else 0.,k==0,True,LIFT.get('side',(1,1))[k],.10,lh);tuple(up)!=tuple(door) and k==1 and lleaves(put,.12,base,2,'轿',WD_,MET)
    two=tuple(up)!=tuple(door);B_=up if two else (door[1],-door[0]);opp=two and abs(door[0]*up[0]+door[1]*up[1])>.5
    if opp:lcar2((cx,cz),base,door,.12,CREAM,WD_,MET,STONE)
    else:LFD['TWO']=two;lcar((cx,cz),base,door,B_,.12,CREAM,WD_,MET,STONE)
    if roof:
        e=s+.22;T=(cx,h2+.75,cz);C=[(cx-e,h2+.06,cz-e),(cx+e,h2+.06,cz-e),(cx+e,h2+.06,cz+e),(cx-e,h2+.06,cz+e)]
        for i in range(4):
            a,b=np.array(C[i]),np.array(C[(i+1)%4]);nn=unit(np.cross(b-a,np.array(T)-a));nn=nn if nn[1]>0 else -nn;m.tri([a,b,T],nn,col('#8fb3a2'),np.zeros((3,2)),0.);m.tri([a-UP*.02,b-UP*.02,np.array(T)-UP*.02],-nn,CREAM,np.zeros((3,2)),0.);m.beam(a,b,.08,.10,FR,0.,.01);m.tube([a,T],.03,FR,0.,8)
        m.lathe([(0,0),(.06,.02),(.04,.10),(.07,.2),(.03,.34),(0,.5)],(cx,h2+.72,cz),FR,0.,10)
    LFD=keep;LTAG[0]+=1
def lcar2(c,y,A,Tw,cream,wood,met,floor):          # 前后两边都有门的轿厢：两边各让出门的位置
    nm=f'lm_{LTAG[0]}_轿厢';m=mesh(nm);pa=mesh(nm+'_灯','paper');A_=np.array([A[0],0,A[1]],float);U=np.array([A[1],0,-A[0]],float);O=np.array([c[0],y,c[1]],float);F=LFD['IH']-CARW-.04;Wd=.75;HH=2.3;W2=LFD['W']/2
    P=lambda a,b,h:O+A_*a+U*b+UP*h
    def bx3(a0,a1,b0,b1,h0,h1,cc,kd=0.,bv=.004):m.beam(P(a0,(b0+b1)/2,(h0+h1)/2),P(a1,(b0+b1)/2,(h0+h1)/2),abs(b1-b0),h1-h0,cc,kd,bv)
    bx3(-F-.04,F+.04,-Wd,Wd,-.06,-.001,floor*.9,.2);n=4
    for i in range(n):
        for j in range(n):a,b=-F+2*F*i/n,-Wd+2*Wd*j/n;m.quad([P(a+.006,b+.006,.003),P(a+2*F/n-.006,b+.006,.003),P(a+2*F/n-.006,b+2*Wd/n-.006,.003),P(a+.006,b+2*Wd/n-.006,.003)],floor*(1. if (i+j)%2 else .93),.35,UP)
    bx3(-F-.04,F+.04,-Wd-.04,Wd+.04,HH,HH+.07,cream);pa.quad([P(-F+.3,-Wd+.3,HH-.01),P(F-.3,-Wd+.3,HH-.01),P(F-.3,Wd-.3,HH-.01),P(-F+.3,Wd-.3,HH-.01)],col('#fff0cc'),0.,-UP)
    for e in(-1,1):
        bx3(-F-.04,F+.04,*sorted((e*Wd,e*(Wd+.04))),0,HH,cream);R=lambda s,h,t,e=e:P(s*e,e*(Wd-t),h);lb=lambda *q:lbx(m,R,*q)
        lb(-F,F,.09,.87,0,.003,wood*.55)
        for i in range(4):lb(-F+i*F/2+.008,-F+(i+1)*F/2-.008,.10,.86,0,.014,wood*(1.03 if i%2 else .98),1.)
        lb(-F,F,0,.10,0,.02,wood*.8,1.);lb(-F,F,.86,.90,0,.022,met);lrail(m,R,-F+.12,F-.12,.98,met)
        if e<0 and LFD.get('MIR2'):lb(-F+.10,F-.10,1.06,2.06,0,.016,met);nn=unit(R(0,0,1)-R(0,0,0));mesh(nm+'_玻璃','glass').quad([R(-F+.13,1.09,.018),R(F-.13,1.09,.018),R(F-.13,2.03,.018),R(-F+.13,2.03,.018)],col('#c9dbe0'),0.,nn)
        if e>0:
            lb(-.19,.19,1.06,1.24,0,.016,met)
            for i,k_ in enumerate((1,2)):u=(-.07,.07)[i];ldisc(pa,R,u,1.15,.038,.0175,col('#fff1cf'));ldigit(m,R,k_,u,1.15,.034,.0185,col('#3b3836'))
        for a,b in((-Wd-.04,-W2),(W2,Wd+.04)):bx3(*sorted((e*F,e*(F+.04))),a,b,0,HH,cream)
        bx3(*sorted((e*F,e*(F+.04))),-W2,W2,LFD['H'],HH,cream);bx3(*sorted((e*F,e*(F+.075))),-W2,W2,-.06,.002,met)
    m=mesh('lframe')
    for e in(-1,1):m.tube([P(0,e*(LFD['IH']-.08),0.),P(0,e*(LFD['IH']-.08),LFD.get('TOP',7.6))],.028,col('#8b8f8c'),0.,8)          # 导轨
    m=mesh(f'lm_{LTAG[0]}_缆绳')
    for o in(-.06,0,.06):m.tube([P(o,0,HH+.05),P(o,0,LFD.get('TOP',7.6))],.009,col('#6f7472'),0.,8)
    m=mesh('lframe')
    for e in(-1,1):m.tube([P(0,e*(Wd+.13),0),P(0,e*(Wd+.13),LFD.get('TOP',7.6))],.03,col('#8b8f8c'),0.,8)
def planter(m,x,y,z,s=1.):                    # 木桶种花
    m.lathe([(0,0),(.20*s,0),(.235*s,.18*s),(.245*s,.36*s),(.225*s,.37*s),(.215*s,.33*s),(0,.33*s)],(x,y,z),vary(POST,.05),1.,18)
    for h in(.09,.28):m.lathe([(.222*s+h*.05,h*s-.018),(.231*s+h*.05,h*s-.018),(.233*s+h*.05,h*s+.018),(.224*s+h*.05,h*s+.018)],(x,y,z),IR2,0.,18)
    f=mesh('plants','leaf');leafblob(f,(x,y+.50*s,z),(.27*s,.22*s,.27*s),int(330*s),.05*s);leafblob(f,(x,y+.57*s,z),(.29*s,.20*s,.29*s),int(110*s),.038*s,FLO if int(x*7)%2 else [col('#fff6e8'),col('#ffe39a'),col('#f7d06a')])
def save(path,extra,warp):
    out={}
    for x in M.values():
        if not x.v:continue
        v,n_,c_,uv,kd=x.arrays();t=v.reshape(-1,3,3);f=np.einsum('ij,ij->i',np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),n_.reshape(-1,3,3).mean(1))<0;o=np.arange(len(v)).reshape(-1,3);o[f]=o[f][:,[0,2,1]];o=o.ravel();v=warp(v)
        for k,a in(('v',v),('n',n_),('c',np.clip(c_,0,1)),('u',uv),('k',kd)):out[f'{x.name}|{x.shade}|{k}']=a[o].astype('f4')
    np.savez(path+'.npz',**out);json.dump(extra,open(path+'.json','w'));print(len(out)//5,sum(len(out[k]) for k in out if k.endswith('|v'))//3)
