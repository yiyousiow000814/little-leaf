# 直接在做好的 17288.glb 上走一遍：车板不在时掉不掉得下去，人会不会被关在里面。python3 安全检查.py out/17288.glb
import sys,numpy as np
from collections import deque
import rg
T={}
for n,m,C,V in rg.tris(sys.argv[1]):T.setdefault(n,[]).append(V)
T={k:np.concatenate(v) for k,v in T.items()};c=.04;X0,Z0=-5.5,-9.6;W,H=int(11/c),int(13.6/c);R=.20     # 格子 4 厘米，人半径 20 厘米
def ras(V,y0,y1,up=None):                    # 高度在 y0 到 y1 中间的面，投到地上
    G=np.zeros((W,H),bool)
    for t in V:
        if t[:,1].max()<y0 or t[:,1].min()>y1:continue
        if up is not None:
            n=np.cross(t[1]-t[0],t[2]-t[0]);l=np.linalg.norm(n)
            if l<1e-9 or abs(n[1])/l<.7:continue
        P=[p for p in t];Q=[]                 # 先按高度切
        for lim,s in((y0,1),(y1,-1)):
            Q=[]
            for a,b in zip(P,P[1:]+P[:1]):
                da,db=(a[1]-lim)*s,(b[1]-lim)*s
                if da>=0:Q.append(a)
                if da*db<0:Q.append(a+(b-a)*da/(da-db))
            P=Q
            if not P:break
        if not P:continue
        P=np.array(P)
        for i in range(len(P)):                # 点得够密就行
            for j in range(i+1,len(P)):
                k=int(np.linalg.norm(P[i]-P[j])/c*2)+2;u=np.linspace(0,1,k)[:,None];q=P[i]+(P[j]-P[i])*u
                x=((q[:,0]-X0)/c).astype(int);z=((q[:,2]-Z0)/c).astype(int);o=(x>=0)&(x<W)&(z>=0)&(z<H);G[x[o],z[o]]=True
        if up is not None:
            lo=P[:,[0,2]].min(0);hi=P[:,[0,2]].max(0);gx,gz=np.meshgrid(np.arange(lo[0],hi[0]+c/2,c/2),np.arange(lo[1],hi[1]+c/2,c/2));A=P[:,[0,2]];ins=np.ones(gx.shape,bool);ins2=ins.copy()
            for a,b in zip(A,np.roll(A,-1,0)):
                d=(b[0]-a[0])*(gz-a[1])-(b[1]-a[1])*(gx-a[0]);ins&=d>=-1e-6;ins2&=d<=1e-6
            ins|=ins2;x=((gx[ins]-X0)/c).astype(int);z=((gz[ins]-Z0)/c).astype(int);o=(x>=0)&(x<W)&(z>=0)&(z<H);G[x[o],z[o]]=True
    return G
def grow(G,r):
    k=int(round(r/c));O=G.copy()
    for i in range(-k,k+1):
        for j in range(-k,k+1):
            if i*i+j*j<=k*k:O|=np.roll(np.roll(G,i,0),j,1)
    return O
def go(free,p):
    s=(int((p[0]-X0)/c),int((p[1]-Z0)/c));S=np.zeros_like(free)
    if not free[s]:raise SystemExit(f'起点 {p} 站不了人')
    S[s]=1;q=deque([s])
    while q:
        x,z=q.popleft()
        for a,b in((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if 0<=a<W and 0<=b<H and free[a,b] and not S[a,b]:S[a,b]=1;q.append((a,b))
    return S
DYN=['车板','卷门','铁栅门_左','铁栅门_右','小门_左','小门_右','修理门'];base=T['本体']
xs=X0+(np.arange(W)+.5)*c;zs=Z0+(np.arange(H)+.5)*c;XX,ZZ=np.meshgrid(xs,zs,indexing='ij')
def state(shut,y=.05,here=False,hh=1.6):
    V=np.concatenate([base]+[T[k] for k in shut]);wall=ras(V,y+.3,y+hh);fl=ras(np.concatenate([base,T['转盘']]+([T['车板']] if here else [])),y-.12,y+.08,1)
    if y<1:fl|=ZZ>.0;fl|=abs(XX)>4.05;fl|=ZZ<-8.45
    if here:fl=grow(fl,.08)                    # 车板边上 12 厘米的缝，脚掉不下去
    return ~grow(wall,R),fl
at=lambda S,p:bool(S[int((p[0]-X0)/c),int((p[1]-Z0)/c)]);ok=[]
def t(n,v):ok.append(bool(v));print('通过' if v else '不行',n)
L,Rr,ST,OUT=(-2.5,-2.5),(2.5,-2.5),(3.0,-7.3),(0,2.5)
ALL=['卷门','铁栅门_左','铁栅门_右','小门_左','小门_右','修理门']
# 一、车板不在，全部关好
free,fl=state(ALL);pit=~fl&(abs(XX)<1.29)&(ZZ<-.5)&(ZZ>-6.2)
t('真的量到了一个坑',pit.sum()*c*c>10)
for n,p in(('左边',L),('右边',Rr),('楼梯间',ST),('门外',OUT)):
    S=go(free,p);t(f'车板不在：站在{n}，走到哪里都有地，掉不进坑',not (S&~fl).any())
S=go(free,OUT);t('车板不在：客人从外面进不去',not(at(S,L) or at(S,Rr) or at(S,ST)))
S=go(state([k for k in ALL if k!='铁栅门_左'])[0],L);t('反过来试：拿掉左边的铁栅门，检查真的会报掉下去',(S&~fl).any())
# 二、人还留在里面：小门从里面推开，不用别人帮
for n,p,d in(('左边',L,'小门_左'),('右边',Rr,'小门_右'),('楼梯间',ST,'修理门')):
    f2,g=state([k for k in ALL if k!=d]);S=go(f2,p);t(f'车板不在：人留在{n}，推开{d}就出得去，路上也掉不下去',at(S,OUT) and not(S&~g).any())
# 三、车板在、车停在上面，铁栅门打开：两边下车的人各走自己那边的小门（大门留给车，车后面不够人走）
f3,g=state(['卷门','修理门'],here=True)
car=(abs(XX)<1.07)&(ZZ>-5.9)&(ZZ<-.7);f3&=~grow(car,R)
for n,p in(('左边',L),('右边',Rr)):S=go(f3,p);t(f'车板在、车停在上面：{n}下车的人走得出来',at(S,OUT) and not(S&~g).any())
# 四、修理楼梯：最上面的平台和机器间
for n,y,p in(('楼梯最上面的平台',18.75,(-3.2,-7.3)),('机器间',22.3,(0,-5.4))):
    f4,g=state([],y,hh=1.6 if y<20 else 1.35);f4&=abs(XX)<3.74;f4&=(ZZ<-.26)&(ZZ>-8.14);
    if y<20:f4&=~((XX>-2.3)&(ZZ>-7.2))        # 下楼的那一跑不算洞
    S=go(f4,p);bad=S&~g
    t(f'{n}：靠空的地方都有栏杆',not bad.any())
    if bad.any():i=np.argwhere(bad);print('   ',len(i),xs[i[:,0]].min(),xs[i[:,0]].max(),zs[i[:,1]].min(),zs[i[:,1]].max())
print(len(ok),'项，通过',sum(ok));sys.exit(not all(ok))
