# 精灵的屋子照站的地方长：沿枝的长屋、夹在树杈的窄屋、靠着树瘤的斜屋、挂在枝下的叶子屋、顺着树根下来的三段屋，旁边留一间圆的
import json,os
os.environ.setdefault('CAMS','/tmp/t/cams_xin.json')
exec(open('/tmp/t/chpu2.py').read())
from scipy.ndimage import gaussian_filter1d as gf
HO=json.load(open('/tmp/t/xin.json'));Z0=400.
def dense(P,closed=True,st=.28,sm=1.2):
    P=np.array(P,float);Q=np.vstack([P,P[:1]]) if closed else P;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=int(s[-1]/st);u=np.linspace(0,s[-1],n,endpoint=not closed);q=np.column_stack([np.interp(u,s,Q[:,k]) for k in range(Q.shape[1])]);return gf(q,sm,axis=0,mode='wrap' if closed else 'nearest')
def frame(E,p,n,z):
    t=(-n[1],n[0]);return lambda u,o,h:(p[0]+t[0]*u+n[0]*o,p[1]+t[1]*u+n[1]*o,z+h)
def two(E,m,L):E['face'](m,L,None);E['face'](m,L[::-1],None)
def window(E,f,n,wd,h0,ht,arch,bo,cols):
    G='gloW'
    Q=[(-wd/2,h0),(wd/2,h0),(wd/2,h0+ht-wd/2)]+[(wd/2*math.cos(math.pi*j/8),h0+ht-wd/2+wd/2*math.sin(math.pi*j/8)) for j in range(1,8)]+[(-wd/2,h0+ht-wd/2)] if arch else [(wd/2*math.cos(math.tau*j/16),h0+ht/2+ht/2*math.sin(math.tau*j/16)) for j in range(16)]
    two(E,G,[f(u,.09,h) for u,h in Q]);tube(E,bo,[f(u*1.06,.11,h0+ht/2+(h-h0-ht/2)*1.06) for u,h in Q+Q[:1]],.07,6)
    if arch:
        for u in(-wd*.18,wd*.18):tube(E,bo,[f(u,.12,h0),f(u*.7,.12,h0+ht*.93)],.025,4)
    else:[tube(E,bo,[f(0,.12,h0+ht/2),f(math.cos(k)*wd/2,.12,h0+ht/2+math.sin(k)*ht/2)],.022,4) for k in(.5,2.6,4.7)]
    a=math.atan2(n[1],n[0])
    for k in range(6):petal(E,cols[k%3],f((-1 if k%2 else 1)*(wd/2+.1),.08,h0+ht-.22*k),a+(.5 if k%2 else -.5),0,0,.28,-.22,.13,.2,3)
def door(E,f,n,bo,cols,lamp=1):
    w=.6;arc=[(-w,0),(-w,1.6)]+[(w*math.cos(math.pi*(1-j/10)),1.6+.7*math.sin(math.pi*j/10)) for j in range(1,10)]+[(w,1.6),(w,0)];two(E,'dkw',[f(u,.13,h) for u,h in arc]);a=math.atan2(n[1],n[0])
    for k in range(-2,3):E['cyl']('bk1',f(k*.22,.14,.05),f(k*.22,.14,2.0-.12*k*k),.02,4)
    q=[f(.22*math.cos(math.tau*j/12),.17,1.6+.22*math.sin(math.tau*j/12)) for j in range(12)];two(E,'gloW',q);tube(E,bo,q+q[:1],.04,5);E['ball']('wv0',f(.42,.18,1.0),.045,1,6)
    for e in(-1,1):tube(E,bo,curve([f(e*.95,.16,0),f(e*.78,.12,1.1),f(e*.62,.12,2.05),f(-e*.15,.1,2.55)],4),[.15-.006*j for j in range(13)],7,.05)
    [petal(E,cols[i%3],f(-.8+i*.4,.08,2.55-.15*abs(i-2)),a+(i-2)*.12,0,.1,.8,-.25,.26,.2,4,cols[(i+1)%3]) for i in range(5)]
    if lamp:p=f(1.05,.5,2.5);tube(E,'bk1',[f(1.05,.02,2.1),f(1.05,.3,2.55),p],.03,4);fruit(E,p,.25,.12)
def build(E,s):
    face=E['face'];z=Z0+s['z'];sd=s['号'];R=random.Random(sd);bo='bk%d'%(sd%2);wc=['nw'+c[1:] for c in s['墙']];cols=['nl'+c[1:] for c in s['叶']]
    P=dense(s['边']);n=len(P);d=np.roll(P,-1,0)-np.roll(P,1,0);d/=np.linalg.norm(d,axis=1)[:,None];N=np.column_stack([d[:,1],-d[:,0]])
    ar=sum(P[i,0]*P[(i+1)%n,1]-P[(i+1)%n,0]*P[i,1] for i in range(n));N=N if ar>0 else -N
    lean=s.get('外张',0);hf=s['墙高'];gx=s.get('坡向')           # 墙顶高：可以一头高一头低
    top=np.array([hf if not gx else hf+gx[0]*(p[0]-gx[2])+gx[1]*(p[1]-gx[3]) for p in P])
    W=lambda i,h,o=0:(P[i%n,0]+N[i%n,0]*(lean*h+o),P[i%n,1]+N[i%n,1]*(lean*h+o),z+h)
    row=max(4,int(top.max()/.24))
    for r in range(row):
        for i in range(n):
            j=i+1;o=.028*(1 if (r+i//2)%2 else -1);a,b=top[i]*r/row,top[i]*(r+1)/row;c,e=top[j%n]*r/row,top[j%n]*(r+1)/row;face(wc[(r+i//2)%2],[W(i,a,o),W(j,c,o),W(j,e,o),W(i,b,o)],None,True)
    op=[]
    near=lambda q:int(np.argmin(np.hypot(P[:,0]-q[0],P[:,1]-q[1])))
    def fr(i,h=0):
        nn=N[i]*1.;p=(P[i,0]+nn[0]*lean*h,P[i,1]+nn[1]*lean*h);return frame(E,p,nn,z),nn
    for q in s['窗']:i=near(q);f,nn=fr(i,q[3]);window(E,f,nn,q[2],q[3],q[4],q[5],bo,cols);op.append(i)
    if s.get('门'):i=near(s['门']);f,nn=fr(i,1);door(E,f,nn,bo,cols);op.append(i)
    for i in range(0,n,5):              # 活枝做的柱子，粗细不一
        if min([min(abs(i-k),n-abs(i-k)) for k in op]+[99])>4:tube(E,bo,[W(i+k,top[i]*h,.05) for h,k in((0,0),(.33,.6 and 0),(.66,0),(1,0))],[.13,.10,.085,.07],6)
    # 屋顶：一片片大叶子从弯弯的脊往下铺，边长短不一
    RG=np.array(curve([np.array(p,float) for p in s['脊']],8));ev=s.get('檐',.75);k=max(3,int(s.get('排',5)));pw_=s.get('弯',1.0)
    eave=np.array([W(i,top[i],ev*(1 if N[i]@np.array(s.get('檐少',[0,0]))<=.5 else .1)) for i in range(n)]);eave[:,2]-=s.get('垂',.28)
    rid=np.array([RG[int(np.argmin(np.hypot(RG[:,0]-p[0],RG[:,1]-p[1])))]+[0,0,Z0] for p in P]);rid=gf(rid,1.5,axis=0,mode='wrap')
    def Sf(u,t,o=0):
        u%=n;i=int(u);g=u-i;e=eave[i]*(1-g)+eave[(i+1)%n]*g;r=rid[i]*(1-g)+rid[(i+1)%n]*g;q=e*(1-t)+r*t;return np.array([q[0],q[1],e[2]+(r[2]-e[2])*(max(t,0)**pw_ if t>=0 else t)+o])
    for a in range(6):
        for i in range(n):
            t,v=a/6,(a+1)/6;Q=[tuple(Sf(i,t,-.1)),tuple(Sf(i+1,t,-.1)),tuple(Sf(i+1,v,-.1)),tuple(Sf(i,v,-.1))];two(E,cols[(i//4+a)%2],Q)
    L=np.linalg.norm(np.diff(np.vstack([eave,eave[:1]]),axis=0),axis=1).sum()
    for a in range(k):
        dt=1/k;m=max(5,int(L*(1-.62*a/k)/.62))
        for j in range(m):
            u=n*(j+.5*(a%2)+R.uniform(-.13,.13))/m;w=n/m*R.uniform(.62,.78);t0=a*dt-R.uniform(.02,.42)*dt;t1=min(1,(a+1.35)*dt);mm=cols[(a*2+j+R.randrange(2))%3];lf=.05+.02*R.random();pts=[Sf(u,t0,.02),Sf(u+w*.62,t0+(t1-t0)*.28,lf-.03),Sf(u+w,t0+(t1-t0)*.6,lf),Sf(u+w*.7,t1,.0),Sf(u-w*.7,t1,.0),Sf(u-w,t0+(t1-t0)*.6,lf),Sf(u-w*.62,t0+(t1-t0)*.28,lf-.03)];md=Sf(u,t1,.05);mc=Sf(u,t0+(t1-t0)*.5,lf+.07)
            for e,Q in((0,[pts[0],pts[1],pts[2],mc]),(1,[mc,pts[2],pts[3],md]),(2,[pts[0],mc,pts[5],pts[6]]),(3,[mc,md,pts[4],pts[5]])):two(E,mm if e<2 else cols[(cols.index(mm)+1)%3] if j%4==0 else mm,[tuple(q) for q in Q])
    q=[(p[0],p[1],p[2]+Z0+.08) for p in RG]
    if len(q)>6 and math.dist(q[0],q[-1])>1:
        rr_=[.13-.05*abs(2*i/(len(q)-1)-1) for i in range(len(q))];tube(E,bo,q,rr_,7)
        for e,o in((q[0],q[2]),(q[-1],q[-3])):
            v=np.array(e)-np.array(o);v[2]=0;v/=np.linalg.norm(v)+1e-6;e=np.array(e)
            if not s.get('脊靠树'):tube(E,bo,curve([e,e+v*.5+[0,0,.12],e+v*.95+[0,0,.55],e+v*.8+[0,0,.95],e+v*.5+[0,0,.9]],4),[.09-.0045*i for i in range(17)],6)
    # 地板、底下
    ct=P.mean(0);two(E,'wv1',[W(i,0) for i in range(0,n,2)])
    if s.get('底'):
        pr=s['底'];c0=np.array(s.get('底心',[*ct]))
        for (h0,k0),(h1,k1) in zip([[0,1]]+pr,pr):
            for i in range(n):
                g=lambda i,h,k:tuple(np.r_[c0+(P[i%n]-c0)*k,z+h]);face('brk%d'%((i//3)%2) if not s.get('编底') else wc[(i//2+int(h0*4))%2],[g(i,h1,k1),g(i+1,h1,k1),g(i+1,h0,k0),g(i,h0,k0)],None,True)
        for i in range(0,n,6):tube(E,bo,[tuple(np.r_[c0+(P[i]-c0)*k*1.03,z+h]) for h,k in[[0,1]]+pr],.07,5)
    for g in s.get('廊',[]):             # 外廊：沿着墙的一段，不是整圈
        a,b=near(g['从']),near(g['到']);b=b if b>a else b+n;w=g['宽'];gap=[near(q) for q in g.get('断',[])];pr=None
        for i in range(a,b):
            t=min(1,(i-a+1)/5,(b-i)/5)*w;t2=min(1,(i-a+2)/5,(b-i-1)/5)*w;Q=[W(i,0,-.05),W(i,0,max(t,.05)),W(i+1,0,max(t2,.05)),W(i+1,0,-.05)];two(E,'wv%d'%(i//1%2),Q);lo=[(x,y,k-.1) for x,y,k in Q];two(E,'bk1',lo);two(E,'bk1',[Q[1],Q[2],lo[2],lo[1]])
            if (i-a)%3==0:
                ok=t>.5 and all(min(abs(i%n-k),n-abs(i%n-k))>3 for k in gap);p=W(i,0,t-.06)
                if ok:
                    tube(E,'bk1',[p,(p[0]+.03,p[1],p[2]+.5),(p[0],p[1],p[2]+1.05)],.04,4)
                    if pr:tube(E,'vn',[(pr[0],pr[1],pr[2]+1.05),(p[0],p[1],p[2]+1.05)],.05,5);tube(E,'vn',[(pr[0],pr[1],pr[2]+.52),(p[0],p[1],p[2]+.52)],.026,4)
                pr=p if ok else None
        for i in range(a+3,b-2,9):p=W(i,-.08,w-.1);q=W(i,-1.9,-.6);tube(E,'bk0',curve([p,((p[0]+q[0])/2,(p[1]+q[1])/2,z-1.25),q],4),[.08+.013*j for j in range(9)],6)
    for a in s.get('灯',[]):i=near(a);fruit(E,W(i,top[i]-.12,ev*.75),.3,.1)
    for b in s.get('托',[]):tube(E,'brk%d'%(sd%2),curve([(x,y,Z0+h) for x,y,h,_ in b],5),np.interp(np.linspace(0,1,5*(len(b)-1)+1),np.linspace(0,1,len(b)),[q[3] for q in b]),12,.05,sd,.2)
    for b in s.get('藤',[]):
        C_=curve([(x,y,Z0+h) for x,y,h in b],7);tube(E,'vn',C_,s.get('藤粗',.07),6)
        for i in range(2,len(C_),2):petal(E,'lv%d'%(i%3),C_[i],i*2.1,0,0,.3,-.22,.13,.2,3)
def bush(E,x,y,z,r,sd,sz=1.):
    R=random.Random(sd)
    for k in range(int(64*r*r/9)):
        a=R.uniform(0,6.28);e=R.uniform(-.7,1);q_=R.uniform(.45,1)*r;petal(E,'lv%d'%R.randrange(3),(x+q_*math.cos(a)*(1-.3*abs(e)),y+q_*math.sin(a)*(1-.3*abs(e)),Z0+z+q_*.45*e),a+R.uniform(-.6,.6),0,0,sz*R.uniform(.8,1.2),-.35*sz,sz*.62,.2,3)
def things(E):
    _t4(E);bigtree(E);[WAYF(w,.95) for w in HO['路']];[build(E,s) for s in HO['屋']]
    for i,(x,y,z,r) in enumerate(HO['瘤']):
        E['ball']('brk1',(x,y,Z0+z),r,.8,26);R=random.Random(i)
        for k in range(7):E['ball']('ms%d'%(k%2),(x+r*R.uniform(-.6,.6),y-r*R.uniform(.1,.6),Z0+z+r*.58),R.uniform(.3,.8),.35,9)
    for i,b in enumerate(HO['叶丛']):bush(E,*b,i,1.0 if b[1]<20 else 1.7)
    for i,(x,y,z,f,c) in enumerate(HO['人']):E['person'](x,y,Z0+z,f,c,ear=1,skin='sk1')
