# 碰撞、盲道、碎石、牌子的位置（glb_sea.py 执行）
xs=lambda a,b,n:np.linspace(a,b,n+1);ze0=lambda x,z:0.
for z0,z1 in((1.9,WB),(IE,IW)):
    strip(xs(PX0,XE+.1,20),z0,z1,ze0)
    for z in(z0,z1):
        if z!=WB:wall((PX0,z),(XE,z),-1.6,0.)
    wall((PX0,z0),(PX0,z1),-2.3,0.)
strip(xs(XE,HX,4),HZ,WB,ze0)
for a,b in((HZ,IE),(IW,1.9)):wall((XE,a),(XE,b),-1.8,0.)
for x in(54.,):[cq((x-.6,-1.3,z-1.3),(x-.6,-1.3,z+1.3),(x-.6,.1,z+1.3),(x-.6,.1,z-1.3)) for z in(0.,-12.4,-17.1)]
for a,b in((PX0,-17.35),(23.5,TX0),(TX1,HX)):wall((a,8.85),(b,8.85),-8.6,-.01)
# 房子的墙
def rect(x0,x1,z0,z1,y0,y1,D={}):          # 四边的墙，D[边]=[(从,到,门顶)]
    for k,a,b,f in(('前',(x0,z1),(x1,z1),0),('后',(x0,z0),(x1,z0),0),('左',(x0,z0),(x0,z1),1),('右',(x1,z0),(x1,z1),1)):
        if D.get(k) is None and k in D:continue
        q=a[f];P=lambda v:(v,a[1]) if f==0 else (a[0],v)
        for u,v,h in sorted(D.get(k,())):wall(P(q),P(u),y0,y1);h<y1 and wall(P(u),P(v),h,y1);q=v
        wall(P(q),P(b[f]),y0,y1)
rect(-17.,16.85,9.15,18.35,-8.,-.36,dict(前=[(-5.15,-3.25,PG+2.7),(-1.2,1.2,PG+3.),(3.25,5.15,PG+2.7),(14.5,16.9,PG-.5)],右=None))
rect(-17.,16.85,9.15,18.35,.0,3.,dict(后=[(-4.,-2.,2.4),(2.,4.,2.4)],右=[(15.5,16.9,2.2)]))
wall((-7.7,9.15),(-7.7,18.35),-8.,3.)
for z0,z1,y0,y1,g,t in((9.15,18.35,-8.,-.36,(14.9,16.9),PG+2.7),(9.15,18.35,0.,3.,(9.6,11.4),2.3)):wall((9.72,z0),(9.72,g[0]),y0,y1);wall((9.72,g[1]),(9.72,z1),y0,y1);wall((9.72,g[0]),(9.72,g[1]),t,y1)
wall((9.72,13.7),(14.6,13.7),-8.,-3.5)
rect(14.6,23.35,8.95,20.6,-8.,-.2,dict(前=[(18.2,19.8,PG+2.2)],左=[(14.9,16.9,PG+2.7)]))
strip([HA,HB_+.2],9.1,18.5,lambda x,z:PG+.006);strip([9.7,14.7],13.6,18.4,lambda x,z:PG+.006);strip([14.5,23.4],8.9,20.8,lambda x,z:PG+.006)          # 楼下的地
strip([HA-.1,LM[1]],9.1,14.06,lambda x,z:PM);strip([HA-.1,HB_+.2],9.1,11.76,ze0);strip([XT,7.3],11.7,14.06,ze0);strip([9.6,16.9],9.1,18.4,ze0)
strip([-4.1,-1.9],8.7,9.4,ze0);strip([1.9,4.1],8.7,9.4,ze0);strip([7.3,9.6],11.7,11.92,ze0)
strip([14.6,23.4],18.3,20.65,ze0);strip([16.8,23.4],8.9,20.65,ze0)
for a,b in(((14.63,20.62),(23.37,20.62)),((23.37,8.93),(23.37,20.62)),((17.,8.93),(23.37,8.93)),((14.63,18.5),(14.63,20.62))):wall(a,b,-.2,1.06)
# 楼梯
RUNS=[]
for P,z0,z1 in((FP1,*Z1F),(FP2,*F2Z)):
    zc=(z0+z1)/2;R_2=[(x,y,zc) for x,y in P];RUNS.append(R_2)
    for a,b in zip(R_2,R_2[1:]):slope(a,b,z1-z0)
for (a,p),(b,q) in zip(FP1,FP1[1:]):cq((a,PG-.1,11.57),(b,PG-.1,11.57),(b,q,11.57),(a,p,11.57))
cq((-4.2,PM,11.57),(-4.2,PM,11.84),(-4.2,PM+1.,11.84),(-4.2,PM+1.,11.57))
for (a,p),(b,q) in zip(FP2,FP2[1:]):cq((a,p,11.80),(b,q,11.80),(b,q+1.,11.80),(a,p+1.,11.80))
OUTP=[(x,y,(ZA+ZB)/2) for x,y in prof[1:]];RUNS.append(OUTP);strip([TX0,TX1+.05],8.7,ZB,ze0)
for a,b in zip(OUTP,OUTP[1:]):slope(a,b,ZB-ZA);cq((a[0],-9,ZB+.16),(b[0],-9,ZB+.16),(b[0],b[1]+.1,ZB+.16),(a[0],a[1]+.1,ZB+.16));cq((a[0],-9,ZA),(b[0],-9,ZA),(b[0],b[1]+1,ZA),(a[0],a[1]+1,ZA))
wall((TX1,8.9),(TX1,ZB+.3),-8.,0.)
# 钟楼、小屋
_o=[(TC[0]+3.25*math.cos(i*PI/8),TC[1]+3.25*math.sin(i*PI/8)) for i in range(17)];[wall(a,b,-8.,2.) for a,b in zip(_o,_o[1:])];wall((23.4,14.2),(25.1,14.2),-8.,-.3);wall((23.4,12.3),(25.1,12.3),-8.,-.3)
rect(-33.4,-28.6,23.9,30.1,-9.,-4.);rect(36.2,41.0,27.5,33.7,-9.,-4.)
# 广场
from shapely.geometry import box as _b
GA_=OUTL.union(cir(9.9)).union(P1).union(rd).buffer(.02)
for band in range(8,62,2):
    w=GA_.intersection(_b(-60,band,90,band+2))
    for p in getattr(w,'geoms',[w]):
        if p.is_empty or p.geom_type!='Polygon' or p.area<.01:continue
        for t in CDT(p).geoms:a,b,c=[(x,GZ(z),z) for x,z in t.exterior.coords[:3]];cq(a,b,c,c)
cq((-AX-.2,PG+.006,18.3),(AX+.2,PG+.006,18.3),(AX+.2,PG+.006,_z),(-AX-.2,PG+.006,_z)) if 0 else None
ez=HZ1+3.85;e_=AX+.2;cq((-e_,PG+.006,18.3),(e_,PG+.006,18.3),(e_,PG+.006,ez),(-e_,PG+.006,ez))
for q in([(-e_,PG+.006,ez),(e_,PG+.006,ez),(e_+.62,PG-.055,ez+.62),(-e_-.62,PG-.055,ez+.62)],[(e_,PG+.006,18.4),(e_,PG+.006,ez),(e_+.62,PG-.055,ez+.62),(e_+.62,PG-.055,18.4)],[(-e_,PG+.006,18.4),(-e_,PG+.006,ez),(-e_-.62,PG-.055,ez+.62),(-e_-.62,PG-.055,18.4)],[(18.1,PG+.004,20.7),(19.9,PG+.004,20.7),(19.9,PG-.051,21.35),(18.1,PG-.051,21.35)],[(33.5,PG+.004,11.4),(35.7,PG+.004,11.4),(35.7,PG-.051,12.06),(33.5,PG-.051,12.06)]):cq(*q)
wall((-75,EWZ),(74,EWZ),-2.4,.5)
for P,h in RLOG:fence(P,h)
gray(CT,TR,OUTD+'/碰撞.glb')
fl=lambda x,z:0. if z<WB or (14.5<x<23.5 and z<20.75) else PG if z<22 and x>-17 else GZ(z)
flr=lambda x,z:PG
PK={};lv=lambda y0,y1:(lambda P:(P[:,1]>y0)&(P[:,1]<y1))
PK['盒子_东西']=boxes(M,['things','cw','ci'],fl,TR)+boxes(M,['porch'],flr,TR)+boxes(M,['hallf'],flr,TR,maxa=8.)+boxes(M,['hallf'],lambda x,z:PM,TR,inside=lambda P:P[:,0]<-4.2)+boxes(M,['hallf'],lambda x,z:0.,TR,inside=lambda P:(P[:,2]<11.7))+boxes(M,['passf'],flr,TR,maxa=8.)+boxes(M,['waitf'],ze0,TR,maxa=8.)+boxes(M,['shopf'],flr,TR,maxa=8.)
def bxx(x0,x1,y0,y1,z0,z1):q=TR([(x0,y0,z0),(x1,y1,z1)]);PK['盒子_东西'].append([np.round(q.min(0),3).tolist(),np.round(q.max(0),3).tolist()])
for x,z in((LM[1]-.12,13.9),(XT+.1,13.9),(XT+.1,11.72)):bxx(x-.16,x+.16,PG,PG+3.,z-.16,z+.16)
for a in(0.,6.,12.,18.):x,z=U(a,1.2);bxx(x-.12,x+.12,-9.,-6.,z-.12,z+.12)
PK['灯罩']=GLW;PK['吊灯']=LI
T=[]
for ze,s_,a,b in((1.9,-1,PX0+.1,XE-.1),(IE,-1,PX0+.1,XE-.1),(IW,1,PX0+.1,XE-.1)):z=ze-s_*.805;T+=along(lambda x:(x,0.,z),a,b,.30,TR)
for a,b in((HZ,IE),(IW,1.9)):T+=along(lambda v:(XE+.77,0.,v),a,b,.30,TR)
PK['盲道']=T;PK['碎石']=sum([along(lambda x:(x,-1.10,z),-67.1,54.,6.2,TR,False) for z in(0.,-12.4,-17.1)],[])
PK['楼梯']=[np.round(TR(p),3).tolist() for p in RUNS]
pt=lambda x,y,z:np.round(TR([[x,y,z]])[0],3).tolist()
PK['点']={'电梯1':pt(LX,PG,10.35),'电梯2':pt(LC2[0],PG,LC2[1])}
PK['门']=[[*pt(*q[0]),-q[1][1],q[1][0],*q[2:]] for q in DOORL]
PK['窗']=[[*pt(*P((q[0]+q[1])/2,q[2],0)),-float(o[1]),float(o[0]),round(float(q[1]-q[0]),3),round(float(q[3]-q[2]),3),tg,bool(c)] for P,o,q,tg,c in WINL if not(callable(o))]
json.dump(PK,open(OUTD+'/../pack.json','w'),ensure_ascii=False);print('盒子',len(PK['盒子_东西']),'灯',len(GLW),'盲道',len(T),'碎石',len(PK['碎石']),PK['点'],PK['楼梯'])
HUTS=[['租单车和太阳伞',-31+2.4+.13,PG-.27+2.64,27-1.72,90,.17],['洗手间',38.6-2.4-.13,PG-.42+2.66,30.6,-90,.18]]
json.dump(dict(signs=[[*pt(q[0],q[1],q[2]),q[3]] for q in SIGNS],clocks=[[*pt(*q[:3]),q[3],*[float(v) for v in TR([q[4:7]])[0]]] for q in CLOCKS],board=pt(*SB),shop=pt(*SHOP),sign3=[[t,*pt(x,y,z),a,h,*q] for t,x,y,z,a,h,*q in SIGN3+HUTS],lamps=[pt(*q) for q in STL]),open(OUTD+'/../signs.json','w'),ensure_ascii=False)
