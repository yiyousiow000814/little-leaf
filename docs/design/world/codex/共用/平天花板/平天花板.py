# 平石膏天花板、平木板天花板，按房间大小自动生成。只要 numpy，不用 Blender。单位米；x、y 是平面，z 往上，地板 z=0
#   from 平天花板 import *
#   R=room([(0,0),(4.2,0),(4.2,3.6),(0,3.6)], h=2.60, lamps=[(2.1,1.8)], pipes=[(3.9,3.3,.07)], notches=[[(1.2,3.6),(1.2,3.2),(2.2,3.2),(2.2,3.6)]])
#   木房子用 boards(...)，别的参数一样；灯放哪里用 lamp(房间,净高)；枫林城的纸灯 paper_lamp(那一户的 灯, 长短)
#   write_glb('顶_客厅.glb',R)        # 或 R['V'],R['F'],R['N'],R['UV'],R['C'] 自己拿去用
# 轮廓：墙面里面这一圈，逆时针，可以有缺角；notches：一直到顶、贴着墙的东西（烟道、柜子），从墙上开始、逆时针走进屋里再回到墙上；不贴墙的烟管放 pipes
import math,json,struct
import numpy as np
COLOR='#f9f4e8';ROUGH=.92;TEX=1.9          # 石膏本色；粗糙；一张抹痕图几米
CORNICE=.062;ROSE=.118;ROSE_H=.0225        # 线脚离墙和往下都是这么多；灯座半径；灯座厚（灯的挂点 = h-.0215，绳子照这个剪短）
_t=np.linspace(.18,math.pi/2,7)
PROFILE=[(-.004,-.062),(.006,-.062),(.009,-.060),(.0102,-.056),(.0102,-.050),(.015,-.0475)]+[(.053-.038*math.cos(t),-.0475+.0355*math.sin(t)) for t in _t]+[(.059,-.0115),(.0625,-.009),(.064,-.005),(.064,.004)]
ROSE_P=[(.118,.002),(.118,-.006),(.1165,-.0095),(.112,-.011),(.096,-.0115),(.092,-.0125),(.089,-.016),(.080,-.0205),(.066,-.0225),(0,-.0225)][::-1]
def collar(q):return [(q+.038,.002),(q+.038,-.008),(q+.036,-.012),(q+.030,-.0145),(q+.006,-.0165),(q-.004,-.0165)][::-1]       # 烟管的套圈，q=烟管半径
def profile(size=CORNICE):k=size/CORNICE;return [(d*k if d>0 else d,z*k if z<0 else z) for d,z in PROFILE]
def clean(P):       # 去掉重复的点和在一条直线上的点
    P=[np.array(p,float) for p in P];Q=[]
    for p in P:
        if not Q or np.linalg.norm(p-Q[-1])>1e-4:Q.append(p)
    if np.linalg.norm(Q[0]-Q[-1])<1e-4:Q.pop()
    cr=lambda a,b:a[0]*b[1]-a[1]*b[0]
    Q=[q for i,q in enumerate(Q) if abs(cr(q-Q[i-1],Q[(i+1)%len(Q)]-q))>1e-7]
    if sum(cr(Q[i-1],Q[i]) for i in range(len(Q)))<0:Q=Q[::-1]
    return Q
def put_notch(P,n):       # 把贴墙的东西接进轮廓
    P=clean(P);n=[np.array(q,float) for q in n]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];t=(b-a)/np.linalg.norm(b-a);m=np.array([-t[1],t[0]]);L=np.linalg.norm(b-a);d=[(q-a)@m for q in n];u=[(q-a)@t for q in n]
        if min(d)<.09 and min(d)>-.5 and min(u)>-.02 and max(u)<L+.02 and max(d)>.03:
            if u[0]>u[-1]:n,d,u=n[::-1],d[::-1],u[::-1]
            k=[j for j in range(len(n)) if d[j]>.03];c=[a+t*u[k[0]]]+[n[j] for j in k]+[a+t*u[k[-1]]];return clean(P[:i+1]+c+P[i+1:])
    raise ValueError('这个东西没有贴着哪一面墙：%s'%[q.round(2).tolist() for q in n])
def sweep(P,pr,h):       # 线脚沿轮廓走一圈，转角斜接。回传 点, 四边形
    P=clean(P);n=len(P);V=[];m=len(pr)
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n];t1=(b-a)/np.linalg.norm(b-a);t2=(c-b)/np.linalg.norm(c-b);n1=np.array([-t1[1],t1[0]]);n2=np.array([-t2[1],t2[0]]);k=(n1+n2)/max(.25,1+n1@n2);V+=[(*(b+k*d),h+z) for d,z in pr]
    return V,[(i*m+j+1,((i+1)%n)*m+j+1,((i+1)%n)*m+j,i*m+j) for i in range(n) for j in range(m-1)]
def inside(P,x,y):
    r=np.zeros(np.shape(x),bool)
    for i in range(len(P)):
        a,b=P[i-1],P[i]
        if abs(a[1]-b[1])>1e-9:r^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return r
def wall_dist(P,x,y):
    d=np.full(np.shape(x),9.)
    for i in range(len(P)):a,b=P[i-1],P[i];t=b-a;u=np.clip(((x-a[0])*t[0]+(y-a[1])*t[1])/(t@t),0,1);d=np.minimum(d,np.hypot(x-a[0]-u*t[0],y-a[1]-u*t[1]))
    return d
class Mesh:       # 每个面自己的点；夹角小的连着算法线
    def __init__(s):s.V=[];s.F=[];s.N=[];s.UV=[]
    def add(s,v,f,smooth=40,uv=None):
        v=np.array(v,float);fs=[q for q in f if len(set(q))>2];fn=[]
        for q in fs:
            e=np.zeros(3)
            for i in range(len(q)):e+=np.cross(v[q[i-1]],v[q[i]])
            fn.append(e/max(np.linalg.norm(e),1e-12))
        at={}
        for i,q in enumerate(fs):
            for j in q:at.setdefault(j,[]).append(i)
        for i,q in enumerate(fs):
            b=len(s.V)
            for j in q:
                n=sum(fn[k] for k in at[j] if fn[k]@fn[i]>math.cos(math.radians(smooth)));n=n/max(np.linalg.norm(n),1e-12);s.V.append(v[j]);s.N.append(n)
                if uv:s.UV.append(uv(v[j]))
                else:ax=int(np.argmax(abs(fn[i])));o=[k for k in range(3) if k!=ax];s.UV.append((v[j][o[0]]/TEX,v[j][o[1]]/TEX))
            s.F.extend((b,b+k,b+k+1) for k in range(1,len(q)-1))
def spin(x,y,h,pr,s=56):       # 车圆的东西；pr 从里往外、从下往上
    m=len(pr);v=[(x+r*math.cos(2*math.pi*i/s),y+r*math.sin(2*math.pi*i/s),h+z) for i in range(s) for r,z in pr];return v,[tuple((i*m+j,i*m+j+1,((i+1)%s)*m+j+1,((i+1)%s)*m+j)[::-1]) if pr[j][0]>1e-6 else (((i+1)%s)*m+j+1,i*m+j+1,i*m+j) for i in range(s) for j in range(m-1)]
def room(outline,h=2.60,lamps=(),pipes=(),notches=(),size=CORNICE,shadow=.16):       # 平石膏
    P=clean(outline)
    for n in notches:P=put_notch(P,n)
    M=Mesh();V,F,N,UV,add=M.V,M.F,M.N,M.UV,M.add
    # 板：每 15 厘米一格，靠墙一圈细；边藏在线脚后面
    x0,y0=np.min(P,0);x1,y1=np.max(P,0);e=np.array([0,.066,.10,.15,.22])*max(1,size/CORNICE)
    def line(a,b,cs):
        L=set()
        for c in cs:L|={c,*[c+q for q in e],*[c-q for q in e]}
        L|=set(np.linspace(a,b,max(2,int((b-a)/.15)+1)));L=sorted(q for q in L if a-1e-9<=q<=b+1e-9);K=[L[0]]
        for q in L[1:]:
            if q-K[-1]>.004:K.append(q)
        K[-1]=b;return K
    X=line(x0,x1,[p[0] for p in P]);Y=line(y0,y1,[p[1] for p in P]);v=[(x,y,h) for x in X for y in Y];ny=len(Y);f=[]
    for i in range(len(X)-1):
        cx=np.full(ny-1,(X[i]+X[i+1])/2);cy=(np.array(Y[:-1])+Y[1:])/2;ok=inside(P,cx,cy)|(wall_dist(P,cx,cy)<size*.9)
        f+=[((i+1)*ny+j,i*ny+j,i*ny+j+1,(i+1)*ny+j+1) for j in range(ny-1) if ok[j]]
    add(v,f);nb=len(V);add(*sweep(P,profile(size),h));nc=len(V)
    for x,y,pr in [(x,y,ROSE_P) for x,y in lamps]+[(x,y,collar(q)) for x,y,q in pipes]:
        add(*spin(x,y,h,pr))
    V=np.array(V);d=wall_dist(P,V[:,0],V[:,1]);q=shadow*np.exp(-np.maximum(d-size*.6,0)/.13);q[nc:]=0;q[nb:nc]=shadow*(.55+.45*np.clip((h-V[nb:nc,2])/size,0,1))       # 墙边一圈淡淡的影子
    C=np.stack([1-q,1-1.05*q,1-.97*q],1);return dict(V=V,F=np.array(F,int),N=np.array(N),UV=np.array(UV),C=C,outline=[p.round(4).tolist() for p in P],h=h)
BOARD='#b8926a';PLANK=.165;WTEX=1.6          # 浅木板本色；板宽；一张木纹几米（木纹顺着 u）
STRIP=[(-.004,-.022),(.012,-.021),(.022,-.015),(.0265,-.0095),(.028,-.005),(.028,.004)]          # 墙边的压边条：离墙 28、往下 22 毫米
BASE_P=[(.078,.002),(.078,-.008),(.072,-.014),(.056,-.018),(.022,-.022),(.016,-.034),(.006,-.040),(0,-.040)][::-1]          # 木灯座：直径 156 毫米，灯绳从 h-.040 出来
def boards(outline,h=2.35,lamps=(),pipes=(),notches=(),holes=(),along='y',width=PLANK,shadow=.16,seed=1):       # 平木板，没有梁。板顺着 along 走；holes：楼梯口、光井，每个一圈点
    P=clean(outline)
    for n in notches:P=put_notch(P,n)
    S=(lambda p:np.array([p[1],p[0]])) if along=='x' else (lambda p:np.array(p,float));O=[S(p) for p in P];H=[[S(p) for p in clean(q)] for q in holes];E=[(q[i-1],q[i]) for q in [O]+H for i in range(len(q))]
    M=Mesh();rd=np.random.default_rng(seed);x0=min(p[0] for p in O);x1=max(p[0] for p in O);n=max(1,round((x1-x0)/width));w=(x1-x0)/n;tone=[];xs=sorted({float(p[0]) for a in E for p in a});up=lambda p:(p[1],p[0],p[2]) if along=='x' else p
    def cross(x,m):return [q[0] for q in sorted(((a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]),a[1]+(b[1]-a[1])*(m-a[0])/(b[0]-a[0])) for a,b in E if min(a[0],b[0])<m<max(a[0],b[0])),key=lambda q:q[1])]
    for i in range(n):
        a,b=x0+i*w,x0+(i+1)*w;g=.0032;K=[a,a+g,a+w/2,b-g,b]+[q for q in xs if a+1e-6<q<b-1e-6];K=sorted(K);K=[K[0]]+[q for k,q in enumerate(K[1:]) if q-K[k]>1e-5];ou,ov=rd.uniform(0,1,2);t=rd.uniform(.955,1.02)
        for c,d in zip(K,K[1:]):
            m=(c+d)/2;L,R=cross(c,m),cross(d,m);z=lambda x:h+.005*max(0,1-min(x-a,b-x)/g)
            for k in range(0,len(L)-1,2):
                l=min(L[k+1]-L[k],R[k+1]-R[k]);e=np.array([.03,.07,.13,.22])/max(l,1e-6);T=sorted({0.,1.,*[q for q in e if q<.45],*[1-q for q in e if q<.45],*np.linspace(0,1,max(2,int(l/.5)+1)).tolist()})
                for p,q in zip(T,T[1:]):
                    v=[(c,L[k]+p*(L[k+1]-L[k]),z(c)),(d,R[k]+p*(R[k+1]-R[k]),z(d)),(d,R[k]+q*(R[k+1]-R[k]),z(d)),(c,L[k]+q*(L[k+1]-L[k]),z(c))];f=(0,3,2,1) if along!='x' else (0,1,2,3);N0=len(M.V)
                    M.add([up(y) for y in v],[f],uv=(lambda y:(y[0]/WTEX+ou,y[1]/WTEX+ov)) if along=='x' else (lambda y:(y[1]/WTEX+ou,y[0]/WTEX+ov)));tone+=[t*(.62 if M.V[y][2]>h+.003 else 1) for y in range(N0,len(M.V))]
    nb=len(M.V);M.add(*sweep(P,STRIP,h))
    for q in holes:M.add(*sweep(clean(q),[(-d,z) for d,z in STRIP][::-1],h))
    nc=len(M.V)
    for x,y,pr in [(x,y,BASE_P) for x,y in lamps]+[(x,y,collar(q)) for x,y,q in pipes]:M.add(*spin(x,y,h,pr))
    V=np.array(M.V);d=wall_dist(P,V[:,0],V[:,1]);q=shadow*np.exp(-np.maximum(d-.02,0)/.13);q[nb:]=0;q[nb:nc]=shadow*.6*np.clip((h-V[nb:nc,2])/.022,0,1);t=np.ones(len(V));t[:nb]=tone
    C=np.stack([(1-q)*t,(1-1.05*q)*t,(1-.97*q)*t],1);return dict(V=V,F=np.array(M.F,int),N=np.array(M.N),UV=np.array(M.UV),C=C,outline=[p.round(4).tolist() for p in P],h=h,color=BOARD,mat='fwoodl')
TABLE=('长饭桌和一排矮凳','饭桌','圆桌和矮凳','矮桌和坐垫','小饭桌','咖啡桌椅','棋桌','大工作台','工作台','货桌','圆几')       # 灯可以挂低的桌子，先写的先用
SMALL=('过道','楼梯口','洗澡间','厕所')       # 这几种房间用小盏的
HIGH,LOW=2.05,1.50       # 下面走人的灯，底不能低过 2.05；桌子上面的可以低到 1.50
def lamp(r,H,hang=.75):       # r：资料里的一间房。回传 (u, v, 灯底离天花板多少, '长'、'短' 或 '小')；储物间这种没有灯的房间不要叫它
    a,b,c,d=r['范围'];best=None
    if any(k in r['名'] for k in SMALL):return round((a+c)/2,2),round((b+d)/2,2),.145,'小'
    for q in r.get('家具',[]):
        if q['东西'] not in TABLE:continue
        x0,y0,x1,y1=q['范围']
        if q['东西']=='圆几' and min(x1-x0,y1-y0)<.70:continue       # 椅子旁边的小几不算
        x,y=(x0+x1)/2,(y0+y1)/2
        if min(x-a,c-x,y-b,d-y)<.55:continue       # 靠着墙的桌子，吊灯不搬过去
        k=(TABLE.index(q['东西']),-(x1-x0)*(y1-y0))
        if best is None or k<best[0]:best=(k,x,y)
    if best and H-hang>=LOW-.021:return round(best[1],2),round(best[2],2),hang,'长'
    if H-hang>=HIGH:return (round(best[1],2),round(best[2],2),hang,'长') if best else (round((a+c)/2,2),round((b+d)/2,2),hang,'长')
    return round((a+c)/2,2),round((b+d)/2,2),.165,'短'
KINDS=('圆筒','木格','六角','圆纸')       # 枫林城四家的纸灯。一户人家用同一家的样子，写在房子资料的 灯 里
SIZES={'长':((.150,.140,.165,.175),-.748,-.432),'短':((.160,.165,.185,.185),-.158,-.020),'小':((.100,.095,.108,.112),-.138,-.018)}       # 四家各自的半径（木格是半边）；纸的底、纸的顶
def paper_lamp(kind='圆筒',size='长'):       # 原点在天花板面上，往下挂。回传 [(材质, 颜色, 网格)]。长：桌子上面，一共 .755；短：贴着天花板，.165；小：过道、洗澡间，.145
    r,z0,z1=SIZES[size];r=r[KINDS.index(kind)];P,W,B,I,L=(Mesh() for _ in range(5));long=size=='长';n={'木格':4,'六角':6}.get(kind,0);tw=.0045 if size=='小' else .0055
    def bar(a,b,w=tw,M=W,k=8,up=None):       # 圆杆；k=4 是方木条
        a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);e=np.cross(t,up if up is not None else ((0,0,1) if abs(t[2])<.9 else (1,0,0)));e/=np.linalg.norm(e);f=np.cross(t,e);o=math.pi/k if k==4 else 0;w=w*1.414 if k==4 else w
        M.add([p+w*(math.cos(q*2*math.pi/k+o)*e+math.sin(q*2*math.pi/k+o)*f) for p in(a,b) for q in range(k)],[(q,(q+1)%k,k+(q+1)%k,k+q) for q in range(k)]+[tuple(range(k))[::-1],tuple(range(k,2*k))],50)
    def ring(r,z,w,M=W,s=32,n=6):       # 弯成圈的细木条
        c=[(r+w*math.cos(q*2*math.pi/n),z+w*math.sin(q*2*math.pi/n)) for q in range(n)];v=[(x*math.cos(2*math.pi*i/s),x*math.sin(2*math.pi*i/s),y) for i in range(s) for x,y in c];M.add(v,[(i*n+j,((i+1)%s)*n+j,((i+1)%s)*n+(j+1)%n,i*n+(j+1)%n) for i in range(s) for j in range(n)],50)
    if kind=='圆筒':
        P.add(*spin(0,0,0,[(r-.005,z0),(r-.0015,z0+.003),(r-.0015,z1)],32))
        for z in((z0,(z0+z1)/2,z1) if long else (z0,z1)):ring(r+.003,z,tw+.001)
        for i in range(8 if size!='小' else 6):q=2*math.pi*i/(8 if size!='小' else 6);u,v=(r+.003)*math.cos(q),(r+.003)*math.sin(q);bar((u,v,z0),(u,v,z1),.004)
        if not long:P.add(*spin(0,0,0,[(0,z0+.006),(r-.002,z0+.006)],32))
    elif n:       # 直边的：木格四边、六角六边
        R=r/math.cos(math.pi/n);c=[(R*math.cos(2*math.pi*(i+.5)/n),R*math.sin(2*math.pi*(i+.5)/n)) for i in range(n)];g=[z0+(z1-z0)*k/3 for k in(1,2)] if long else []
        for i in range(n):
            a,b=np.array(c[i]),np.array(c[(i+1)%n]);o=(a+b)/2;o=o/np.linalg.norm(o);P.add([(*(a-.002*o),z0),(*(b-.002*o),z0),(*(b-.002*o),z1),(*(a-.002*o),z1)],[(0,1,2,3)]);bar((*a,z0-.005),(*a,z1+.004),tw+.002,k=4 if n==4 else 8,up=(*o,0))
            for z in(z0,z1):bar((*a,z),(*b,z),tw+.001,k=4,up=(0,0,1))
            m=(1,2) if n==4 and size!='小' else (1,) if n==4 else ()       # 竖的细条
            for k in m:q=a+(b-a)*k/(len(m)+1)+.001*o;bar((*q,z0),(*q,z1),.0035,k=4,up=(*o,0))
            for z in g:bar((*(a+.001*o),z),(*(b+.001*o),z),.0035,k=4,up=(0,0,1))
        if not long:       # 底也糊纸，下面一个木格
            P.add([(*(np.array(q)*.99),z0+.005) for q in c],[tuple(range(n))[::-1]])
            if n==4:
                for t in((-1/3,1/3) if size!='小' else (0,)):bar((-r,t*r,z0),(r,t*r,z0),.0035,k=4,up=(0,0,1));bar((t*r,-r,z0),(t*r,r,z0),.0035,k=4,up=(0,0,1))
            else:
                for i in range(3):bar((*c[i],z0),(*c[i+3],z0),.0035,k=4,up=(0,0,1))
    else:       # 圆纸：竹圈撑开的纸，长的是扁球，短的是一个浅碗
        m=(z0+z1)/2;h=(z1-z0)/2;pr=[]
        for i in range(17):
            t=-math.pi/2+math.pi*i/16 if long else -math.pi/2+math.pi/2*i/16
            x,z=(r*math.cos(t)**.85 if math.cos(t)>1e-9 else 0,m+h*math.sin(t)) if long else (r*max(math.cos(t),0)**.55,z1+2*h*math.sin(t))
            if not long or .05<=x or i<3:pr.append((max(x,.045 if long else 0),z))
        P.add(*spin(0,0,0,pr,32))
        for k in((3,6,9,12,15,18,21) if long else (8,13,18) if size=='短' else (11,18)):
            t=-math.pi/2+math.pi*k/24 if long else -math.pi/2+math.pi/2*k/24;x,z=(r*math.cos(t)**.85,m+h*math.sin(t)) if long else (r*math.cos(t)**.55,z1+2*h*math.sin(t));ring(x+.0005,z,.0022,B,32,4)
        if long:ring(.047,z0+.002,.006);ring(.047,z1-.001,.006)
    P.F+=[t[::-1] for t in P.F]       # 纸两面都看得到
    if long:
        q=.045 if kind=='圆纸' else r
        for u,v in((1,0),(0,1)):bar((-q*u,-q*v,z1),(q*u,q*v,z1),.004)
        B.add(*spin(0,0,0,BASE_P));bar((0,0,-.54),(0,0,-.036),.004,I);L.add(*spin(0,0,0,[(0,-.64),(.030,-.635),(.040,-.60),(.030,-.56),(.018,-.545),(0,-.54)],20))
    elif n:       # 顶上一块木板，跟灯一个形状
        k=[(x*1.05,y*1.05) for x,y in c];W.add([(x,y,z) for z in(z1-.002,.002) for x,y in k],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1]])
    else:W.add(*spin(0,0,0,[(0,z1),(r+.008,z1),(r+.012,z1+.004),(r+.012,.002)],32))
    return [x for x in [('灯纸','#fff3dc',P),('深木','#4a3540',W),('浅木','#a98460',B),('灯绳','#2e2c2b',I),('灯泡','#fff0cf',L)] if x[2].V]
def write_glb(path,R,name='顶',mat=None):       # y 往上（Godot、glTF）；颜色在顶点里，只有影子，材质另外给。R 也可以是 paper_lamp() 回传的那一串
    T=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1).astype('<f4');b=b'';vw=[];ac=[];pr=[];mt=[]
    L=R if isinstance(R,list) else [(mat or R.get('mat','gyp'),R.get('color',COLOR),R)]
    for g,(nm,co,X) in enumerate(L):
        if isinstance(X,Mesh):X=dict(V=np.array(X.V),F=np.array(X.F,int),N=np.array(X.N),UV=np.array(X.UV),C=np.ones((len(X.V),3)))
        B=[T(X['V']),T(X['N']),X['UV'].astype('<f4'),np.concatenate([X['C'],np.ones((len(X['C']),1))],1).astype('<f4'),X['F'].astype('<u4').ravel()]
        for i,a in enumerate(B):
            vw.append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes,target=34962 if i<4 else 34963));d=dict(bufferView=len(vw)-1,componentType=5126 if i<4 else 5125,count=len(a),type=['VEC3','VEC3','VEC2','VEC4','SCALAR'][i])
            if i==0:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            ac.append(d);b+=a.tobytes()
        pr.append(dict(attributes=dict(POSITION=5*g,NORMAL=5*g+1,TEXCOORD_0=5*g+2,COLOR_0=5*g+3),indices=5*g+4,material=g));mt.append(dict(name=nm,pbrMetallicRoughness=dict(baseColorFactor=[*[((int(co[i:i+2],16)/255+.055)/1.055)**2.4 for i in(1,3,5)],1],metallicFactor=0,roughnessFactor=ROUGH)))
    J=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=name)],meshes=[dict(name=name,primitives=pr)],materials=mt,accessors=ac,bufferViews=vw,buffers=[dict(byteLength=len(b))]),ensure_ascii=False).encode()
    J+=b' '*(-len(J)%4);open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(b))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(b),b'BIN\0')+b)
if __name__=='__main__':       # 试一间：python3 平天花板.py 4.2 3.6 2.60 出来.glb [木板]
    import sys
    w,d,h=map(float,sys.argv[1:4]);R=(boards if '木板' in sys.argv else room)([(0,0),(w,0),(w,d),(0,d)],h,lamps=[(w/2,d/2)]);write_glb(sys.argv[4],R);print('点',len(R['V']),'三角形',len(R['F']))
