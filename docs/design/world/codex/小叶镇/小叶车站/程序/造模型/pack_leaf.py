import importlib,stpack;importlib.reload(stpack);from stpack import *
TR=lambda v:(lambda q:np.stack([-q[:,2],q[:,1],q[:,0]],1))(warp(np.asarray(v,float).reshape(-1,3)))
xs=lambda a,b,n:np.linspace(a,b,n+1)
for a,b,z0,z1,y in((Wx0,Wx1,9.9,22.0,yw),(Ix0,Ix1,-6.65,6.1,yi),(-40,40,-32.7,-20.9,yf)):
    X=xs(a,b,24);strip(X,z0,z1,y)
    for z in(z0,z1):[wall((p,z),(q,z),-1.6,float(y(p,z))) for p,q in zip(X,X[1:])]
    for x in(a,b):wall((x,z0),(x,z1),-2.3,float(y(x,z1)))
strip([BX0,BX1],-23.2,21.9,lambda x,z:B5);strip([EX0,EX1],-33.,-23.2,lambda x,z:B5+.012);strip(xs(-20,10,30),lambda x:zst(x),-33.,yp);strip([-37,37],21.9,34.95,lambda x,z:B5);strip([-8,8],34.95,37.9,lambda x,z:B5)
def _sz(x0,x1,z0,zf,y,nz=4,st=1.):          # 街边：一格一格跟着高低走
    X=xs(x0,x1,max(1,round((x1-x0)/st)))
    for a,b in zip(X,X[1:]):
        for j in range(nz):
            q=[]
            for x,t in((a,j/nz),(b,j/nz),(b,(j+1)/nz),(a,(j+1)/nz)):z=z0+(zf(x)-z0)*t;q.append((x,y(x,z),z))
            cq(*q)
_ke=lambda x:float(zk(x))
for a,b,lo in((W0,NX1-.05,35.0),(NX1-.05,-XA,ZN),(-XA,-8,34.95),(-8,8,37.9),(8,XA,34.95),(XA,SX1,ZS),(SX1,W1,37.0)):_sz(a,b,lo,_ke,yw1,6)
_sz(NX0,-XA,34.95,lambda x:ZN,lambda x,z:ys(x),1);_sz(XA,SX0,34.95,lambda x:ZS,lambda x,z:ys(x),1)
slope((NX0,5.,35.75),(NX1,YN,35.75),1.6);slope((SX0,5.,38.0),(SX1,YS,38.0),2.05)
cq((NX1,YN,34.95),(NX1-.05,YN,34.95),(NX1-.05,YN,ZN),(NX1,YN,ZN))
for a,b in zip(xs(NX1,-XA,20),xs(NX1,-XA,20)[1:]):wall((a,ZN),(b,ZN),4.8,pv(b))
for a,b in zip(xs(XA,SX1,20),xs(XA,SX1,20)[1:]):wall((a,ZS),(b,ZS),pv(b)-.2,ysc(a))
wall((SX0,ZJ),(W1,ZJ),3.,5.)
def post(x,z,r,y0,y1):[wall(a,b,y0,y1) for a,b in(((x-r,z-r),(x+r,z-r)),((x+r,z-r),(x+r,z+r)),((x+r,z+r),(x-r,z+r)),((x-r,z+r),(x-r,z-r)))]
for x,z,y in PIERS:post(x,z,.27,y-.5,y+1.9)
for x in np.linspace(9.1,36.5,7):post(x,HZ1+3.4,.13,4.5,7.9)
RUNS=[]
def stairs_(x,zc,w,top,base,top0,n,run,land,d=1):
    L=n*run;h=(top+base)/2;P=[(x,top,zc),(x+d*top0,top,zc),(x+d*(top0+L),h,zc),(x+d*(top0+L+land),h,zc),(x+d*(top0+2*L+land),base,zc)];RUNS.append(P)
    for a,b in zip(P,P[1:]):slope(a,b,w)
    for z in(zc-w/2,zc+w/2):cq((P[3][0],base,z),(P[4][0],base,z),(P[4][0],base,z),(P[3][0],h,z))
for zc,w,b in((19.8,3.,0.),(-.28,3.,float(yi(0,-.28)))):stairs_(BX1,zc,w,B5,b,.9,15,.30,1.5)
slope((57.7,5.2,-1.9),(57.7,5.2,18.4),3.4)
stairs_(56.,16.9,2.4,5.2,0.,0.,15,.30,1.4,-1);stairs_(59.4,-.4,2.4,5.2,.15,0.,15,.30,1.4)
wall((59.4,.8),(59.4,18.4),5.0,6.5);wall((56,-1.9),(56,15.7),5.0,6.5)
for P,h in RLOG:fence(P,h)
gray(CT,TR,OUTD+'/碰撞.glb')
fl=lambda x,z:0. if z>9 else float(yi(x,z)) if z>-7 else .3
hi_=lambda P:(P[:,1]<3.)
PK=dict(盒子_东西=boxes(M,['things']+[k for k in M if re.fullmatch('[wi]can[NS]',k)],fl,TR,inside=hi_))
PK['盒子_东西']+=boxes(M,['hallf'],lambda x,z:F1,TR,maxa=30.)+boxes(M,['hallbf'],lambda x,z:B5,TR)
PK['灯罩']=blobs(M,'glow',TR)
T=[]
for a,b,ze,s,y in((Wx0,Wx1,9.9,-1,yw),(Ix0,Ix1,6.1,1,yi),(Ix0,Ix1,-6.65,-1,yi),(-40,40,-20.9,1,yf)):z=ze-s*.805;T+=along(lambda x:(x,float(y(x,z)),z),a+.1,b-.1,.30,TR)
PK['盲道']=T
PK['碎石']=sum([along(lambda x:(x,ry,z),-58.,e_,6.2,TR,False) for z,ry,e_ in((8.,-1.10,90.8),(-8.55,-.80,90.8),(-19.,-.80,53.6))],[])
PK['楼梯']=[np.round(TR(p),3).tolist() for p in RUNS]
pt=lambda x,y,z:np.round(TR([[x,y,z]])[0],3).tolist()
PK['点']=dict(广场=pt(-6,0,-44),东口=pt(-6,5,-30),电梯西=pt(BX0-1.17,0,19.5),电梯中=pt(BX0-1.17,float(yi(0,-.28)),-.28))
json.dump(PK,open(OUTD+'/../pack.json','w'),ensure_ascii=False);print('盒子',len(PK['盒子_东西']),'灯',len(PK['灯罩']),'盲道',len(T),'碎石',len(PK['碎石']),PK['点'],PK['楼梯'])
json.dump(dict(signs=[[*pt(q[0],q[1],q[2]),q[3]] for q in SIGNS],clocks=[pt(*q[:3]) for q in CLOCKS]),open(OUTD+'/../signs.json','w'))
