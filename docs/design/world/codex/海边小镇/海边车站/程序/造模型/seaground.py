# 站前广场的地面（glb_sea.py 执行）
ROTW=lambda q:np.stack([q[:,0]*.1205-q[:,2]*.9927,q[:,1],q[:,0]*.9927+q[:,2]*.1205],1)
# 站前广场的地面：石板、树坑、圆环、停车场。高度跟着坡走
from shapely.geometry import Polygon,Point,LineString,box as _bx
from shapely.ops import triangulate
from shapely import constrained_delaunay_triangles as CDT
c_=open('/tmp/t/c_海边车站.py').read();i_=c_.index('PL=[');exec(c_[i_:c_.index('def GROUND')])
GZ=lambda z:-7.55-.85*min(1,max(0,(z-22)/16));gm=mesh('ground')
def flat(g,c,dy,kd):
    for q in getattr(g,'geoms',[g]):
        if q.is_empty or q.geom_type!='Polygon' or q.area<.004:continue
        for band in range(8,62,2):                 # 每两米切一段，坡才平顺
            w=q.intersection(_bx(-60,band,90,band+2))
            for p in getattr(w,'geoms',[w]):
                if p.is_empty or p.geom_type!='Polygon' or p.area<.002:continue
                if len(p.exterior.coords)==5 and not p.interiors and abs(p.area-p.minimum_rotated_rectangle.area)<1e-6:
                    gm.quad([(a,GZ(b)+dy,b) for a,b in p.exterior.coords[:4]],c,kd,UP);continue
                for t in CDT(p).geoms:gm.tri(np.array([(a,GZ(b)+dy,b) for a,b in t.exterior.coords[:3]]),UP,c,np.zeros((3,2)),kd)
cir=lambda q:Point(LC).buffer(q,24);h=lambda s:col(s)
rw=LineString([(27.4,44.8),(33,49),(39.6,50.7),(47.3,51.2)]).buffer(6.6,cap_style=2);pg=Polygon(PL).union(Point(LC).buffer(12.5)).union(rw.intersection(_bx(28,40,47,60)));pg=pg.buffer(7).buffer(-7).buffer(-.8).buffer(.8);pgD=pg.difference(cir(9.9));pg=pgD.simplify(.03)
pits=[_bx(x-1,z-1,x+1,z+1) for x,z in TREES]
U=lambda a,b:(43.0+a*.9927+b*.1205,25.4-a*.1205+b*.9927)
P1=Polygon([U(-.6,-.6),U(18.6,-.6),U(18.6,13.2),U(11.6,13.2),U(11.6,22),U(4,22),U(4,13.2),U(-.6,13.2)]);P2=Polygon([U(-.2,-.2),U(18.2,-.2),U(18.2,12.8),U(11.2,12.8),U(11.2,22),U(4.4,22),U(4.4,12.8),U(-.2,12.8)])
rd=LineString([(33,49),(39.6,50.7),(47.3,51.2),(55.4,50.5),(63,48.6)]).buffer(4.3,cap_style=2)
hole=cir(9.9).union(P1).union(rd)
for p in pits:hole=hole.union(p)
pa=pg.difference(hole);flat(pa,h('#b5a787'),-.006,.2)          # 缝的颜色、每块的深浅都跟设计图的 GROUND 一样
EDG=pg.union(cir(9.9)).buffer(.3).simplify(.03).difference(pg).difference(hole);flat(EDG,h('#d9d0bd'),0.,.35)          # 外面一圈浅色的收边
_ho=box_=_bx(-17.1,8.9,23.6,20.7)
def skirt(g,dp=.28):          # 外边往下 28 厘米，地面有一点高低也不露缝
    for q in getattr(g,'geoms',[g]):
        L=list(q.exterior.coords)
        if q.exterior.is_ccw:L=L[::-1]
        for a,b in zip(L,L[1:]):
            n=max(1,round(math.dist(a,b)/2));P_=[(a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n) for k in range(n+1)];nn=unit((-(b[1]-a[1]),0,b[0]-a[0])) if math.dist(a,b)>1e-6 else None
            if nn is None:continue
            if q.contains(Point(a[0]+(b[0]-a[0])/2+nn[0]*.02,a[1]+(b[1]-a[1])/2+nn[2]*.02)):nn=-nn
            for u,v in zip(P_,P_[1:]):gm.quad([(u[0],GZ(u[1]),u[1]),(v[0],GZ(v[1]),v[1]),(v[0],GZ(v[1])-dp,v[1]),(u[0],GZ(u[1])-dp,u[1])],h('#cdbf9f'),.2,nn)
OUTL=pg.union(EDG).union(hole).buffer(.01).buffer(-.01);skirt(OUTL);import shapely as _sh;open('/tmp/t/sea_plaza.wkb','wb').write(_sh.to_wkb(OUTL.union(cir(9.9)).union(P1).union(rd)))
_rg=np.random.RandomState(11)
bands=[_bx(x0,18.4,x0+.8,37.4) for x0 in(-2.6,1.8)]
r=np.random.RandomState(5);r.uniform(size=52000*4);r2=np.random.RandomState(7);J_=.018;pD=pgD.buffer(-.02)          # 前面空抽这么多次，是因为设计图先撒了碎石
for i in range(-30,47):
    for j in range(8,60):
        x,z=i*1.0+(j%2)*.5,j*1.0;q=_bx(x+J_,z+J_,x+1-J_,z+1-J_)
        v=1.+1.5*(r.uniform(.94,1.05)-.995) if pD.contains(Point(x+.5,z+.5)) else 1.+1.5*(r2.uniform(.95,1.04)-.995);_g=_rg.beta(.9,1.5)*.75;cc=np.clip((h('#d6c9b0')*(1-_g)+h('#bdb8a2')*_g)*v,0,1)          # 有的暖有的灰，铺久了的样子
        if not pa.intersects(q):continue
        q=q.intersection(pa)
        for b in bands:q=q.difference(b)
        flat(q,cc,0.,.35)
for b in bands:
    x0,_,x1,_=b.bounds
    for j in range(19):flat(_bx(x0+J_,18.4+J_+j,x1-J_,19.4-J_+j).intersection(pa),h('#aebfbd')*r.uniform(.93,1.05),0.,.35)
for x,z in TREES:
    o=_bx(x-1,z-1,x+1,z+1);i=_bx(x-.82,z-.82,x+.82,z+.82);flat(o.difference(i),h('#cdbf9f'),.01,.35);flat(i,h('#8d7a5e'),-.03,.2)
flat(cir(9.9).difference(cir(9.6)).difference(rd),h('#d9ceb7'),.01,.35);flat(cir(9.6).difference(cir(3.5)),h('#a3a2a0')*.94,-.026,.2)
for q in np.arange(3.6,9.5,.34):
    n=int(2*math.pi*q/.36)
    for t in range(n):
        a0=(t+.5*(int(q/.34)%2))/n*2*math.pi;w=.93*math.pi/n;p=[(LC[0]+(q+e)*math.cos(a0+g),LC[1]+(q+e)*math.sin(a0+g)) for e,g in((.01,-w),(.01,w),(.325,w),(.325,-w))];gm.quad([(a,GZ(b)-.02,b) for a,b in p],h('#adaba6')*r.uniform(.94,1.05),.35,UP)
flat(cir(3.5).difference(cir(3.15)),h('#d9ceb7'),.10,.35);flat(cir(3.15),h('#9dbb74'),.08,.2)
for t in range(48):
    a,b=[(LC[0]+3.5*math.cos(k*math.pi/24),LC[1]+3.5*math.sin(k*math.pi/24)) for k in(t,t+1)];gm.quad([(a[0],GZ(a[1])-.04,a[1]),(b[0],GZ(b[1])-.04,b[1]),(b[0],GZ(b[1])+.10,b[1]),(a[0],GZ(a[1])+.10,a[1])],h('#d9ceb7'),.35,unit((a[0]-LC[0],0,a[1]-LC[1])))
flat(P1.difference(P2),h('#d9ceb7'),.01,.35);flat(P2,h('#a3a2a0'),-.02,.2)
for q in range(5):flat(Polygon([U(q*4.5-.06,.2),U(q*4.5+.06,.2),U(q*4.5+.06,6),U(q*4.5-.06,6)]),h('#f3efe4'),-.012,.2)
def lip(g,y0,y1,c,inn,ds=1.):          # 高低差的小立面：inn=1 朝里，-1 朝外
    for q in getattr(g,'geoms',[g]):
        for L in[q.exterior,*q.interiors]:
            L=list(L.coords)
            for a,b in zip(L,L[1:]):
                l=math.dist(a,b)
                if l<1e-4:continue
                n=max(1,math.ceil(l/ds));nn=np.array([-(b[1]-a[1])/l,0,(b[0]-a[0])/l])
                if g.contains(Point((a[0]+b[0])/2+nn[0]*.01,(a[1]+b[1])/2+nn[2]*.01))!=(inn>0):nn=-nn
                for k in range(n):u,v=[(a[0]+(b[0]-a[0])*t/n,a[1]+(b[1]-a[1])*t/n) for t in(k,k+1)];gm.quad([(u[0],GZ(u[1])+y0,u[1]),(v[0],GZ(v[1])+y0,v[1]),(v[0],GZ(v[1])+y1,v[1]),(u[0],GZ(u[1])+y1,u[1])],c,.35,nn)
_k=h('#d9ceb7')*.94
for x,z in TREES:lip(_bx(x-1,z-1,x+1,z+1),-.03,.01,_k,-1);lip(_bx(x-.82,z-.82,x+.82,z+.82),-.05,.01,_k,1)
lip(cir(9.9).difference(rd),-.03,.01,_k,-1);lip(cir(9.6).difference(rd),-.05,.01,_k,1);lip(P1,-.03,.01,_k,-1);lip(P2,-.05,.01,_k,1)
flat(rd.buffer(.5).intersection(P1.union(cir(9.9)).buffer(.5)),h('#a3a2a0')*.97,-.06,.2)          # 接缝下面垫一层
RDX=rd.difference(cir(9.6));flat(RDX,h('#a3a2a0')*.97,-.020,.2);lip(RDX.union(cir(9.6)),-.05,.0,_k,1)          # 圆环接出去的车道
w=lambda P,y=0:[[round(float(v),2) for v in(ROTW(np.array([[x,GZ(z),z]],float))[0]+[6149.55,20.40,10849.54])] for x,z in P]
json.dump(dict(说明='世界坐标 [X, 高, Z]，米',石板地外边=w(pg.exterior.coords),圆环中心=w([LC]),圆环路面外半径=9.6,圆环草地半径=3.15,停车场外边=w(P1.exterior.coords),树=w(TREES)+w([LC]),圆环出口接站前路的中线=w([(33,49),(39.6,50.7),(47.3,51.2),(55.4,50.5),(63,48.6)])),open('/tmp/t/sea_ground.json','w'),ensure_ascii=False,indent=0)
