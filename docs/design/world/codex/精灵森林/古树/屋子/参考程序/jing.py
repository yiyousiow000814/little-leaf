# 精灵森林：精灵不砍树，也不盖房子。跟树商量，把活的枝条慢慢弯、慢慢编，几代人才长成一间屋
import math,random,numpy as np,anime
from gx import two,lam
def tube(E,m,P,Rr,n=12,wob=0,ph=0,tw=0,cap=False):          # 一条弯弯的活枝或树根
    P=[np.array(p,float) for p in P];prev=None;ref=np.array([.3,.2,1.]);k=len(P)
    rings=[]
    for i,p in enumerate(P):
        d=P[min(k-1,i+1)]-P[max(0,i-1)];d/=np.linalg.norm(d)+1e-9;a=np.cross(d,ref);a=a if np.linalg.norm(a)>.1 else np.cross(d,[1,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a);r=Rr[i] if hasattr(Rr,'__len__') else Rr
        rings.append([p+(a*math.cos(t)+b*math.sin(t))*r*(1+(.035*math.sin(13*t+ph*2+i*.5) if n>20 else 0)+wob*math.sin(5*t+ph+tw*i)+wob*.6*math.sin(3*t-ph+tw*i*.7)) for t in[math.tau*j/n for j in range(n)]])
    for A,B in zip(rings,rings[1:]):
        for j in range(n):l=(j+1)%n;E['face']('bkd' if n>20 and (j*7+3)%13<3 and (i+j*5)%9<6 else m,[tuple(A[j]),tuple(B[j]),tuple(B[l]),tuple(A[l])],None,True)
    return rings
def curve(P,n=10):            # 几个点之间走成平滑的弯
    P=[np.array(p,float) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(Q)-2):
        for j in range(n):t=j/n;a,b,c,d=Q[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
def leafs(E,kind,x,y,z,r,D=20,seed=1):anime.leaftree(x,y,z-r*.5,1,0,r/.62,kind,seed=seed,trunk=None,n=1,D=D)
def petal(E,m,c,ang,r0,z0,r1,z1,wd,curl=.25,n=4,m2=None):          # 一片大叶子当瓦：从 r0 到 r1，尖头朝下
    ca,sa=math.cos(ang),math.sin(ang);P=[]
    for i in range(n+1):
        t=i/n;r=r0+(r1-r0)*t;z=z0+(z1-z0)*t+curl*math.sin(math.pi*t)*abs(r1-r0);w=wd*(.55+.9*t-1.45*t**3.2) if t<1 else 0;P.append((r,z,max(w,0)))
    for (r,z,w),(s,y,v) in zip(P,P[1:]):
        for e in(-1,1):
            q=[(c[0]+ca*r,c[1]+sa*r,c[2]+z+.04),(c[0]+ca*s,c[1]+sa*s,c[2]+y+.04),(c[0]+ca*s-sa*v*e,c[1]+sa*s+ca*v*e,c[2]+y-.10*v),(c[0]+ca*r-sa*w*e,c[1]+sa*r+ca*w*e,c[2]+z-.10*w)]
            E['face'](m if e>0 else (m2 or m),q,None);E['face'](m,q[::-1],None)
def leafroof(E,c,r,h,sd,k=4,n=11,over=1.0):          # 一层一层叶子瓦的尖顶
    R=random.Random(sd)
    for i in range(k):
        a=1-i/k;b=1-(i+1.35)/k;b=max(b,.0);m='lv%d'%((sd+i)%3)
        for j in range(n):t=math.tau*(j+.5*(i%2))/n+R.uniform(-.05,.05);petal(E,m,c,t,r*b,h*(1-b)**1.15,r*a*over,h*(1-a)**1.15-.12,math.pi*r*(a+.12)/n*1.25,.10,4,'lv%d'%((sd+i+1)%3))
    tube(E,'bk1',[(c[0],c[1],c[2]+h*.8),(c[0]+.1,c[1],c[2]+h+.4),(c[0]+.35,c[1]+.1,c[2]+h+1.0)],[.12,.08,.02],6)
def glow(E,x,y,z,r,a,c=None,s=1.):anime.puff(x,y,z,r,a,c or E['C'].GLO,True,s)
def fruit(E,p,L=.8,r=.13,near=True):           # 发光的果子当灯
    E['cyl']('bk1',p,(p[0],p[1],p[2]-L),.02,4);E['ball']('gloL',(p[0],p[1],p[2]-L-r*.6),r,1.2,8);glow(E,p[0],p[1],p[2]-L-r*.6,r*9,.42 if E['C'].DARK else .13)
def pod(E,c,r,h,sd,near,done=1.):          # 花苞一样的小屋：活枝编成的肋，外面盖叶子瓦
    R=random.Random(sd);NI=E['C'].DARK;n=9 if near else 7;x,y,z=c;pr=lambda t:math.sin(math.pi*min(1,.10+t*.90))**.75*(1-.25*t)
    ribs=[]
    for j in range(n):
        a=math.tau*j/n;tube(E,'bk%d'%(j%2),[(x+math.cos(a+.5*t)*r*pr(t)*1.03,y+math.sin(a+.5*t)*r*pr(t)*1.03,z+h*t) for t in[i/7 for i in range(8)]],[.10,.10,.09,.09,.08,.07,.06,.03],5)
        tube(E,'bk1',[(x+math.cos(a-.6*t)*r*pr(t)*1.03,y+math.sin(a-.6*t)*r*pr(t)*1.03,z+h*t) for t in[i/6 for i in range(5)]],.05,4) if near else 0
    for i in range(6):       # 里面的墙，晚上透着光
        t0,t1=i/6*.86,(i+1)/6*.86
        for j in range(12):a,b=math.tau*j/12,math.tau*(j+1)/12;E['face']('gloW' if NI and i in(1,2,3) else 'wv%d'%((i+j)%2),[(x+math.cos(a)*r*pr(t0)*.95,y+math.sin(a)*r*pr(t0)*.95,z+h*t0),(x+math.cos(a)*r*pr(t1)*.95,y+math.sin(a)*r*pr(t1)*.95,z+h*t1),(x+math.cos(b)*r*pr(t1)*.95,y+math.sin(b)*r*pr(t1)*.95,z+h*t1),(x+math.cos(b)*r*pr(t0)*.95,y+math.sin(b)*r*pr(t0)*.95,z+h*t0)],None,True)
    if done>.5:leafroof(E,(x,y,z+h*.50),r*1.28,h*.66,sd,3,9)
    if NI:glow(E,x,y,z+h*.35,r*2.6,.30,'#ffd98a')
def bark(E,x,y,z,r,H,sd,D,lean=(0,0),roots=7,near=False,flare=1.7):          # 活的树干：脚下张开，长着苔
    R=random.Random(sd);ph=R.uniform(0,6);n=52 if D<45 else 26 if D<80 else 14 if D<140 else 8;K=11 if D<140 else 6;P=[];Q=[]
    for i in range(K+1):t=i/K;P.append((x+lean[0]*t**1.4+.25*r*math.sin(t*4+ph)*t,y+lean[1]*t**1.4+.25*r*math.cos(t*3.3+ph)*t,z-.6+(H+.6)*t));Q.append(r*(.62+.38*(1-t)+(flare-1)*math.exp(-t*H/(r*1.15))))
    tube(E,'bk%d'%(sd%3),P,Q,n,.075,ph,.35)
    if D<150:
        for i in range(roots):
            a=math.tau*i/roots+R.uniform(-.25,.25);L=r*R.uniform(1.7,3.0);b=a+R.uniform(-.35,.35);H_=E['H'];pt=lambda d,g,u:(x+math.cos(g)*d,y+math.sin(g)*d,H_(x+math.cos(g)*d,y+math.sin(g)*d)+u)
            C=curve([pt(r*.9,a,r*.75),pt(r*1.35,a,r*.28),pt((r*1.3+L)/2,(a+b)/2,.22*r*.4),pt(L,b,-.25)],3 if D<60 else 2);tube(E,'bk%d'%(sd%3),C,[r*.34*(1-.8*j/len(C)) for j in range(len(C))],8 if D<60 else 5,.06,i)
        if D<90:
            for i in range(14):a=R.uniform(0,6.28);u=R.uniform(.0,.3)*H*.4;E['ball']('ms%d'%(i%2),(x+math.cos(a)*r*(1.25 if u<r else .98),y+math.sin(a)*r*(1.25 if u<r else .98),z+u),R.uniform(.25,.6)*min(1.4,r*.4),.6,8)
    return P[-1]
LK=['lfa','lfb','lfc']
def forest(E,rad=300,gap=21,seed=4):          # 很高很瘦的林子，树冠在头顶连起来
    from shapely.geometry import Point,box
    from shapely.ops import unary_union
    from shapely.prepared import prep
    OX,OY=E['OX'],E['OY'];R=E['R'];bl=[g.buffer(3.5) for g,p in R['地块'] if p['kind'] in('glowpool','water','deck','herb','fern')]+[g.buffer(2.2) for g,_ in R['路面']]+[g.buffer(1.5) for g,p in R['道路'] if p.get('kind')=='hw' or 1]+[Point(-10+OX,-30+OY).buffer(100)]+[__import__('shapely').affinity.translate(g,OX,OY).buffer(2.5) for g in rootpolys()]+[g.buffer(5) for g,_ in R['房子']];U=prep(unary_union([b.intersection(box(OX-700,OY-700,OX+700,OY+700)) for b in bl if b.is_valid]));r=random.Random(seed);c=E['cam'];C=E['C'];n=0
    N=int(700/gap)
    for i in range(-N,N+1):
        for j in range(-N,N+1):
            x,y=(i+.5*(j%2))*gap+r.uniform(-4,4),j*gap*.9+r.uniform(-4,4);D=E['dc'](x,y);k=r.random();s=r.uniform(.8,1.25);sd=r.randrange(99999)
            if D>rad or D<9.5 or C.INWAY(x,y,D) or U.contains(Point(x+OX,y+OY)) or any(math.hypot(x-a,y-b)<q for a,b,q in C.CLEAR) or (D>170 and k<.25):continue
            z=E['H'](x,y);H=r.uniform(18,27)*s;tr=r.uniform(.8,1.4)*s;lx,ly=r.uniform(-1.5,1.5),r.uniform(-1.5,1.5);t=bark(E,x,y,z,tr,H*.86,sd,D,(lx,ly),5,False,1.9);n+=1;q=random.Random(sd);kd=LK[0 if q.random()<.5 else 1 if q.random()<.7 else 2];m=6 if D<90 else 5 if D<200 else 4
            for g in range(m):
                a=g*2.4+q.uniform(-.4,.4);o=0 if g==0 else q.uniform(3.8,6.6)*s;h=t[2]+(2.6 if g==0 else q.uniform(-4.0,1.2))*s;p=(t[0]+math.cos(a)*o,t[1]+math.sin(a)*o,h);leafs(E,kd,*p,q.uniform(4.0,5.6)*s*(1.12 if m<6 else 1),max(31,D*.8),sd+g)
                if g and D<150:tube(E,'bk%d'%(sd%3),curve([(t[0]*.6+x*.4,t[1]*.6+y*.4,z+H*.60),((t[0]+p[0])/2,(t[1]+p[1])/2,h-1.8),p],2),[tr*.4,tr*.33,tr*.26,tr*.2,tr*.1],5)
    return n
GX,GY=-10,-30;HTR=236          # 地图上的古树：树干 108 米宽，树冠将近三公里
def _roots():
    if not hasattr(_roots,'c'):
        d={'math':math};import shapely.geometry as sg,shapely.ops as so;d.update(Polygon=sg.Polygon,unary_union=so.unary_union);exec(open('/tmp/t/eroots.py').read(),d);_roots.c=[(i,q) for i,q in enumerate(d['tree_roots'](GX,GY)) if i not in(16,17,21)];_roots.p=[d['root_poly'](q) for _,q in _roots.c]
    return _roots.c
def rootpolys():_roots();return _roots.p
def BT():
    if not hasattr(BT,'c'):
        import pickle;b=pickle.load(open('/tmp/t/bt.pkl','rb'));o=[];x=y=0
        for i in range(0,len(b['out']),2):x+=b['out'][i];y+=b['out'][i+1];o.append((x/10-2980,y/10-3900))
        BT.c=dict(out=o,gaps=[(a-2980,c-3900,g) for a,c,g in b['gaps']],pill=[(a-2980,c-3900,g) for a,c,g in b['pill']])
    return BT.c
def reach(a):o=BT()['out'];n=len(o);f=(a/math.tau)%1*n;i=int(f)%n;j=(i+1)%n;u=f-int(f);d=lambda k:math.hypot(o[k][0]-GX,o[k][1]-GY);return d(i)*(1-u)+d(j)*u
def hsh(i,j):
    s32=lambda v:(v&0xffffffff);h=(s32(i*374761393)+s32(j*668265263)+s32(77*1274126177))&0xffffffff;h=s32((h^(h>>13))*1274126177);return (h^(h>>16))/4294967296
def under(f):return 300-125*min(1.05,f)**1.7          # 树冠底下离地多高：中间高，边上低
def crownz(f):return 235+385*(1-f**2.0)
def limbs():          # 十七条大枝：从树根那里就是一股，绕着树干往上，到了自己的高度才分出去
    if hasattr(limbs,'c'):return limbs.c
    R=random.Random(23);O=[]
    for i in range(17):
        a0=i/17*math.tau+hsh(i,31)*.2;L=reach(a0)*(.72+.2*hsh(i,32));k=(i*7)%17/16;ho=88+165*k**1.05+R.uniform(-8,8);r0=19-7.5*k+R.uniform(-1.5,1.5);tw=R.uniform(.55,.95);S=[];rc=lambda h:43*math.exp(-h/900)-13*(h/260)**1.4+13*math.exp(-h/20)
        for h in np.linspace(-6,ho,11):q=h/ho;d=rc(max(0,h))*.90+1.5*math.sin(q*7+i);t=a0-tw*(1-q)**1.2;S.append((math.cos(t)*d,math.sin(t)*d,h,r0*(.60+.40*q)+3.5*math.exp(-max(0,h)/16)))
        d=S[-1][0]*math.cos(a0)+S[-1][1]*math.sin(a0);a=a0;px,py=S[-1][0],S[-1][1];st=L/22;P=[];T0=ho;ph=R.uniform(0,6);k_=0
        while k_<22*1.0:
            fine=d<230;l=15 if fine else st;f=min(1,d/L);T=under(f*.86)+2+30*f*f+(k-.5)*36*math.exp(-d/420);z=T-(T-T0)*math.exp(-(max(0,d-32)/(150-45*k))**1.25)+5*math.sin(d*.035+ph)*min(1,d/90);a+=(hsh(i+300,int(d/70))-.5)*.10*(l/60+.35);px+=math.cos(a)*l;py+=math.sin(a)*l;d+=l;k_+=l/st;P.append((px,py,z,max(1.6,r0*(1-.90*f**.62)*(1+.05*math.sin(d*.05+ph)))))
        O.append((S,P,L,r0))
    # 每条枝在不远的地方先分成两股，两股差不多粗
    F=[]
    for i,(S,P,L,r0) in enumerate(O):
        for g,(q0,sg) in enumerate(((R.uniform(75,120),1 if i%2 else -1),(R.uniform(150,205),-1 if i%2 else 1))):
            k=min(range(len(P)),key=lambda j:abs(math.hypot(P[j][0],P[j][1])-q0));x,y,z,w=P[k];a=math.atan2(P[k+1][1]-y,P[k+1][0]-x);l=300+240*hsh(i,60+g);Q=[(x,y,z,w*.86)];n=16;b=a
            for j in range(1,n+1):t=j/n;b+=sg*(.62 if j<3 else .07)*R.uniform(.6,1.1)*(.5 if j<3 else 1);x+=math.cos(b)*l/n;y+=math.sin(b)*l/n;z+=(20 if j<6 else 5)*R.uniform(.3,1.2)*(1.5 if g==0 else .8);Q.append((x,y,z,w*(.80 if g==0 else .62)*(1-.85*t**.8)+.7))
            F.append(Q)
    limbs.c=(O,F);return limbs.c
def bole(far):          # 把一股一股合成一整块活木：接的地方是圆滑的，没有缝
    if hasattr(bole,'c') :return bole.c
    from skimage import measure
    st=5.0 if far else 2.1;W=235;ZT=430;X=np.arange(-W,W+.1,st).astype('f');Z=np.arange(-8,ZT,st).astype('f');D=np.full((len(X),len(X),len(Z)),60.,'f');SA=11.
    def add(p,q,seed,gr=.07,k=11.):
        nonlocal D
        r1,r2=p[3],q[3];pad=max(r1,r2)*1.35+k+6;lo=[int(max(0,(min(p[a],q[a])-pad-o)//st)) for a,o in((0,-W),(1,-W),(2,-8))];hi=[int((max(p[a],q[a])+pad-o)//st+2) for a,o in((0,-W),(1,-W),(2,-8))]
        if hi[0]<=0 or hi[1]<=0 or lo[0]>=len(X) or lo[1]>=len(X) or lo[2]>=len(Z) or hi[2]<=0:return
        A=X[lo[0]:hi[0]][:,None,None]-p[0];B=X[lo[1]:hi[1]][None,:,None]-p[1];C=Z[lo[2]:hi[2]][None,None]-p[2];v=np.array([q[0]-p[0],q[1]-p[1],q[2]-p[2]],'f');l2=float(v@v);t=np.clip((A*v[0]+B*v[1]+C*v[2])/l2,0,1);A=A-v[0]*t;B=B-v[1]*t;C=C-v[2]*t;e=np.sqrt(A*A+B*B+C*C);u=v/math.sqrt(l2);n1=np.cross(u,[.31,.17,.93] if abs(u[2])<.8 else [1,.2,0]);n1/=np.linalg.norm(n1);n2=np.cross(u,n1);th=np.arctan2(A*n2[0]+B*n2[1]+C*n2[2],A*n1[0]+B*n1[1]+C*n1[2]);R_=r1+(r2-r1)*t
        rg=np.abs(np.sin(4.5*th+seed+.35*np.sin(3*th+seed)));d=e-R_*(1+gr*1.5*(rg**.6-.62)+gr*.5*np.sin(2*th+seed*2.3));S=D[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]];h=np.maximum(k-np.abs(S-d),0)/k;D[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]=np.minimum(S,d)-h*h*k*.25
    core=[(3*math.sin(h*.013),3*math.cos(h*.017)-3,h,33*(1-(max(0,h)/420)**1.6)+5*math.exp(-max(0,h)/25)) for h in range(-8,400,24)]
    for p,q in zip(core,core[1:]):add(p,q,1.7,.05)
    O,F=limbs()
    for i,(S,P,L,r0) in enumerate(O):
        C_=S+[p for p in P if math.hypot(p[0],p[1])<W+20]
        for p,q in zip(C_,C_[1:]):add(p,q,i*1.3,.09)
    for i,Q in enumerate(F):
        for p,q in zip(Q,Q[1:]):
            if min(math.hypot(p[0],p[1]),math.hypot(q[0],q[1]))<W:add(p,q,i*.9,.08,8.)
    for i in range(7):          # 树顶那几条，接着往上分
        a=i*2.4;p=core[-4+i%3];Q=[(p[0]+math.cos(a)*d*(.35+d*.006),p[1]+math.sin(a)*d*(.35+d*.006),p[2]+d*1.0,11*(1-d/110)+2) for d in range(0,100,20)]
        for u,v in zip(Q,Q[1:]):add(u,v,i,.06,9.)
    for i,(a,b,w) in enumerate([q[0] for j,q in _roots() if j%5==0 or q[0][2]>20]):          # 大根从树干脚下流出去
        a-=GX;b-=GY;t=math.atan2(b,a);Q=[(math.cos(t+g)*d,math.sin(t+g)*d,z,rr) for d,z,rr,g in((30,52,9,-.16),(43,27,12,-.05),(58,11,13.5,0),(80,2,14,.0))]
        for u,v in zip(Q,Q[1:]):add(u,v,i,.06,12.)
    HX,HY=math.cos(1.72),math.sin(1.72)          # 朝南的空树洞，挖进去
    A,B,C=X[:,None,None],X[None,:,None],Z[None,None];f=A*HX+B*HY;g=-A*HY+B*HX;d=(np.sqrt((g/9.5)**2+((f-62)/36)**2+(np.maximum(C,0)/25)**2)-1)*9.5;D=np.maximum(D,-d)
    bole.D=(D,st,W);V,Fc,N,_=measure.marching_cubes(D,0.,spacing=(st,)*3);V=V+[-W,-W,-8];bole.c=(V,Fc,-N if (N*(V-[0,0,100]))[:,:2].sum()<0 else N);
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
    c=(V[Fc].mean(1)+[W,W,8])/st;q=mc(gf(D,2.2)-D,c.T,order=1);bole.g=q<np.percentile(q,17);print('树干面',len(Fc));return bole.c
def surf(t,h,r0=150):          # 从外往里找树皮
    from scipy.ndimage import map_coordinates as mc
    D,st,W=bole.D;r=np.arange(18,100,.6);v=mc(D,[(np.cos(t)*r+W)/st,(np.sin(t)*r+W)/st,np.full(len(r),(h+8)/st)],order=1);k=np.where(v<0)[0];return float(r[k[-1]]) if len(k) else 40.
SHADOW=True
def woodmesh(E,V,F,N,x,y,z):          # 树皮的沟深一点颜色
    for m,k in(('bg0',~bole.g),('bg1',bole.g)):_wm(V,F[k],N,x,y,z,m)
def _wm(V,F,N,x,y,z,m):
    import bpy,tk
    V=(V+[x,y,z])*[1,-1,1];N=N*[1,-1,1];F=F[:,::-1] if np.einsum('ij,ij->i',np.cross(V[F[:200,1]]-V[F[:200,0]],V[F[:200,2]]-V[F[:200,0]]),N[F[:200,0]]).mean()<0 else F
    me=bpy.data.meshes.new('bgT');me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update();me.materials.append(tk.mkmat(m));o=bpy.data.objects.new('bgT',me);o.visible_shadow=SHADOW;bpy.context.scene.collection.objects.link(o)
def giant(E,x,y):          # 精灵古树，照地图的范围
    H=E['H'];z=H(x,y);R=random.Random(11);D0=E['dc'](x,y);C=E['C'];NI=C.DARK;far=D0>1500;n=60 if far else 210;K=16 if far else 64;HT=HTR+16;zg=z
    HOL=1.72
    woodmesh(E,*bole(far),x,y,zg)
    def pt(t,u):h=(HT+3)*u-3;q=surf(t,max(0,h));return (x+math.cos(t)*q,y+math.sin(t)*q,zg+h)
    ch,sh=math.cos(HOL),math.sin(HOL);W3=lambda a,b,h:(x+ch*b-sh*a,y+sh*b+ch*a,zg+h)          # a 横，b 从树心往外
    if not far:
        c=W3(0,40,0);cz=H(c[0],c[1])
        for k in range(17):a=math.tau*k/17;tube(E,'bk2' if k%2 else 'bk1',curve([(c[0]+math.cos(a)*6.4,c[1]+math.sin(a)*4.6,cz+4.4),(c[0]+math.cos(a+.5)*6.6,c[1]+math.sin(a+.5)*4.8,cz+2.2),(c[0]+math.cos(a+1.1)*3.4,c[1]+math.sin(a+1.1)*2.6,cz+.4)],4),.32,6)
        E['ball']('ms0',(c[0],c[1],cz+1.6),5.2,.40,18);q=W3(0,48,10);glow(E,*q,17,.36 if NI else .22);q=W3(0,50,4);glow(E,*q,7,.34 if NI else .16)
        for k in range(11):a=HOL+(k-5)*.03;p=pt(a,(29-abs(k-5)*1.0)/HT);fruit(E,(p[0]+math.cos(a)*1.0,p[1]+math.sin(a)*1.0,p[2]),3+(k*37%5)*1.3,.3)
        for i in range(230):          # 绕着树干上去的木阶，跟地图一样绕一圈多
            t=HOL+.9+i/230*8.5;h=1+i*.36;p=pt(t,(h+3)/(HT+3));c_,s_=math.cos(t),math.sin(t);tube(E,'wv%d'%(i%2),[(p[0]-c_*.5,p[1]-s_*.5,p[2]),(p[0]+c_*2.4,p[1]+s_*2.4,p[2]+.1)],.30,5)
            if i%7==0:fruit(E,(p[0]+c_*2.4,p[1]+s_*2.4,p[2]+1.7),.2,.22);glow(E,p[0]+c_*2.4,p[1]+s_*2.4,p[2]+1.3,2.4,.45 if NI else .12)
        for i in range(260):          # 树干下半截的苔
            t=R.uniform(0,6.283);h=40*R.random()**2;d=(t-HOL+math.pi)%math.tau-math.pi
            if abs(d)<.22:continue
            p=pt(t,(h+3)/(HT+3));E['ball']('ms%d'%(i%2),p,R.uniform(.8,2.6),.55,8)
        for i,q in _roots():          # 地图上的每一条根
            P=[(a,b,w) for a,b,w in q];m=min(math.hypot(a-E['cam'][0],b-E['cam'][1]) for a,b,w in P)
            if m>700:continue
            Q=[(a,b,H(a,b)-.28*w/2+(.10*w*math.sin(k*.9+i))) for k,(a,b,w) in enumerate(P)];Rr=[max(.35,w/2) for a,b,w in P]
            C_=curve(Q,3 if m<250 else 1);k3=(len(C_)-1)/(len(Rr)-1);RR=[Rr[int(k/k3)]*(1-k/k3%1)+Rr[min(len(Rr)-1,int(k/k3)+1)]*(k/k3%1) for k in range(len(C_))];tube(E,'bg%d'%(i%2),C_,RR,18 if m<250 else 9,.06,i,.05)
            for k,c in enumerate(C_):
                if E['dc'](c[0],c[1])<260:
                    for e in range(3):a=R.uniform(-1,1);E['ball']('ms%d'%(k%2),(c[0]+a*RR[k]*.5,c[1]+R.uniform(-1,1)*RR[k]*.5,c[2]+RR[k]*.86),min(1.3,RR[k]*R.uniform(.2,.35)+.2),.35,8)
    # 大枝：地图上的十七条
    O,FK=limbs();SH=lambda Q:[(p[0]+x,p[1]+y,p[2]+zg) for p in Q]
    for i,(S,P,L,r0) in enumerate(O):
        k0=max(0,next((k for k,p in enumerate(P) if math.hypot(p[0],p[1])>205),0)-1);tube(E,'bgx',SH(P[k0:]),[p[3]*(.97 if k<2 else 1) for k,p in enumerate(P[k0:])],14 if not far else 7,.07,i)
        for j in range(5):
            q=P[min(len(P)-2,k0+2+j*3+(i+j)%2)];a0=math.atan2(q[1],q[0]);b=a0+(.7 if j%2 else -.7)+(hsh(i,j+40)-.5)*.5;l=170+200*hsh(i,j+50);S_=curve([q[:3],(q[0]+math.cos(b)*l*.45,q[1]+math.sin(b)*l*.45,q[2]+14),(q[0]+math.cos(b+.2*(j%2-.5))*l,q[1]+math.sin(b+.2*(j%2-.5))*l,q[2]+20)],5);tube(E,'bgx',SH(S_),[q[3]*.72*(1-.88*k/len(S_)) for k in range(len(S_))],8,.06)
    for i,Q in enumerate(FK):
        k0=next((k for k,p in enumerate(Q) if math.hypot(p[0],p[1])>205),None)
        if k0 is None:continue
        k0=max(0,k0-1);tube(E,'bgx',SH(Q[k0:]),[p[3]*(.97 if k<2 else 1) for k,p in enumerate(Q[k0:])],12 if not far else 6,.07,i)
        q=Q[min(len(Q)-2,k0+4)];b=math.atan2(q[1],q[0])+(.6 if i%2 else -.6);tube(E,'bgx',SH(curve([q[:3],(q[0]+math.cos(b)*70,q[1]+math.sin(b)*70,q[2]+12),(q[0]+math.cos(b)*150,q[1]+math.sin(b)*150,q[2]+22)],4)),[q[3]*.7*(1-.1*k) for k in range(9)],7,.05)
    # 树冠：地图上的八十四大团，每团又分小团
    N=84;gp=BT()['gaps'];lim=99999 if far else 1000;cnt=0;cx,cy,cz=E['cam'][0],E['cam'][1],E['cam'][2]+H(*E['cam'][:2]) if not far else E['cam'][2]
    for i in range(N):
        f=math.sqrt((i+.5)/N);a=i*2.39996;Rm=reach(a)*.925*f;bx,by=x+math.cos(a)*Rm,y+math.sin(a)*Rm;br=128+88*hsh(i,61)-14*f
        for j in range(46):
            q=math.sqrt((j+.4)/46);c=j*2.39996+i;px,py=bx+math.cos(c)*q*br,by+math.sin(c)*q*br;D=math.hypot(px-cx,py-cy)
            if D>lim or any(math.hypot(u-px,v-py)<w for u,v,w in gp):continue
            fr=min(1,math.hypot(px-x,py-y)/reach(math.atan2(py-y,px-x)));r=(21+15*hsh(i,j+170))*1.25;kd='lfx%d'%((i*5+j*3)%7%3)
            if far:pz=zg+crownz(fr)*.86+(1-q*q)*78-20+(hsh(i,8)-.5)*70+hsh(j,i)*12;leafs(E,kd,px,py,pz,r*1.15,150,i*50+j);j%3==0 and leafs(E,'lfx2',px,py,zg+under(fr)+46,r*1.3,200,i*50+j+7)
            else:pz=zg+under(fr)+52+hsh(i,j+9)*22+(hsh(i,5)-.5)*60-30*q*q;leafs(E,kd,px,py,pz,r*1.2,max(34,D/6),i*50+j)
            cnt+=1
    print('树冠',cnt)
    for u,v,w in BT()['pill']:          # 气根：从大枝垂下来，落地长成新的树干
        D=E['dc'](u,v);big=math.hypot(u+464,v+527)<230;w=w*.5 if big else .5+w*.12          # 只有气根林那一片落地长粗了，其他还垂在半空
        if D<1100 or far:
            h0=H(u,v);h=zg+under(min(1,math.hypot(u-x,v-y)/reach(math.atan2(v-y,u-x))))+30-h0;tube(E,'bk%d'%(int(w*7)%3) if D<300 else 'bg0',[(u+math.sin(t*5+u)*w*.5*(t>0),v+math.cos(t*4+v)*w*.5*(t>0),h0-1+h*t) for t in[(0 if big else .30+.45*((u*7+v*3)%97)/97)*(1-k/9)+k/9 for k in range(10)]],[w*(2.0 if k==0 else 1.05 if k<8 else 1.5) if big else w*(.15+.85*k/9) for k in range(10)],22 if D<120 else 10,.10,u)
    for i in range(0 if far else 190):          # 垂下来的光藤，挂得有长有短
        a=R.uniform(0,6.28);r=60+300*R.random()**.8;px,py=x+math.cos(a)*r,y+math.sin(a)*r;zt=zg+under(r/1450)+14;L=R.uniform(25,85)
        tube(E,'vn',[(px,py,zt),(px+1,py+.7,zt-L*.5),(px,py+1,zt-L)],.22,4)
        for k in range(int(L/5)):E['ball']('gloL' if k%3 else 'gloT',(px+.4,py+.5,zt-3-k*5),.42,1.2,6);k%2==0 and glow(E,px,py,zt-3-k*5,4.5,.30 if NI else .10)
def wide(E):          # 远看用的地形和外面的林子
    import tk
    from PIL import Image
    Image.MAX_IMAGE_PIXELS=None;a=np.array(Image.open('/tmp/nw/x/高度图_16位.png'))/50.-200;C=E['C'];OX,OY=E['OX'],E['OY'];s=4;b=a[::s,::s];X=np.arange(b.shape[1])*6*s+3-OX;Y=np.arange(b.shape[0])*6*s+3-OY;ii=(abs(X)<9000);jj=(abs(Y)<9000)
    Z=b[jj][:,ii]-1.5;X,Y=X[ii],Y[jj];Z=np.where((abs(X)[None]<560)&(abs(Y)[:,None]<560),Z-6,Z);tk.grid('grf',X,Y,Z,mtl='grf');E['face']('wtr',[(-9000,9000,0),(9000,9000,0),(9000,-9000,0),(-9000,-9000,0)],None)
    r=random.Random(2);cx,cy=E['cam'][:2];tx,ty=C.V[C.V_][1][:2];L=math.hypot(tx-cx,ty-cy);ux,uy=(tx-cx)/L,(ty-cy)/L;out=BT()['out'];n=0;hh=lambda x,y:a[min(a.shape[0]-1,max(0,int((y+OY)/6))),min(a.shape[1]-1,max(0,int((x+OX)/6)))]
    d=60
    while d<L+2600:
        st=max(15,d*.016);w=d*.86;k=-w
        while k<w:
            x,y=cx+ux*d-uy*(k+r.uniform(-.4,.4)*st)+ux*r.uniform(-.4,.4)*st,cy+uy*d+ux*k+uy*r.uniform(-.4,.4)*st;k+=st
            q=math.hypot(x-GX,y-GY)/reach(math.atan2(y-GY,x-GX));h=hh(x,y)
            if h<1.5 or q<.40 or(q<.93 and r.random()>(q-.40)*1.5):continue
            rr=st*.62*r.uniform(.8,1.25);leafs(E,LK[r.choice((0,0,1,2))],x,y,h+11+rr*.35,rr,150 if d<700 else 200,n);n+=1
        d+=st*.88
    print('外面的树',n)
def home(E,q):           # 树屋：树干是墙，根中间是门，上面一圈编出来的屋，旁边挂着花苞一样的小屋
    x,y,z=q['x'],q['y'],E['H'](q['x'],q['y']);D=E['dc'](x,y);sd=q['id'];R=random.Random(sd);near=D<62;mid=D<170;NI=E['C'].DARK;w=min(q['w'],q['d']);r=w*.30;big=w>13;HT=(25 if not big else 33)+R.uniform(-2,3);a0=q['a']+math.pi/2;lean=(R.uniform(-1.6,1.6),R.uniform(-1.6,1.6))
    top=bark(E,x,y,z,r,HT*.86,sd,D,lean,9 if D<120 else 6,near,1.75);ax=lambda u:(x+lean[0]*(u/(HT*.86))**1.4,y+lean[1]*(u/(HT*.86))**1.4)
    for g in range(10 if not big else 13):
        a=g*2.4;o=0 if g<2 else R.uniform(4,8.4)*(1.25 if big else 1);h=top[2]+(3.5-g*2.0 if g<2 else R.uniform(-4.5,2.5));p=(top[0]+math.cos(a)*o,top[1]+math.sin(a)*o,h);leafs(E,'lfb' if g%4 else 'lfe',*p,R.uniform(4.2,6.0)*(1.2 if big else 1),max(22,D*.8),sd*9+g)
        if g>1 and D<200:tube(E,'bk%d'%(sd%3),curve([(*ax(HT*.55),z+HT*.58),((x+p[0])/2,(y+p[1])/2,h-2.6),p],3),[r*.34*(1-.8*j/6) for j in range(7)],7)
    if not mid and not NI and D>260:return
    ca,sa=math.cos(a0),math.sin(a0);G='gloW' if NI else 'gw0'
    # 门：两条根弯过来合在一起，上面一排大叶子
    ro=r*1.62;dz=E['H'](x+ca*ro,y+sa*ro)-z;fr=lambda u,v,h:(x+ca*v-sa*u,y+sa*v+ca*u,z+dz+h)
    A=[(math.cos(math.pi*i/10)*-1.0,1.35+1.15*math.sin(math.pi*i/10)) for i in range(11)];poly=[fr(-1.0,ro+.02,-.2)]+[fr(u,ro+.02-.12*(h-1.35),h) for u,h in A]+[fr(1.0,ro+.02,-.2)];E['face']('gloW' if NI else 'dkw',poly[::-1],None);E['face']('gloW' if NI else 'dkw',poly,None)
    for e in(-1,1):tube(E,'bk%d'%((sd+1)%3),curve([fr(e*2.1,ro+.9,-.3),fr(e*1.35,ro+.35,.7),fr(e*1.2,ro+.12,1.7),fr(e*.55,ro+.05,2.75),fr(-e*.35,ro-.05,3.2)],4),[.42,.40,.36,.33,.30,.28,.26,.24,.22,.2,.18,.16,.14,.12,.1,.08,.06],8,.08)
    if D<140:
        for i in range(7):u=-1.75+i*.58;c=fr(u,ro-.25,3.05-.16*abs(u));petal(E,'lv%d'%(i%3),c,a0+u*.12,0,.25,1.55,-.35,.42,.2,4,'lv%d'%((i+1)%3))
        for e in(-1,1):p=fr(e*1.7,ro+.9,2.55);tube(E,'bk1',curve([fr(e*1.3,ro+.2,2.2),fr(e*1.5,ro+.6,2.8),p],3),.045,5);fruit(E,p,.35,.15)
        E['cyl']('bk0',fr(2.6,ro+1.5,-.3),fr(2.6,ro+1.5,.5),.42,12,.38);E['cyl']('wv1',fr(2.6,ro+1.5,.5),fr(2.6,ro+1.5,.52),.36,12)       # 换东西的树桩
    # 圆窗开在树节上
    for i in range(7 if not big else 11):
        a=a0+(.9+i*.95)*(1 if sd%2 else -1);h=2.0+i*(1.05 if not big else 1.35);rr=r*(.62+.38*(1-h/(HT*.86))+.75*math.exp(-h/(r*1.15)))*1.03;cx,cy=ax(h);s=.34+.12*(i%3);n=12;c=(cx+math.cos(a)*rr,cy+math.sin(a)*rr);g=lambda t,k,o:(c[0]+math.cos(a)*o-math.sin(a)*math.cos(t)*s*k,c[1]+math.sin(a)*o+math.cos(a)*math.cos(t)*s*k,z+h+math.sin(t)*s*k*1.12);P=[g(math.tau*j/n,1,.06) for j in range(n)];E['face'](G if (i*7+sd)%5 else 'gls0',P,None);E['face'](G if (i*7+sd)%5 else 'gls0',P[::-1],None);tube(E,'bk%d'%((sd+1)%3),[g(math.tau*j/n,1.12,.05) for j in range(n+1)],.10,5)
    # 绕着树的根楼梯
    if D<150:
        N=26;z1=8.6 if not big else 10.5
        for i in range(N):
            t=i/N;a=a0+.75+t*4.6;h=.3+t*(z1-.4);rr=r*(.62+.38*(1-h/(HT*.86))+.75*math.exp(-h/(r*1.15)));cx,cy=ax(h);p=lambda d,k=0:(cx+math.cos(a)*(rr+d),cy+math.sin(a)*(rr+d),z+h+k);tube(E,'bk%d'%(i%2),[p(-.2),p(.7,.03),p(1.25,.12)],[.15,.13,.07],5)
            if i%3==0 and near:E['ball']('ms0',p(.8,.14),.2,.5,7);
            if i%5==0:E['ball']('gloL' if NI else 'ms1',p(1.2,.22),.07,1,6);NI and glow(E,*p(1.2,.22),.9,.3)
    # 上面一圈屋
    z1=8.8 if not big else 10.8;cx,cy=ax(z1+1.5);r1=r*1.02+(1.55 if not big else 2.1);h1=2.7;n=16
    tube(E,'bk1',[(cx+math.cos(t)*(r1+.95),cy+math.sin(t)*(r1+.95),z+z1-.05) for t in np.linspace(0,math.tau,25)],.2,6)
    for j in range(24):a=math.tau*j/24;b=a+math.tau/24;E['face']('wv0',[(cx,cy,z+z1+.05),(cx+math.cos(a)*(r1+.95),cy+math.sin(a)*(r1+.95),z+z1+.05),(cx+math.cos(b)*(r1+.95),cy+math.sin(b)*(r1+.95),z+z1+.05)],None);E['face']('bk1',[(cx,cy,z+z1-.12),(cx+math.cos(b)*(r1+.95),cy+math.sin(b)*(r1+.95),z+z1-.12),(cx+math.cos(a)*(r1+.95),cy+math.sin(a)*(r1+.95),z+z1-.12)],None)
    for j in range(8):a=math.tau*j/8+.2;tube(E,'bk%d'%(sd%3),curve([(cx+math.cos(a)*r*.7,cy+math.sin(a)*r*.7,z+z1-3.4),(cx+math.cos(a)*r1*.8,cy+math.sin(a)*r1*.8,z+z1-1.5),(cx+math.cos(a)*(r1+.8),cy+math.sin(a)*(r1+.8),z+z1-.1)],3),[.3,.27,.24,.2,.17,.14,.12],6)
    for j in range(n):
        a,b=math.tau*j/n,math.tau*(j+1)/n;p=lambda t,k,h:(cx+math.cos(t)*r1*k,cy+math.sin(t)*r1*k,z+z1+h);m='wv%d'%(j%2);wi=(j+sd)%4 in(1,2)
        E['face'](m,[p(a,1,0),p(a,1.04,.9),p(b,1.04,.9),p(b,1,0)][::-1],None,True);E['face']((G if wi else m),[p(a,1.04,.9),p(a,1.02,2.1),p(b,1.02,2.1),p(b,1.04,.9)][::-1],None,True);E['face'](m,[p(a,1.02,2.1),p(a,.98,h1),p(b,.98,h1),p(b,1.02,2.1)][::-1],None,True)
        if D<150:tube(E,'bk%d'%(j%2),[p(a,1.03,0),p(a+.06,1.08,1.2),p(a,1.02,h1)],.09,5);tube(E,'bk1',[p(a,1.33,.05),p(a+.03,1.36,.5),p(a,1.33,.95)],.045,4)
    tube(E,'vn',[(cx+math.cos(t)*r1*1.33,cy+math.sin(t)*r1*1.33,z+z1+.95+.05*math.sin(t*9)) for t in np.linspace(0,math.tau,33)],.06,5)
    leafroof(E,(cx,cy,z+z1+h1-.55),r1*1.45,4.6 if not big else 6.0,sd,5,14 if near else 10)
    if D<140:[fruit(E,(cx+math.cos(a)*r1*1.36,cy+math.sin(a)*r1*1.36,z+z1+h1-.55),.35+.3*(i%2),.12) for i,a in enumerate(np.linspace(.3,6.3,7)[:-1])]
    if NI:glow(E,cx,cy,z+z1+1.4,r1*2.4,.26,'#ffd98a')
    # 花苞小屋
    for i in range(1+sd%3 if not big else 4):
        a=a0+1.9+i*2.15+R.uniform(-.3,.3);d=r+R.uniform(3.2,4.6);h=5.2+i*2.9 if i%2==0 else 12.4+i*.7;p=(x+math.cos(a)*d,y+math.sin(a)*d,z+h);s=R.uniform(1.45,1.95);pod(E,p,s,s*2.35,sd+i,near,1 if (sd+i)%7 else 0);cx,cy=ax(h);tube(E,'bk%d'%(sd%3),curve([(cx+math.cos(a)*r*.6,cy+math.sin(a)*r*.6,z+h-2.2),(cx+math.cos(a)*d*.62,cy+math.sin(a)*d*.62,z+h-1.0),(p[0],p[1],p[2]+.1)],4),[.5,.48,.45,.42,.4,.37,.35,.3,.25],8);tube(E,'bk%d'%(sd%3),curve([(cx+math.cos(a)*r*.6,cy+math.sin(a)*r*.6,z+h+4.6),(cx+math.cos(a)*d*.7,cy+math.sin(a)*d*.7,z+h+s*2.9),(p[0],p[1],p[2]+s*2.3)],4),[.3,.29,.28,.26,.24,.2,.17,.13,.1],6)
def ropes(E):          # 树和树之间的藤桥
    for g,p in E['R']['线状物']:
        if p['kind']!='rope':continue
        a,b=g.coords[0],g.coords[-1];a=(a[0]-E['OX'],a[1]-E['OY']);b=(b[0]-E['OX'],b[1]-E['OY']);D=E['dc']((a[0]+b[0])/2,(a[1]+b[1])/2)
        if D>260:continue
        L=math.dist(a,b);z0,z1=E['H'](*a)+8.8,E['H'](*b)+8.8;sg=L*.055;n=max(6,int(L/(.55 if D<70 else 1.6)));dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L;nx,ny=-dy*.75,dx*.75;Z=lambda t:z0+(z1-z0)*t-4*sg*t*(1-t);P=lambda t,s,h:(a[0]+dx*L*t+nx*s,a[1]+dy*L*t+ny*s,Z(t)+h)
        for i in range(n):t,u=i/n,(i+.78)/n;E['face']('wv%d'%(i%2),[P(t+.1/L,-1-.13*(i*7%5)/4,0),P(t,1+.13*(i*3%5)/4,0),P(u-.13*(i*5%4)/L,1+.13*(i*3%5)/4,0),P(u,-1-.13*(i*7%5)/4,0)],None);E['face']('bk1',[P(t,-1,-.03),P(u,-1,-.03),P(u,1,-.03),P(t,1,-.03)],None)
        for s in(-1,1):
            tube(E,'vn',[P(i/16,s*1.08,1.0+.08*math.sin(i*2)) for i in range(17)],.055,5);tube(E,'bk1',[P(i/16,s,0) for i in range(17)],.06,5)
            for i in range(0,n,2 if D<70 else 1):t=i/n;E['cyl']('vn',P(t,s,0),P(t,s*1.08,1.0),.018,3)
            for i in range(1,int(L/5)):t=i*5/L;p_=P(t,s*1.08,.95);E['ball']('gloL',(p_[0],p_[1],p_[2]-.15),.09,1.2,7);glow(E,*p_,.9,.32 if E['C'].DARK else .1)
def pool(E):          # 萤光池：古树的根横在水里，把一池水拦成几层
    from shapely.geometry import box,LineString,MultiPolygon
    from shapely.ops import unary_union,linemerge
    OX,OY=E['OX'],E['OY'];H=E['H'];C=E['C']
    g=[g for g,p in E['R']['地块'] if p['kind']=='glowpool'][0].buffer(0);x0,y0,x1,y1=g.bounds;s=2.0;ST=2.2;CE={}
    for i in range(int((x1-x0)/s)+1):
        for j in range(int((y1-y0)/s)+1):
            a,b=x0+i*s,y0+j*s;u,v=a+s/2-OX,b+s/2-OY;k=int(math.floor((C.HP(u,v)-91.4+1.5*math.sin(u*.105+1)*math.cos(v*.083)+.6*math.sin(v*.21+u*.05))/ST));CE.setdefault(k,[]).append(box(a,b,a+s+.01,b+s+.01))
    BA={k:unary_union(v).buffer(4).buffer(-8).buffer(4).simplify(.8).intersection(g) for k,v in CE.items()};ks=sorted(BA);low=ks[0];LV={}
    import gx
    done=None
    for k in ks[::-1]:
        z=91.4+ST*k+1.75;LV[k]=z;w=BA[k].buffer(1.6).intersection(g.buffer(.6))
        if done is not None:w=w.difference(done)
        gx.sheet(E,w,lambda a,b,z=z:z,8,420)
    R=random.Random(8);roots=[]
    for k in ks:
        nb=BA.get(k-1);edge=BA[k].boundary.intersection(nb.buffer(4)) if nb is not None else None
        me=linemerge(edge) if edge is not None and edge.geom_type=='MultiLineString' else edge
        for ln in ([] if me is None else list(getattr(me,'geoms',[me]))):
            if ln.geom_type!='LineString' or ln.length<5:continue
            m=max(4,int(ln.length/5));P=[(p.x-OX,p.y-OY) for p in[ln.interpolate(i/m,normalized=True) for i in range(m+1)]];z=LV[k];Q=curve([(a+R.uniform(-.6,.6),b+R.uniform(-.6,.6),z+.05+R.uniform(-.1,.25)) for a,b in P],4);tube(E,'bg%d'%(k%2),Q,[.95+.3*math.sin(i*.5+k) for i in range(len(Q))],10,.10,k)
            tube(E,'bg%d'%((k+1)%2),[(q[0]-.7,q[1],q[2]-.75+.3*math.sin(i*.7)) for i,q in enumerate(Q)],.6,8,.08);tube(E,'bk1',[(q[0]-1.1,q[1]+.2,q[2]-1.55) for q in Q],.7,7,.08)
            for i,q in enumerate(Q):
                if i%2==0:E['ball']('ms%d'%(i//2%2),(q[0],q[1],q[2]+.85),R.uniform(.6,1.1),.35,8)
                if i%7==3 and E['dc'](q[0],q[1])<230:          # 从根上流下去的小水
                    for t in range(5):E['ball']('fal',(q[0]-1.25-.12*t,q[1]+.1*t,q[2]+.35-.42*t),.36,1.1,7)
                    glow(E,q[0]-1.8,q[1],q[2]-1.4,1.8,.25)
    RG=[(p[0]-OX,p[1]-OY) for p in[tuple(g.exterior.interpolate(t).coords[0]) for t in np.arange(0,g.exterior.length,2.6)]]
    for i,(a,b) in enumerate(RG):
        if E['dc'](a,b)<200:
            h=max(C.HP(a,b),LVZ(E,a,b)-.3);E['ball']('ms%d'%(i%2) if i%3 else 'rk',(a+R.uniform(-1,1),b+R.uniform(-1,1),h+R.uniform(-.2,.2)),R.uniform(.6,1.5),.6,9)
    for i in range(190):          # 水里的光点
        a,b=R.uniform(x0,x1),R.uniform(y0,y1)
        from shapely.geometry import Point
        if not g.buffer(-2).contains(Point(a,b)):continue
        k=[k for k in ks if BA[k].contains(Point(a,b))]
        if not k:continue
        z=LV[k[0]];glow(E,a-OX,b-OY,z+R.uniform(.2,4)*(i%2),R.uniform(.5,1.3),.8 if C.DARK else .22,R.choice(['#a8ffd8','#e4ffa8','#9fe8ff']))
    return LV,BA
def fern(E,x,y,z,s,sd,near):
    R=random.Random(sd);n=9 if near else 6
    for i in range(n):
        a=math.tau*i/n+R.uniform(-.3,.3);L=s*R.uniform(.8,1.2);m='lgf' if i%2 else 'lgg';P=[(L*t,L*(1.05*t-1.0*t*t*1.15),.17*s*math.sin(math.pi*min(1,.12+t*.88))) for t in[j/5 for j in range(6)]];ca,sa=math.cos(a),math.sin(a)
        for (r,h,w),(q,k,v) in zip(P,P[1:]):
            for e in(-1,1):E['face'](m,[(x+ca*r,y+sa*r,z+h),(x+ca*q,y+sa*q,z+k),(x+ca*q-sa*v*e,y+sa*q+ca*v*e,z+k-.05*s),(x+ca*r-sa*w*e,y+sa*r+ca*w*e,z+h-.05*s)],None)
def shroom(E,x,y,z,s,sd,g=True):
    R=random.Random(sd);tube(E,'mst',curve([(x,y,z-.1),(x+.06*s,y,z+.4*s),(x+.02*s,y+.05*s,z+.85*s)],3),[.10*s]*7,7);n=12
    P=[(.0,1.12),(.28,1.06),(.5,.9),(.6,.72)]
    for (r,h),(q,k) in zip(P,P[1:]):
        for j in range(n):a,b=math.tau*j/n,math.tau*(j+1)/n;f=lambda t,u,v:(x+math.cos(t)*u*s,y+math.sin(t)*u*s,z+v*s);E['face']('gloT' if g and E['C'].DARK else 'cap',[f(a,r,h),f(a,q,k),f(b,q,k),f(b,r,h)][::-1],None,True)
    g and glow(E,x,y,z+.7*s,1.6*s,.42 if E['C'].DARK else .12,'#9fffe0')
def leaflamp(E,x,y,z,sd):          # 弯弯的蕨茎，尖上垂着一颗果子
    a=random.Random(sd).uniform(0,6.28);c,s=math.cos(a),math.sin(a);Q=curve([(x,y,z-.2),(x+c*.1,y+s*.1,z+1.5),(x+c*.55,y+s*.55,z+2.6),(x+c*1.2,y+s*1.2,z+2.55),(x+c*1.35,y+s*1.35,z+2.15)],4);tube(E,'vn',Q,[.09-.004*i for i in range(len(Q))],6);[petal(E,'lv%d'%(i%3),Q[4+i*3],a+(1.6 if i%2 else -1.6),0,0,.6,-.1,.16) for i in range(4)];fruit(E,Q[-1],.12,.2);E['C'].DARK and E['lamp']((Q[-1][0],Q[-1][1],Q[-1][2]-.5),45,'#d8ff9a',.3)
def LVZ(E,x,y):h=E['C'].HP(x,y);return 91.4+2.2*math.floor((h-91.4+1.5*math.sin(x*.105+1)*math.cos(y*.083)+.6*math.sin(y*.21+x*.05))/2.2)+1.75 if -6<x<83 and 83<y<202 else h+.25

def stones(E,n):          # 路是走出来的，石头是河里捡来的，大小不一
    L=E['SL'][n];w=E['W'][n]/2;r=random.Random(9)
    from streets import nm
    t=0
    while t<L.length:
        x,y,a,b=nm(L,t);D=E['dc'](x,y);t+=.42 if D<60 else 1.2
        if D>150:continue
        for k in range(2):
            o=r.uniform(-w,w)*.92;p,q=x-b*o+r.uniform(-.2,.2),y+a*o;s=r.uniform(.16,.46);E['ball']('rs%d'%r.randrange(3),(p,q,E['H'](p,q)+.02),s,.28,9 if D<40 else 6)
            if E['C'].DARK and r.random()<.10:e=r.choice((-1,1));p,q=x-b*e*w*1.05,y+a*e*w*1.05;E['ball']('gloL',(p,q,E['H'](p,q)+.05),.14,.6,7);glow(E,p,q,E['H'](p,q)+.15,1.5,.42)

def oversteps(E):          # 小路碰到大树根，就用木阶翻过去，跟地图一样
    from streets import nm
    rt=[(w/2,a,b) for _,q in _roots() for a,b,w in curve([(a,b,w) for a,b,w in q],3)];A=np.array([(a,b,r_) for r_,a,b in rt])
    for n,L in E['SL'].items():
        if n=='环林公路':continue
        t=0
        while t<L.length:
            x,y,a,b=nm(L,t);t+=.55
            if E['dc'](x,y)>170:continue
            d=np.hypot(A[:,0]-x,A[:,1]-y);h=np.where(d<A[:,2]*1.02,np.sqrt(np.maximum(0,(A[:,2]*1.02)**2-d**2))-.28*A[:,2],-9).max()
            if h<.25:continue
            z=E['H'](x,y)+h+.12;w=E['W'][n]/2;tube(E,'wv%d'%(int(t*3)%2),[(x+b*w,y-a*w,z),(x,y,z+.05),(x-b*w,y+a*w,z)],.24,5)
            if int(t/.55)%5==0:
                for e in(-1,1):E['cyl']('vn',(x+b*w*e,y-a*w*e,z-.3),(x+b*w*e,y-a*w*e,z+1.0),.06,5);E['ball']('gloL',(x+b*w*e,y-a*w*e,z+1.1),.12,1.2,7);glow(E,x+b*w*e,y-a*w*e,z+1.1,1.1,.4 if E['C'].DARK else .1)
