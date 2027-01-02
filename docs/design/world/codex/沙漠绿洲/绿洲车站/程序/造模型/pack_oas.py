# 绿洲车站：碰撞、盲道、碎石、牌子的位置（oasgeo.py 执行）
import importlib,stpack;importlib.reload(stpack);from stpack import *
TR=lambda v:(lambda q:np.stack([-q[:,0],q[:,1],-q[:,2]],1))(np.asarray(v,float).reshape(-1,3))
xs=lambda a,b,n:np.linspace(a,b,n+1);pt=lambda x,y,z:np.round(TR([[x,y,z]])[0],3).tolist()
for a,b in(P1,P2,P3):
    strip(xs(XA,XB,20),a,b,lambda x,z:0.)
    for z in(a,b):wall((XA,z),(XB,z),-1.6 if z not in(P1[1],) else -2.,0.)
    for x in(XA,XB):wall((x,a),(x,b),-2.3,0.)
strip(xs(-30,40,14),.3,17.05,lambda x,z:0.)                                   # 院子，两间屋和穿堂的地也在里面
strip(xs(35.6,40.,2),17.,19.45,lambda x,z:0.)
yq=lambda x,z=0:UPY+float(sq(x))
strip(xs(-40.5,38.,28),20.72,29.,yq)
strip(xs(-34.4,-SW-.4,6),SZ0+.35,20.75,yq);strip(xs(-SW-.5,SW+.5,4),ZT-.02,20.75,yq)
strip(xs(RX0-.2,RX1+2.4,8),RZ1+.25,20.75,yq);strip(xs(RT_,RX1,3),RZ1-.05,RZ1+.3,yq)
slope((0,-.005,SZ0-.35),(0,UPY,SZ0+ru*(nS-1)),2*SW);strip([-SW,SW],SZ0+ru*(nS-1),ZT,lambda x,z:UPY)
for a,b in((RX0,RX0+2.),(RX0+2.,RT_),(RT_,RX1)):slope((a,ry(a)+.01,(RZ0+RZ1)/2),(b,ry(b)+.01,(RZ0+RZ1)/2),RZ1-RZ0)
# 墙：坡道、台阶、院子边
for s in(-1,1):wall((s*(SW+.2),SZ0),(s*(SW+.2),ZT),-.3,UPY+.6)
wall((RX0+2.,RZ0),(RT_,RZ0),-.3,.6);wall((RX0,RZ1+.1),(RT_,RZ1+.1),-.3,UPY+.05);wall((RX1,RZ0-.1),(RX1,RZ1+.2),-.3,UPY+.35);wall((RX1,RZ1+.1),(38.,RZ1+.1),-.3,UPY+.3)
for a,b,t in(((-34.45,17.2),(-SW-.4,17.2),UPY),((-30.,.3),(-30.,17.3),-.02),((40.,.3),(40.,19.55),-.02),((38.,19.55),(40.,19.55),-.02),((38.,19.55),(38.,29.),1.8),((-40.5,29.),(38.,29.),UPY),((-40.5,21.45),(-40.5,29.),UPY)):wall(a,b,-3.,t)
# 桥：楼面、三道楼梯
strip([BX0,BX1],BZ0,BZ1,lambda x,z:BY+.045)
SX=lambda p:(-p[0],p[1],p[2])
_n=len(CT)
for zc,w in SZ:
    a=(BX0,BY+.045,zc);b=(BX0-NS*RUN,BY/2,zc);c=(b[0]-LD,BY/2,zc);d=(c[0]-NS*RUN,0.,zc);slope(a,b,w);slope(b,c,w);slope(c,d,w)
for i in range(_n-2,len(CT)):CT[i]=(np.asarray(CT[i])*[-1,1,1])[::-1]          # 桥在 +x 算的，翻到 -x 那边
for z in LZ:strip([-(BX1+2*IH+.3),-(BX1-.01)],*( (z-TS,z-1.18) if z<-2 else (z+1.18,z+TS)),lambda x,z_:0.) if 0 else None
for P,h in RLOG:fence(P,h)
# 屋里的墙（带拱的洞用方的来挡）
def hwall(a,b,H,y1):
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;u=0.
    for c,w,t,y in sorted(H):
        q=lambda s:tuple(a+d*s);c0=c-(a[0] if abs(d[0])>.5 else a[1]);c0=c0*(d[0] if abs(d[0])>.5 else d[1]);wall(q(u),q(c0-w/2),0.,y1)
        if y>.3:wall(q(c0-w/2),q(c0+w/2),0.,y1)
        else:wall(q(c0-w/2),q(c0+w/2),t,y1)
        u=c0+w/2
    wall(tuple(a+d*u),tuple(b),0.,y1)
for s in(1,-1):
    H1=[(s*12.2,1.25,2.2,.95),(s*17.,1.9,3.1,0),(s*21.8,1.25,2.2,.95)]
    for z in(WZ0,WZ1):hwall((min(s*WX0,s*WX1),z),(max(s*WX0,s*WX1),z),H1,CY)
    hwall((s*WX1,WZ0),(s*WX1,WZ1),[(4.,1.1,2.1,.95),(10.,1.1,2.1,.95)],CY);hwall((s*WX0,WZ0),(s*WX0,WZ1),([(4.25,2.,3.,0)] if s>0 else [])+[(10.6,1.7,2.9,0)],CY)
    for c,w,Z in((17.,1.9,((12.58,13.,-1),(1.42,1.,1))),):          # 开着的门扇和门洞两边
        for z0,z1,o in Z:
            for e in(-1,1):wall((s*c+e*w/2,z0),(s*c+e*w/2,z1),0.,3.);wall((s*c+e*(w/2-.03),z0),(s*c+e*(w/2-.03),z0+o*.92),0.,2.1)
    for e in(-1,1):wall((s*9.,10.6+e*.85),(s*9.42,10.6+e*.85),0.,2.9);wall((s*9.42,10.6+e*.82),(s*10.24,10.6+e*.82),0.,2.)
strip([-39.6,-34.4],17.4,20.76,lambda x,z:UPY+.006)          # 洗手间
def _wl(a,b,y1=2.5,y0=0.):wall(a,b,UPY+y0,UPY+y1)
for x in(-39.2,-34.8):_wl((x,17.74),(x,21.06))
_wl((-39.2,17.74),(-34.8,17.74));_wl((-39.2,21.06),(-38.85,21.06));_wl((-37.75,21.06),(-34.8,21.06));_wl((-38.85,21.06),(-37.75,21.06),2.5,2.15);_wl((-38.85,21.06),(-38.85,21.4));_wl((-37.75,21.06),(-37.75,21.4))
for z in(19.46,19.54):_wl((-39.2,z),(-36.88,z),2.15);_wl((-35.96,z),(-34.8,z),2.15)          # 隔间：两间小的关着，大间开着
_wl((-36.88,19.46),(-36.88,19.54),2.);_wl((-35.96,19.46),(-35.96,19.54),2.);_wl((-37.0,17.74),(-37.0,19.46),2.15)
gray(CT,TR,LO_+'/碰撞.glb')
fl=lambda x,z:yq(x) if z>20.7 or(z>17.3 and x<-10.4) else ry(x) if z>17.2 and x>10.6 else 0.
inl=lambda P:(np.abs(P[:,0])<24.6)&(np.abs(P[:,0])>9.4)&(P[:,2]>1.4)&(P[:,2]<12.6)
PK=dict(盒子_东西=boxes(M,['things','wood','plants'],lambda x,z:fl(float(x),float(z)),TR,inside=lambda P:~inl(P))+boxes(M,['infurn'],lambda x,z:UPY if z>17 else 0.,TR,maxa=12.,hi=1.9,inside=lambda P:P[:,2]<16.)+boxes(M,['bfurn'],lambda x,z:BY+.045,TR,lo=.05)+[])
PK['灯罩']=blobs(M,'glow',TR);PK['桥灯']=blobs(M,'bglow',TR)
T=[]
for ze,s in((P1[0],-1),(P2[0],-1),(P2[1],1),(P3[1],1)):z=ze-s*.805;T+=along(lambda x:(x,0.,z),XA+.1,XB-.1,.30,TR)
PK['盲道']=T;PK['碎石']=sum([along(lambda x:(x,-1.10,z),-83.7,83.7,6.2,TR,False) for z in TZ],[])
json.dump(PK,open(LO_+'/pack.json','w'),ensure_ascii=False);print('盒子',len(PK['盒子_东西']),'灯',len(PK['灯罩']),len(PK['桥灯']),'盲道',len(T),'碎石',len(PK['碎石']),'碰撞面',len(CT))
