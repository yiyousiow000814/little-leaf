# 门前：石板、三级台阶、碎石空地、两张长桌。全部用茶亭自己的坐标（x 右，y 往屋里是正，z 离一楼地板）
from shapely.geometry import LineString
_G=np.array(_j.load(open('/茶亭/ground.json')))[:,:,0]
def gh(x,y):
    x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float));u=np.clip((x+10)/.25,0,99.99);v=np.clip((y+8)/.25,0,87.99);i=u.astype(int);j=v.astype(int);a=u-i;c=v-j
    return (_G[j,i]*(1-a)+_G[j,i+1]*a)*(1-c)+(_G[j+1,i]*(1-a)+_G[j+1,i+1]*a)*c
SW=lambda x:-2.235-.1424*(np.asarray(x,float)+0.)-0.0*np.asarray(x,float)      # 人行道里边那条线：(-4.72,-1.63) 到 (2.91,-2.79) 到 (9.78,-3.70)
SW=lambda x:np.interp(x,[-4.76,2.91,9.78],[-1.63,-2.79,-3.70])
def fz(x,y):
    """门前地面：沿墙接台阶，沿人行道接人行道"""
    return FR['z'](np.asarray(x,float),np.asarray(y,float))
FR={}
exec(open('/茶亭/level.py').read())
def pslab(name,poly,z,col,th=.07,bv=.008):
    """一块石板：上面的边磨圆，侧面直下"""
    poly=poly.simplify(.006);c=np.array(poly.exterior.coords)[:-1]
    if not poly.exterior.is_ccw:c=c[::-1]
    i_=poly.buffer(-bv,join_style=2)
    if i_.is_empty or i_.geom_type!='Polygon' or len(i_.exterior.coords)-1!=len(c):bv=.0015;i_=Polygon(c+(np.array(poly.centroid.coords[0])-c)*.01)      # 太小的角不磨边，也要铺上
    d=np.array(i_.exterior.coords)[:-1];d=d if i_.exterior.is_ccw else d[::-1];k=int(np.argmin(((d-c[0])**2).sum(1)));d=np.roll(d,-k,0);n=len(c);c,d=[np.concatenate([np.linspace(q[i],q[(i+1)%n],max(1,int(np.linalg.norm(c[(i+1)%n]-c[i])/.5)),endpoint=False) for i in range(n)]) for q in(c,d)];n=len(c);zc=z(c[:,0],c[:,1]);zd=z(d[:,0],d[:,1])
    P=np.r_[np.c_[c,zc-th],np.c_[c,zc-bv*.8],np.c_[d,zd]];_PS.setdefault(name,[[],[],[]]);P0,F0,C0=_PS[name];b_=sum(map(len,P0));P0.append(P)
    for a in range(n):
        q=(a+1)%n
        for s in(0,n):F0+=[(b_+s+a,b_+s+q,b_+s+n+q),(b_+s+a,b_+s+n+q,b_+s+n+a)];C0+=[col*(.80 if s==0 else 1.06)]*2
    for a in range(1,n-1):F0.append((b_+2*n,b_+2*n+a,b_+2*n+a+1));C0.append(col)
_PS={}
rs=np.random.default_rng(12);PV=[np.array(lin(q)) for q in('d8c6a2','cdb994','dfcfae','c6b18c')]
STPOLY=Polygon([(3.34,.0),(4.98,.0),(4.98,-.74),(3.34,-.74)])
X0,X1=-5.35,5.38
AREA=Polygon([(X0,.0)]+[(X1,.0)]+[(x,float(SW(x))+.012) for x in np.linspace(X1,X0,40)]).difference(STPOLY.buffer(.006,join_style=2))
y=0.;r=0
while y>-3.4:
    h=rs.choice([.42,.50,.58]);x=X0-rs.uniform(0,.5)
    while x<X1:
        l=rs.uniform(.55,1.05);p=Polygon([(x+.005,y-.005),(x+l-.005,y-.005),(x+l-.005,y-h+.005),(x+.005,y-h+.005)]).intersection(AREA)
        for g in(p.geoms if hasattr(p,'geoms') else [p]):
            if g.geom_type=='Polygon' and g.area>.0015:
                c=PV[int(rs.integers(4))]*rs.normal(1,.03)
                # 长边上多给几个点，才跟得上坡
                pslab('fro',g,lambda a,c_:fz(a,c_),c)
        x+=l
    y-=h;r+=1
# 石板下面的底，缝里看到的是它
N=60;xs=np.linspace(X0,X1,N);P=[];F=[]
for i,x in enumerate(xs):
    for t_ in np.linspace(0,1,9):yy=t_*float(SW(x));P.append((x,yy,float(fz(x,yy))-.030))
for i in range(N-1):
    for k in range(8):
        a=i*9+k;F.append((a,a+1,a+10,a+9))
tris('frobase',P,F,np.array(lin('8f856f')),'plain',parent=tf)
# 两头露出来的侧边
for x in(X0,X1):
    yy=np.linspace(0,float(SW(x)),10);P=[(x,v,float(fz(x,v))-.01) for v in yy]+[(x,v,min(float(fz(x,v))-.01,float(gh(x,v)[0]))-.25) for v in yy];F=[(i,i+1,i+11,i+10) for i in range(9)];F=F if x<0 else [q[::-1] for q in F];tris('frobase',P,F,np.array(lin('a89c82')),'plain',parent=tf)
for n_,(P,F,C) in _PS.items():tris(n_,np.concatenate(P),F,C,'plain',parent=tf)
# 台阶：最上面一级跟门里一样平
cs_=np.array(lin('d9cdae'));z0=FR['step']       # 台阶脚下的地面
n_=2;rise=-z0/n_;print('台阶 每级高',round(rise,3))
for k in range(n_):
    d=(.40,.32,.32)[k];y1=-sum((.40,.32,.32)[:k]);top=-rise*k
    box((1.62-.0*k,d+(.03 if k<2 else 0),.5),(4.16,y1-d/2,top-.25-.0),axis=0,col=cs_*rs.uniform(.97,1.03),bev=.018,kind=.2)
part('step',tf)
# 碎石空地
GP=Polygon([(5.30,-3.06),(6.3,-3.18),(7.5,-1.85),(12.8,-1.3),(13.05,4.6),(5.68,5.15),(5.62,-.3),(5.30,-.3)]);_N=60;xs=np.r_[5.24,5.383,np.linspace(5.5,13.4,_N-2)];ys=np.linspace(-3.3,5.5,_N)
gz0=lambda x,y:np.maximum(gh(x,y)+.035,np.interp(x,[5.3,5.5,7.6],[-.372,-.375,-.60]) if y<.6 else -9);P=[];C=[];F=[]
gc=np.array(lin('c9b896'));gd=np.array(lin('b09c7c'));wob=lambda x,y:.5+.5*mn.noise(V((x*.7,y*.7,3.)))
for x in xs:
    for yy in ys:
        d=GP.exterior.distance(Point(x,yy))*(1 if GP.contains(Point(x,yy)) else -1)+.22*(mn.noise(V((x*1.9,yy*1.9,7.))));e=min(1,max(0,d/.35))
        P.append((x,yy,float(gz0(x,yy)[0])-.05 if x<5.3 else float(gz0(x,yy)[0])*e+(float(gz0(x,yy)[0])-.10)*(1-e) if x>5.62 or not -3.3<yy<-.3 else float(gz0(x,yy)[0])));C.append(gc*(1-wob(x,yy)*.35)+gd*wob(x,yy)*.35)
for i in range(_N-1):
    for k in range(_N-1):
        q=(i*_N+k,(i+1)*_N+k,(i+1)*_N+k+1,i*_N+k+1)
        if all(GP.buffer(.3).contains(Point(P[w][:2])) for w in q):F.append(q)
tris('grv',P,F,C,'plain',smooth=True,parent=tf)
n0=0
while n0<300: # 小石子
    x,yy=rs.uniform(5.5,13),rs.uniform(-1.3,5.2)
    if not GP.buffer(-.15).contains(Point(x,yy)):continue
    s=rs.uniform(.012,.035);lathe((x,yy,float(gz0(x,yy)[0])-.006),[(s*.9,0),(s,s*.25),(s*.55,s*.6),(.001,s*.66)],gc*rs.uniform(.72,1.12),.1,6);n0+=1
part('grvst',tf)
def longtable(nm,x,y,a):
    z=float(gh(x,y)[0])+.03;t=M.Translation((x,y,z))@M.Rotation(a,4,'Z')
    for k in range(4):box((2.0,.185,.045),(0,-.285+.19*k,.73),axis=0,col=np.array(lin('b08a60'))*rng.uniform(.94,1.05),bev=.01,kind=1.1,tf=t)
    for s in(-1,1):
        box((.08,.62,.07),(s*.75,0,.67),axis=1,col=WD2,bev=.01,kind=1.1,tf=t)
        for q in(-1,1):
            box((.08,.08,.74),(s*.75,q*.25,.33),axis=2,col=WD2,bev=.01,kind=1.1,tf=t);box((.07,.20,.46),(s*.75,q*.72,.19),axis=1,col=WD2,bev=.01,kind=1.1,tf=t)
            if s>0:box((1.9,.24,.045),(0,q*.72,.44),axis=0,col=np.array(lin('a57f56')),bev=.01,kind=1.1,tf=t)
    part(nm,tf);globals()['H']=Part()
    kettle(.1,.02,.755,.6);[lathe((u,v,.755),[(.02,0),(.034,.005),(.04,.06),(.036,.06),(.02,.01)],lin('e9e4d6'),.1,16) for u,v in((-.5,.18),(.55,-.16),(-.3,-.2))];part(nm,tf@t)
longtable('ltabA',10.23,.98,.12);longtable('ltabB',7.62,3.10,.35)
