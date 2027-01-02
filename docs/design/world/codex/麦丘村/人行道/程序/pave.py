# 人行道成品：路缘、一块一块的石板、排水石、盲道、落水篦。坐标=地图坐标，Godot (x, 高, y)
import sys,json,math,numpy as np,shapely,struct,os
from shapely.geometry import Polygon,LineString,Point,MultiPoint,box
from shapely.ops import unary_union,linemerge,substring
from shapely.strtree import STRtree
from base import *
import topo
topo.setup(os.path.dirname(P.rstrip('/')))
road=lambda q:np.asarray(topo.road(q[:,0],q[:,1]),float)
AREA=None
if len(sys.argv)>1 and sys.argv[1]!='all':AREA=box(*map(float,sys.argv[1].split(',')))
OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/pv/out'
rng=np.random.default_rng(1127)
KB,KH,DROP,RAMP=.17,.13,.02,.70
def lin(h):c=np.array([int(h.strip('#')[i:i+2],16)/255 for i in(0,2,4)]);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
SL=[lin(c) for c in('#d1c8b2','#c9bfa8','#cfc3a6','#c0b69f')];SW_=[.34,.30,.22,.14];KC=lin('#cdc4b0');DC=lin('#a89c82');JC=lin('#94886f');YC=lin('#d9b65a');IC=lin('#4d4f52');HC=lin('#211f22')
polys=lambda g:[] if g.is_empty else [q for q in(g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1e-4]
FT={}
for f in json.load(open(P+'小物件.geojson'))['features']:FT.setdefault(f['properties']['kind'],[]).append((np.array(f['geometry']['coordinates'][:2],float),f['properties']['angle']))
# 路边线：车行道跟人行道相接的那一条
_n=RD.buffer(1.1);_w=WK.buffer(.32).buffer(-.64).buffer(.32);WK=unary_union([WK.difference(_n),_w.intersection(_n.buffer(.001))]).buffer(.002).buffer(-.002);WK=unary_union([q for q in polys(WK) if q.area>1.5])
def kerbline():
    o=[]
    for q in polys(WK):
        for R in [q.exterior,*q.interiors]:
            a=shapely.get_coordinates(shapely.segmentize(R,.15));d=np.diff(a,axis=0);l=np.hypot(*d.T);k=l>1e-6;A,B=a[:-1][k],a[1:][k];d=d[k]/l[k][:,None];n=np.c_[d[:,1],-d[:,0]];m=(A+B)/2
            n=n*np.where(shapely.contains_xy(WK,*(m+n*.02).T),-1,1)[:,None];on=shapely.intersects(shapely.linestrings(np.stack([m,m+n*.45],1)),RD_)
            N=len(on);run_=[] # 断口不到半米的连起来
            idx=np.nonzero(on)[0]
            if not len(idx):continue
            L=np.hypot(*(B-A).T);cum=np.r_[0,np.cumsum(L)]
            for x,y in zip(idx,np.roll(idx,-1)):
                g=(cum[y]-cum[x+1])%cum[-1]
                if 0<g<.5:
                    z=(x+1)%N
                    while z!=y:on[z]=True;z=(z+1)%N
            o+=[LineString([p,q_]) for p,q_ in zip(A[on],B[on])]
    return linemerge(o)
RD_=RD.buffer(.04);shapely.prepare(RD_);kl=kerbline()
KL=[g.simplify(.015) for g in(kl.geoms if hasattr(kl,'geoms') else [kl]) if g.length>.6];KLU=unary_union(KL);print('路缘',round(KLU.length),'米',len(KL),'段')
# 降下来的路缘：车门口和过街处。每个：在路缘线上的位置、半宽、外沿要接的高度（离路面）
Zj=json.load(open('/mnt/project-files/story/整平的地/数据/麦丘村/整平.json'))
GT=[(np.array(g['柱子'],float),g['地高'],g['种类']) for g in Zj['大门']];WB=WK.boundary;LOG=[]
# 已经做好的房子：门前那几块石板是它自己的，我们从它的边上接起；高度跟它一样，不跟整平的旧数字
def loc(x0,y0,ry,u0,z0,u1,z1):
    t=math.radians(ry);c,s=math.cos(t),math.sin(t);return Polygon([(x0+u*c+z*s,y0-u*s+z*c) for u,z in((u0,z0),(u1,z0),(u1,z1),(u0,z1))])
OWN=[loc(7287.26,8528.13,231.34,-.875,5.3,1.035,6.115),loc(7287.26,8528.13,231.34,5.345,5.3,8.755,6.255)]
GT=[g for g in GT if min(o.distance(LineString(g[0])) for o in OWN)>.6]
CTRL=[] # (线段, 外沿高出路面, 过渡)
from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
pg=lambda x:Polygon(x['外圈']).buffer(0)
PLAT=unary_union([pg(p) for p in Zj['平台']]);Y90=unary_union([pg(p) for p in Zj['平台'] if p['家']==11090]).buffer(.3);NEAR90=Y90
class AP: # 一块斜口：形状和整平给的高
    def __init__(s,x):
        s.g=pg(x);a=np.unique(np.array(x['点高'],float).round(3),axis=0);_,i=np.unique(a[:,:2].round(2),axis=0,return_index=True);a=a[i];s.n=NearestNDInterpolator(a[:,:2],a[:,2])
        try:s.l=LinearNDInterpolator(a[:,:2],a[:,2])
        except Exception:s.l=None
    def z(s,q):
        r=s.n(q)
        if s.l is not None:v=s.l(q);r=np.where(np.isnan(v),r,v)
        return r
ALL=[(k,AP(x)) for k in('门口的地','人行道铺到墙脚') for x in Zj[k]]
ALL=[(k,a) for k,a in ALL if a.g.area>.01 and not a.g.intersects(Y90) and min(o.distance(a.g) for o in OWN)>.3]
APR=[a for k,a in ALL if k=='门口的地' or a.g.distance(WK)>.05];FOOT=[a for k,a in ALL if not(k=='门口的地' or a.g.distance(WK)>.05)]
AU=unary_union([a.g for a in APR]);EXT=unary_union([a.g for _,a in ALL]);print('斜口',len(APR),'墙脚',len(FOOT),round(EXT.area),'平方米')
for a,h,k in GT:
    s=LineString(a);
    if s.distance(WK)>.9 or s.distance(AU)<1.2:continue
    m=a.mean(0);o=h-float(topo.road(*m));LOG.append((k,m.round(1).tolist(),round(o,2)))
    if abs(o)<.45:CTRL.append((s,min(max(o,-.05),.2)))
DK=[]
def onk(p):
    i=min(range(len(KL)),key=lambda i:KL[i].distance(Point(p)));return i,KL[i].project(Point(p)),KL[i].distance(Point(p))
for p,a in FT.get('dropk',[])+FT.get('dropw',[]):
    i,s,d=onk(p)
    if d>3.5:continue
    w=1.9 # 半宽：车门宽加 0.35
    for g,h,k in GT:
        if np.hypot(*(g.mean(0)-p))<6 and k.startswith('cgate'):w=max(1.5,np.hypot(*(g[1]-g[0]))/2+.35)
    DK.append((i,s,w))
NT=len(DK)
TC=[(p,a) for p,a in FT.get('tactile',[])]
for p,a in TC:
    i,s,d=onk(p);DK.append((i,s,1.25)) if d<3.5 else print('盲道离路缘远',p,d)
print('降口',NT,'过街',len(DK)-NT,'大门接高',len(CTRL),[l for l in LOG if abs(l[2])>.2])
DKP=[(substring(KL[i],max(0,s-w),min(KL[i].length,s+w)),w) for i,s,w in DK]
ss=lambda t:t*t*(3-2*t)
def lift(q):
    """石板面比路面高多少"""
    pt=shapely.points(q);o=np.full(len(q),KH)
    for g,c in CTRL:
        d=shapely.distance(pt,g);w=ss(np.clip(1-(d-.05)/1.25,0,1));o+=w*(c-o)
    rz=None;ins=np.zeros(len(q),bool);val=np.zeros(len(q));best=np.full(len(q),8.)
    for a in APR: # 靠近斜口的石板慢慢接到斜口的高
        b=a.g.bounds;n=np.nonzero((q[:,0]>b[0]-8)&(q[:,0]<b[2]+8)&(q[:,1]>b[1]-8)&(q[:,1]<b[3]+8))[0]
        if not len(n):continue
        d=shapely.distance(pt[n],a.g);k=d<best[n];n=n[k];d=d[k]
        if not len(n):continue
        e=shapely.get_coordinates(shapely.get_point(shapely.shortest_line(a.g,pt[n]),0));best[n]=d;val[n]=a.z(e)-road(e)
    k=best<1.3;w=ss(np.clip(1-best[k]/1.25,0,1));o[k]+=w*(val[k]-o[k]);ins=best<.004
    for g,w in DKP:
        b=g.bounds;n=(q[:,0]>b[0]-4)&(q[:,0]<b[2]+4)&(q[:,1]>b[1]-4)&(q[:,1]<b[3]+4)
        if not n.any():continue
        d=shapely.distance(pt[n],g);dk=shapely.distance(pt[n],KLU)
        t=ss(np.clip((d-dk*.9)/RAMP,0,1)) # 沿路缘离开口多远
        f=np.clip((dk-.05)/1.45,0,1);low=DROP+(o[n]-DROP)*f;k_=ss(np.clip((8.-best[n])/2.,0,1));low=low*(1-k_)+k_*(DROP+(val[n]-DROP)*dk/(dk+best[n]+1e-6));o[n]=low*(1-t)+o[n]*t
    return o
H=lambda q:road(q)+lift(q)
# 一行一行铺
def thin(g,r):
    op=g.buffer(-r,join_style=2).buffer(r*1.02,join_style=2);return g.difference(op)
RW=[.60,.63,.60,.58,.66,.60,.64,.58,.62,.60,.66,.6,.58,.64,.6,.62]
WK=unary_union([WK,EXT]).buffer(.03,join_style=2).buffer(-.03,join_style=2).difference(unary_union([PLAT,RD]).difference(WK)).buffer(0);WK=unary_union([q for q in polys(WK) if q.area>.3])
WB=WK.boundary;WK0=WK;WK=WK.difference(unary_union([o.buffer(-.03,join_style=2) for o in OWN]));W0=WK if AREA is None else WK.intersection(AREA)
cells=[];kst=[];d0=KB;rest=W0.difference(KLU.buffer(KB,quad_segs=12))
def wedge(L,s0,s1,rch,sg=None):
    n=max(1,int(np.ceil((s1-s0)/.25)));S=np.linspace(s0,s1,n+1);p=shapely.get_coordinates(shapely.line_interpolate_point(L,S))
    def nn(s):
        a=shapely.get_coordinates(shapely.line_interpolate_point(L,[max(0,s-.12),min(L.length,s+.12)]));t=a[1]-a[0];t/=np.hypot(*t)+1e-9;return np.array((-t[1],t[0]))
    N=np.array([nn(s) for s in S]);return Polygon(np.r_[p+N*rch,(p-N*rch)[::-1]]).buffer(0)
SPOT=[[] for _ in KL]
def lay(strip,L,ls,row,ph,out,lo,hi):
    x=-ph
    while x<L.length:
        l=rng.uniform(lo,hi);a,b=max(x,0),min(x+l,L.length)
        if L.length-b<lo*.5:b=L.length
        x=b if b==L.length else x+l
        if b-a<.02:continue
        m=L.interpolate((a+b)/2)
        if AREA is not None and not AREA.buffer(1).contains(m):continue
        g=wedge(L,a,b,row)
        g=shapely.intersection(g,strip,grid_size=1e-4)
        for q in polys(g):
            if q.area>.004:out.append([q,ls,a,b])
        if b==L.length:break
raw=[]
for k,w in enumerate(RW):
    strip=KLU.buffer(d0+w,quad_segs=12).intersection(rest);rest=rest.difference(strip).buffer(0)
    t=thin(rest,.085)
    if not t.is_empty:strip=unary_union([strip,t.buffer(.004)]);rest=rest.difference(t.buffer(.004)).buffer(0)
    sh=[]
    for i,L in enumerate(KL):
        R=strip.intersection(L.buffer(d0+w+.3,quad_segs=8))
        if R.is_empty:continue
        o=[]
        for q in polys(R):shapely.prepare(q)
        lay(R,L,i,d0+w+.35,rng.uniform(0,.9),o,.62,1.15)
        sh+=[(c,k) for c in o]
    raw+=sh;d0+=w
    if rest.is_empty or rest.area<.5:break
print('剩下没铺',round(rest.area,1),'行数',k+1,'原始块',len(raw))
# 剩下的宽地方（离路缘很远）：照当地方向铺
def fill(R,out):
    for g in polys(R):
        if g.area<.05:continue
        mr=g.minimum_rotated_rectangle
        if mr.geom_type!='Polygon':continue
        c=np.array(mr.exterior.coords);e=c[1]-c[0] if np.hypot(*(c[1]-c[0]))>np.hypot(*(c[2]-c[1])) else c[2]-c[1];L_=np.hypot(*e);u=e/L_;v=np.array((-u[1],u[0]));o=c[:4].mean(0);ex=abs((c[:4]-o)@u).max();ey=abs((c[:4]-o)@v).max();y=-ey
        while y<ey:
            h=rng.uniform(.56,.66);x=-ex-rng.uniform(0,.9)
            while x<ex:
                l=rng.uniform(.62,1.15);q=Polygon([o+u*a+v*b for a,b in((x,y),(x+l,y),(x+l,y+h),(x,y+h))]).intersection(g)
                for z in polys(q):
                    if z.area>.004:out.append(([z,-1,0,0],99))
                x+=l
            y+=h
fill(rest,raw)
# 不互相压：后来的让先来的；小碎块并进挨着最长的那块
P_=[c[0][0] for c in raw];T=STRtree(P_);keep=list(P_);pairs=T.query(P_,predicate='intersects');cnt=0
for a,b in pairs.T:
    if b<a and keep[a] is not None and keep[b] is not None:
        it=keep[a].intersection(keep[b])
        if it.area>2e-4:
            q=polys(keep[a].difference(keep[b].buffer(.0005)));keep[a]=max(q,key=lambda z:z.area) if q else None;cnt+=1
ok=[i for i,g in enumerate(keep) if g is not None and g.area>.0008];G_=[keep[i] for i in ok]
small=lambda g:g.area<.085 or g.buffer(-.07).is_empty
for rd in range(3):
    T=STRtree(G_);order=sorted([i for i,g in enumerate(G_) if small(g)],key=lambda i:G_[i].area);dead=set();mg=0
    for i in order:
        if i in dead:continue
        g=G_[i].buffer(.012);best=(0.03,None)
        for j in T.query(g):
            if j==i or j in dead:continue
            l=g.intersection(G_[j]).area/.012
            hull=unary_union([G_[i].buffer(.006,join_style=2),G_[j].buffer(.006,join_style=2)]);cv=hull.area/hull.convex_hull.area
            if hull.area<1.15 and l*cv**3>best[0] and cv>.86:best=(l*cv**3,j,hull)
        if best[1] is not None:G_[best[1]]=max(polys(best[2].buffer(-.006,join_style=2)),key=lambda z:z.area);dead.add(i);mg+=1
    G_=[g for i,g in enumerate(G_) if i not in dead];print('并',mg,'剩小块',sum(map(small,G_)))
TAC=[]
for p,a in TC:
    i,s,d=onk(p);q=substring(KL[i],s-1.2,s+1.2).buffer(KB+.62,cap_style=2).difference(KLU.buffer(KB+.02)).intersection(WK);TAC+=polys(q)
if TAC:
    U=unary_union(TAC).buffer(.006);N=[]
    for g in G_:
        if g.intersects(U):N+=[q for q in polys(g.difference(U)) if q.area>.01]
        else:N.append(g)
    G_=N
cover=unary_union([g.buffer(.006) for g in G_]+[KLU.buffer(KB+.01)]+TAC);gap=W0.difference(cover);print('石板',len(G_),'面积',round(sum(g.area for g in G_),1),'没盖到',round(sum(q.area for q in polys(gap) if q.area>.01),2))
MORE=[];fill(unary_union([q.buffer(-.004,join_style=2) for q in polys(gap) if q.area>.02]),MORE);G_+=[m[0][0] for m in MORE if m[0][0].area>.015];print('补上',len(MORE))
import pickle;pickle.dump((G_,TAC,gap),open('/tmp/pv/cells.pkl','wb'))
# ---------- 网格 ----------
CH=32.
class M:
    def __init__(s):s.v=[];s.n=[];s.c=[];s.f=[];s.k=0
    def add(s,v,n,c,f):
        s.v.append(v);s.n.append(n);s.c.append(np.broadcast_to(c,(len(v),3)));s.f.append(np.asarray(f)+s.k);s.k+=len(v)
MS={}
def mm(c,part):return MS.setdefault((int(c[0]//CH),int(c[1]//CH),part),M())
def ring(g,tol=.006):
    g=g.simplify(tol) if tol else g
    a=np.array(shapely.geometry.polygon.orient(g,1).exterior.coords)[:-1];return a
def nrm(a):
    d=np.roll(a,-1,0)-a;d/=np.hypot(*d.T)[:,None]+1e-9;e=np.c_[d[:,1],-d[:,0]];m=e+np.roll(e,1,0);m/=np.hypot(*m.T)[:,None]+1e-9;return m
def fan(a):
    import mapbox_earcut as E;return E.triangulate_float64(a,np.array([len(a)],np.uint32)).reshape(-1,3)
Y3=lambda a,z:np.c_[a[:,0],z,a[:,1]]
def stone(g,zf,col,part,bev=.011,drop=.009,skirt=.03,rnd=.018,tol=.006,dz=None,hard=False):
    """磨圆边的石头：顶面、圆边、侧面"""
    q=g.buffer(-rnd,join_style=2).buffer(rnd,quad_segs=1) if rnd else g
    if q.geom_type!='Polygon':q=max(polys(q),key=lambda z:z.area) if polys(q) else g
    if q.is_empty:q=g
    o=ring(q,tol);i_=q.buffer(-bev,join_style=2)
    if i_.is_empty or i_.geom_type!='Polygon':return
    n=nrm(o);N=len(o)
    # 内圈跟外圈一一对应
    i=o-n*bev/np.clip((n*nrm1(o)).sum(1),.45,1)[:,None]
    z=zf(i);zo=zf(o)
    if dz is not None:z=z+dz;zo=zo+dz
    f=fan(o)[:,::-1]
    k=np.arange(N);k2=(k+1)%N
    V=np.r_[Y3(i,z),Y3(o,zo-drop),Y3(o,zo-skirt)];up=np.tile((0,1.,0),(N,1));sd=np.c_[n[:,0],np.full(N,.62),n[:,1]];sd/=np.linalg.norm(sd,axis=1)[:,None];s0=np.c_[n[:,0],np.zeros(N),n[:,1]]
    F=np.r_[f,np.c_[k,k2,k+N],np.c_[k2,k2+N,k+N],np.c_[k+N,k2+N,k+2*N],np.c_[k2+N,k2+2*N,k+2*N]]
    C=np.r_[np.tile(col,(N,1)),np.tile(col*1.04,(N,1)),np.tile(col*.62,(N,1))]
    if hard: # 侧面看得见的石头：每个面自己的方向，不糊在一起
        e=nrm1(o);e3=np.c_[e[:,0],np.zeros(N),e[:,1]];F=F[:-2*N];a,b=Y3(o,zo-drop),Y3(o,zo-skirt);S=np.stack([a,a[k2],b[k2],b],1).reshape(-1,3);j=np.arange(N)*4
        mm(o.mean(0),part).add(S,np.repeat(e3,4,0),np.tile(np.array([col*.97,col*.97,col*.66,col*.66]),(N,1)),np.r_[np.c_[j,j+1,j+3],np.c_[j+1,j+2,j+3]])
        V=V[:2*N];s0=s0[:0];C=C[:2*N]
    mm(o.mean(0),part).add(V,np.r_[up,sd,s0],C,F)
def nrm1(a):
    d=np.roll(a,-1,0)-a;d/=np.hypot(*d.T)[:,None]+1e-9;return np.c_[d[:,1],-d[:,0]]
def flat(g,zf,col,part,tol=.01,seg=0):
    for q in polys(g):
        r=ring(q,tol)
        if len(r)<3:continue
        mm(r.mean(0),part).add(Y3(r,zf(r)),np.tile((0,1.,0),(len(r),1)),col,fan(r)[:,::-1])
def pick(s=1.):
    return SL[rng.choice(4,p=SW_)]*rng.uniform(.95,1.05)*s
def bend(g):
    """这一块地方有多弯：四角的平面跟真正的面最多差多少"""
    b=g.bounds;a=np.r_[ring(g),shapely.get_coordinates(shapely.line_interpolate_point(g.exterior,np.linspace(0,g.length,9))),[g.centroid.coords[0]]];z=H(a);A=np.c_[a-a.mean(0),np.ones(len(a))];return float(abs(z-A@np.linalg.lstsq(A,z,rcond=None)[0]).max())*2
for g in G_:
    g1=g.buffer(-.0055,join_style=2)
    if g1.geom_type!='Polygon':g1=max(polys(g1),key=lambda z:z.area,default=None)
    if g1 is None or g1.is_empty:continue
    edge=g.distance(WB)<.02;c=pick();t=rng.normal(0,.0016,2);m=np.array(g.centroid.coords[0]);zz=rng.normal(0,.0012)
    zf=lambda a:H(a)+zz+np.clip(((a-m)@t),-.004,.004)
    rs=bend(g1);stone(g1,zf,c,'近_石板',skirt=.26 if edge else .045+rs,hard=edge)
    flat(g.buffer(.03,join_style=2).intersection(WK0),lambda a:H(a)-.016-rs*1.3,JC,'近_缝')
    flat(g.buffer(.0045,join_style=2),lambda a:H(a),c*.975,'远_石板')
# 外沿的侧面（远看、碰撞）
def skirt_(L,zf,part,col,depth):
    a=shapely.get_coordinates(shapely.segmentize(L,2.));d=np.diff(a,axis=0);l=np.hypot(*d.T);ok=l>1e-4;d=d/(l[:,None]+1e-9);n=np.c_[d[:,1],-d[:,0]];A,B=a[:-1][ok],a[1:][ok];n=n[ok]
    mid=(A+B)/2;s=np.where(shapely.contains_xy(WK,*(mid+n*.03).T),-1,1)[:,None];n=n*s
    for p,q,w in zip(A,B,n):
        r=np.array((p,q,q,p));z=zf(np.array((p,q)));z=np.r_[z,z[::-1]-depth];f=[(0,1,2),(0,2,3)];V=Y3(r,z)
        cr=np.cross(V[1]-V[0],V[2]-V[0]);f=f if cr@np.array((w[0],0,w[1]))<0 else [(0,2,1),(0,3,2)]
        mm(p,part).add(V,np.tile((w[0],0,w[1]),(4,1)),col,f)
print("石板网格好了",flush=True)
out_e=W0.boundary.difference(KLU.buffer(.02))
for L in (out_e.geoms if hasattr(out_e,'geoms') else [out_e]):
    if L.length>.05:skirt_(L,H,'远_石板',SL[1]*.7,.26)
ib=WK.buffer(-.022,join_style=2).boundary.difference(KLU.buffer(KB+.03))
if AREA is not None:ib=ib.intersection(AREA)
for L in (ib.geoms if hasattr(ib,'geoms') else [ib]):
    if L.length>.05:skirt_(L,lambda a:H(a)-.016,'近_缝',JC*.9,.25)
# 盲道：一格一格的圆点砖，走到的地方还是平的
def tact():
    for g in TAC:
        m=g.minimum_rotated_rectangle;c=np.array(m.exterior.coords);e=max((c[1]-c[0],c[2]-c[1]),key=lambda v:np.hypot(*v));u=e/np.hypot(*e);v=np.array((-u[1],u[0]));o=c[:4].mean(0);ex=abs((c[:4]-o)@u).max();ey=abs((c[:4]-o)@v).max();nx,ny=max(1,round(2*ex/.3)),max(1,round(2*ey/.3));sx,sy=2*ex/nx,2*ey/ny
        flat(g.buffer(.006),lambda a:H(a)-.011,JC,'近_缝');flat(g,H,YC,'远_石板')
        for i in range(nx):
            for j in range(ny):
                q0=o+u*(-ex+i*sx)+v*(-ey+j*sy);q=Polygon([q0,q0+u*sx,q0+u*sx+v*sy,q0+v*sy]).intersection(g)
                for z in polys(q):
                    if z.area<.006:continue
                    cc=YC*rng.uniform(.95,1.04);stone(z.buffer(-.003,join_style=2),H,cc,'近_石板',bev=.006,drop=.005,rnd=.006)
                    for a in range(5):
                        for b in range(5):
                            p=q0+u*sx*(a+.5)/5+v*sy*(b+.5)/5
                            if z.contains(Point(p).buffer(.014)):stone(Point(p).buffer(.0145,quad_segs=2),lambda w:H(w)+.005,cc*1.05,'近_石板',bev=.005,drop=.003,skirt=.006,rnd=0,tol=0)
tact()
# 路缘石、排水石、落水篦
GR=[]
for i,L in enumerate(KL):
    zs=road(shapely.get_coordinates(shapely.line_interpolate_point(L,np.arange(0,L.length,.5))));k=len(zs)
    low=[j*.5 for j in range(6,k-6) if zs[j]<=zs[max(0,j-16):j+17].min()+1e-4]
    c=[];
    for s in low+list(np.arange(rng.uniform(6,12),L.length-3,19.)):
        p=L.interpolate(s)
        if any(p.distance(g)<w*.2+1.6 for g,w in DKP):continue
        if all(min(abs(s-t),L.length-abs(s-t))>(9 if s in low else 11) for t in c):c.append(s)
    GR.append(c)
print('落水篦',sum(map(len,GR)))
inA=lambda p:AREA is None or AREA.contains(p)
def side(L,s0,s1,d0,d1):
    """路缘线旁边的一块，d>0 在人行道里，d<0 在路上"""
    n=max(1,int(np.ceil((s1-s0)/.3)));S=np.linspace(s0,s1,n+1);p=shapely.get_coordinates(shapely.line_interpolate_point(L,S))
    a=shapely.get_coordinates(shapely.line_interpolate_point(L,np.clip(S-.1,0,L.length)));b=shapely.get_coordinates(shapely.line_interpolate_point(L,np.clip(S+.1,0,L.length)))
    if L.is_closed:
        a=shapely.get_coordinates(shapely.line_interpolate_point(L,(S-.1)%L.length));b=shapely.get_coordinates(shapely.line_interpolate_point(L,(S+.1)%L.length))
    t=b-a;t/=np.hypot(*t.T)[:,None]+1e-9;n_=np.c_[-t[:,1],t[:,0]];n_*=SG[id(L)];return Polygon(np.r_[p+n_*d0,(p+n_*d1)[::-1]]).buffer(0)
SG={}
for L in KL:
    S=np.linspace(.5,L.length-.5,9);r=0
    for s in S:
        a,b=[np.array(L.interpolate(s+e).coords[0]) for e in(-.05,.05)];t=(b-a)/np.hypot(*(b-a));r+=1 if WK.contains(Point((a+b)/2+np.array((-t[1],t[0]))*.1)) else -1
    SG[id(L)]=1 if r>0 else -1
def big(g):
    q=polys(g);return max(q,key=lambda z:z.area) if q else None
def run(L,lo,hi):
    x=0
    while x<L.length-1e-6:
        l=rng.uniform(lo,hi);b=x+l if L.length-x-l>lo*.6 else L.length;yield x,b;x=b
nk=ns=0
for i,L in enumerate(KL):
    for a,b in run(L,.82,1.06):
        m=L.interpolate((a+b)/2)
        if not inA(m):continue
        # 转弯处切短，看得出是弧形
        g=side(L,a,b,0,KB)
        if g.is_empty:continue
        c=KC*rng.uniform(.94,1.05);g1=big(g.buffer(-.004,join_style=2))
        if g1 is None:continue
        stone(g1,H,c,'近_路缘',bev=.018,drop=.014,skirt=.30,rnd=.006,hard=True);nk+=1
        flat(g.buffer(.03).intersection(WK),lambda p:H(p)-.022,JC,'近_缝');flat(g,H,c,'远_石板')
    a=shapely.get_coordinates(shapely.segmentize(L,1.0));
    if AREA is None or L.intersects(AREA):
        LL=L if AREA is None else L.intersection(AREA)
        for q in (LL.geoms if hasattr(LL,'geoms') else [LL]):skirt_(q,H,'远_石板',KC*.86,.3)
    hole=[(s-.24,s+.24) for s in GR[i]]
    for r,(e0,e1) in enumerate(((-.17,0),(-.34,-.17))):
        for a,b in run(L,.19,.27):
            m=L.interpolate((a+b)/2)
            if not inA(m) or any(a<h1 and b>h0 for h0,h1 in hole):continue
            g=side(L,a,b,e0,e1).difference(WK)
            g1=big(g.buffer(-.005,join_style=2))
            if g1 is None or g1.area<.006 or g1.centroid.distance(RD)>.26:continue
            c=DC*rng.uniform(.9,1.08);e=.021-.005*(r==0)
            stone(g1,lambda p:road(p)+e,c,'近_排水石',bev=.014,drop=.009,skirt=.03,rnd=0);ns+=1
    for a,b in run(L,.9,1.1):
        if not inA(L.interpolate((a+b)/2)):continue
        g=side(L,a,b,-.345,0).difference(WK).intersection(RD.buffer(.30));flat(g,lambda p:road(p)+.010,JC*.92,'近_缝');flat(g,lambda p:road(p)+.014,DC*.97,'远_石板')
    for s in GR[i]:
        if not inA(L.interpolate(s)):continue
        g=side(L,s-.25,s+.25,-.345,-.004);flat(g,lambda p:road(p)+.013,HC,'近_排水石');zf=lambda p:road(p)+.022
        flat(g,lambda p:road(p)+.0155,IC*.8,'远_石板')
        for z in (side(L,s-.25,s+.25,-.345,-.315),side(L,s-.25,s+.25,-.034,-.004),side(L,s-.25,s-.22,-.315,-.034),side(L,s+.22,s+.25,-.315,-.034)):stone(big(z),zf,IC,'近_排水石',bev=.005,drop=.004,skirt=.014,rnd=.002)
        for j in range(9):
            t=s-.22+.44*(j+1)/10;stone(big(side(L,t-.011,t+.011,-.317,-.032)),zf,IC*1.05,'近_排水石',bev=.005,drop=.004,skirt=.012,rnd=0)
print('路缘石',nk,'排水石',ns)
# 碰撞：一米一格的平顺面，加四周的侧面。不用一块一块的石板，走路不会绊
def dens(g):
    dz=unary_union([q.buffer(2.) for q,_ in DKP]);shapely.prepare(dz)
    def rg(r):
        a=np.array(r.coords);o=[]
        for p,q in zip(a[:-1],a[1:]):
            l=np.hypot(*(q-p));n=max(1,int(math.ceil(l/(.2 if dz.intersects(LineString([p,q])) else 2.)))) ;o+=[p+(q-p)*t for t in np.arange(n)/n]
        return o
    return unary_union([Polygon(rg(q.exterior),[rg(i) for i in q.interiors]) for q in polys(g)])
Wc=dens(W0.simplify(.02));HC_=lambda a:H(a)-np.clip((KH-lift(a))/(KH-DROP),0,1)*(DROP+.015) # 降下来的地方碰撞跟路面齐平
b=W0.bounds
for x in np.arange(math.floor(b[0]),b[2],1.):
    col_=Wc.intersection(box(x,b[1]-1,x+1,b[3]+1))
    if col_.is_empty:continue
    c=col_.bounds
    for y in np.arange(math.floor(c[1]),c[3],1.):flat(col_.intersection(box(x,y,x+1,y+1)),HC_,JC,'碰撞',0)
_lo=unary_union([q.buffer(.45,cap_style=2) for q,_ in DKP]) # 降到跟路面齐平的那几米不要竖的面，不然脚会顶住
cb=Wc.boundary.difference(_lo)
for L in (cb.geoms if hasattr(cb,'geoms') else [cb]):
    if L.length>.02:skirt_(L,HC_,'碰撞',JC,.3)
# ---------- 写 glb ----------
def glb(path,parts,org):
    J=dict(asset=dict(version='2.0',generator='little-leaf pavement'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],accessors=[],bufferViews=[],buffers=[],materials=[]);B=bytearray();mt={}
    def acc(a,ct,ty,tg,norm=False,mm_=False):
        while len(B)%4:B.append(0)
        J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes,target=tg));B.extend(a.tobytes());d=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a) if ty!='SCALAR' else a.size,type=ty)
        if norm:d['normalized']=True
        if mm_:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        J['accessors'].append(d);return len(J['accessors'])-1
    for name,m in parts:
        v=np.concatenate(m.v)-org;n=np.concatenate(m.n);c=np.concatenate(m.c);f=np.concatenate(m.f)
        if name not in mt:mt[name]=len(mt);J['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],metallicFactor=0,roughnessFactor=1)))
        cc=np.r_['1',np.clip(c,0,1),np.ones((len(c),1))];cc=(cc*255+.5).astype('<u1')
        at=dict(POSITION=acc(v.astype('<f4'),5126,'VEC3',34962,mm_=True),NORMAL=acc(n.astype('<f4'),5126,'VEC3',34962),COLOR_0=acc(cc,5121,'VEC4',34962,True))
        ix=acc(f.astype('<u2' if len(v)<65535 else '<u4').ravel(),5123 if len(v)<65535 else 5125,'SCALAR',34963)
        J['meshes'].append(dict(name=name,primitives=[dict(attributes=at,indices=ix,material=mt[name])]));J['nodes'].append(dict(name=name,mesh=len(J['meshes'])-1));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(B)%4:B.append(0)
    J['buffers']=[dict(byteLength=len(B))];js=json.dumps(J,ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,20+len(js)+8+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+B);return len(B)
os.makedirs(OUT,exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.glb'):os.remove(OUT+'/'+f)
idx=[];tot=0;tris=dict()
for cx,cy in sorted({k[:2] for k in MS}):
    p=[(k[2],MS[k]) for k in sorted(MS) if k[:2]==(cx,cy)];z=np.concatenate([np.concatenate(m.v)[:,1] for _,m in p]);org=np.array(((cx+.5)*CH,round(float(np.median(z)),2),(cy+.5)*CH));n='pave_%d_%d.glb'%(cx,cy);tot+=glb(OUT+'/'+n,p,org);idx.append([n,org.tolist()])
    for a,m in p:tris[a]=tris.get(a,0)+sum(map(len,m.f))
json.dump(idx,open(OUT+'/index.json','w'));print('块',len(idx),'大小 MB',round(tot/1e6,1),'三角形',tris)
# ---------- 检查 ----------
if AREA is None:
    rep=[]
    for g,w in DKP:
        m=g.interpolate(.5,normalized=True);p=np.array(m.coords[0]);a,b=[np.array(g.interpolate(t,normalized=True).coords[0]) for t in(.45,.55)];t=(b-a)/np.hypot(*(b-a));n=np.array((-t[1],t[0]));n*=1 if WK.contains(Point(p+n*.1)) else -1
        d=np.arange(.05,2.0,.1);q=p+d[:,None]*n;q=q[shapely.contains_xy(WK,*q.T)]
        if len(q)<3:continue
        z=lift(q);rep.append((round(float(lift(p[None]+n*.05)[0]),3),round(float(abs(np.diff(z)).max()/.1),3),p.round(1).tolist()))
    r=np.array([(a,b) for a,b,_ in rep]);print('降口前沿高',r[:,0].min(),r[:,0].max(),'进门方向最陡',np.percentile(r[:,1],[50,90,100]).round(3),[x for x in rep if x[1]>.14][:8])
    o=[]
    for s_,c in CTRL:
        a=np.array(s_.interpolate(.5,normalized=True).coords[0]);e=np.array(shapely.ops.nearest_points(WK,Point(a))[0].coords[0]);o.append(float(lift(e[None])[0]-c))
    print('大门口跟石板差',np.percentile(np.abs(o),[50,90,100]).round(3))
    json.dump(dict(石板=len(G_),面积=round(sum(g.area for g in G_)),路缘石=nk,排水石=ns,落水篦=sum(map(len,GR)),降口=len(DKP),路缘米=round(KLU.length),大门差太多=[l for l in LOG if abs(l[2])>.2]),open(OUT+'/count.json','w'),ensure_ascii=False)
    import pickle;pickle.dump(dict(G=G_,T=TAC,K=KL,GR=GR,DK=[(g,w) for g,w in DKP],WK=WK,RD=RD,SG=[SG[id(L)] for L in KL]),open('/tmp/pv/all.pkl','wb'))
