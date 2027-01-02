"""枫林隧28：把真实的铁路、河、地形读进来，定下洞口、翼墙、坡、小路的位置。坐标：地图 x、地图 y、海拔。"""
import sys,json,numpy as np,shapely as sh,shapely.ops
from shapely.geometry import LineString,Polygon,Point,box
from scipy.interpolate import RBFInterpolator,RegularGridInterpolator
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
import triangle as TR
I='/tmp/tn/in/'
from PIL import Image
X0,Y0=23946,5976
Z=np.array(Image.open(I+'高度图_16位.png')).astype(float)/50-200
WH=np.array(Image.open(I+'水面高度图_16位.png')).astype(float);WH=np.where(WH>0,WH/50-200,np.nan)
H=json.load(open(I+'铁路高度.json'))['铁路分段'];J=lambda n:json.load(open(I+n))['features']
def hm(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));return map_coordinates(Z,[(np.atleast_1d(y)-Y0)/6-.5,(np.atleast_1d(x)-X0)/6-.5],order=1,mode='nearest').reshape(x.shape)
river=[sh.make_valid(sh.geometry.shape(f['geometry'])) for f in J('水面.geojson') if f['properties'].get('kind')=='river'];river=max(river,key=lambda g:g.intersection(box(24980,7150,25060,7280)).area)
# ---- 铁路：线形取自 铁路.geojson，高度取自 铁路高度.json
pts=np.array([(p[0],p[1],p[2]) for g in H for p in (g['点'] if isinstance(g,dict) else g)]) if isinstance(H[0],dict) and '点' in H[0] else None
if pts is None:
    L=[]
    def walk(o):
        if isinstance(o,list) and len(o)>=3 and all(isinstance(v,(int,float)) for v in o[:3]):L.append(o[:3])
        elif isinstance(o,dict):[walk(v) for v in o.values()]
        elif isinstance(o,list):[walk(v) for v in o]
    walk(H);pts=np.array(L,float)
def line(c,x0,x1,step=.5,sm=3):
    g=LineString(c);n=int(g.length/step)+1;q=np.array([g.interpolate(t).coords[0] for t in np.linspace(0,g.length,n)])
    p=np.pad(q,((30,30),(0,0)),mode='reflect',reflect_type='odd');q=gaussian_filter1d(p,sm/step,axis=0)[30:-30]
    o=[]
    for a in q:
        d=np.hypot(*(pts[:,:2]-a).T);k=d<1.2
        o.append(np.nan if not k.any() else (pts[k,2]/(d[k]+.02)).sum()/(1/(d[k]+.02)).sum())
    o=np.array(o);ok=~np.isnan(o);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];z=gaussian_filter1d(np.interp(s,s[ok],o[ok]),3/step,mode='nearest')
    k=(q[:,0]>=x0)&(q[:,0]<=x1);return np.c_[q,z][k]
RW={tuple(np.round(f['geometry']['coordinates'][0],0)):f for f in J('铁路.geojson')}
def raw(a,b):    # 找经过这一段的线
    for f in J('铁路.geojson'):
        g=sh.geometry.shape(f['geometry'])
        for q in sh.get_parts(g):
            if q.distance(Point(a))<.6 and q.distance(Point(b))<.6:q=max(sh.get_parts(q.intersection(box(24850,7120,25200,7300))),key=lambda t:t.length);return np.array(q.coords)[:,:2]
PX0,PX1=24948.,25108.
R=line(raw((24930,7206),(25080,7205.8)),24930,25130);S=line(raw((24996,7219.1),(25069.4,7210)),24925,25100.5,sm=4);A=line(raw((24965,7222.8),(24981.8,7221.5)),24925,24989.5,sm=3)
if R[0,0]>R[-1,0]:R=R[::-1]
if S[0,0]>S[-1,0]:S=S[::-1]
if A[0,0]>A[-1,0]:A=A[::-1]
# 两条轨道并到一起的地方，高度要一样
def join(a,b):
    d=np.hypot(a[:,None,0]-b[None,:,0],a[:,None,1]-b[None,:,1]);i=d.argmin(1);m=d.min(1);w=np.clip((4.2-m)/2.4,0,1);w=w*w*(3-2*w);a[:,2]=a[:,2]*(1-w)+b[i,2]*w
join(A,S);join(S[S[:,0]>25060],R);_k=S[:,0]>25060;_t=S[_k].copy();join(_t,R);S[_k]=_t
def at(L,x):
    i=np.clip(np.searchsorted(L[:,0],x),1,len(L)-1);t=(x-L[i-1,0])/(L[i,0]-L[i-1,0]);p=L[i-1]*(1-t)+L[i]*t;d=L[min(i+2,len(L)-1),:2]-L[max(i-3,0),:2];return p,d/np.hypot(*d)
# ---- 洞口
pw,dw=at(S,24990.);pe,de=at(S,25046.);bis=de+np.array([1.,0]);bis/=np.hypot(*bis)
COP=18.45                                  # 两岸洞口压顶的高
class Por:pass
def por(c,out,half0,half1,rail):          # out：朝外的方向；r：面对洞口往外看时的右手
    p=Por();p.c=np.array(c,float);p.o=np.array(out,float);p.r=np.array([-p.o[1],p.o[0]]);p.a,p.b=half0,half1;p.rail=rail;p.xy=lambda s,t=0.,p=p:p.c+p.r*s+p.o*t;return p
W=por(pw[:2],-dw,-5.,5.,pw[2])
# 东岸：一面墙两个洞
ry=R[0,1];tR=((pe[:2]-np.array([0,ry]))@bis)/bis[0];eR=np.array([tR,ry]);E=por((pe[:2]+eR)/2,bis,-1,1,(pe[2]+at(R,tR)[0][2])/2)
sS=(pe[:2]-E.c)@E.r;sR=(eR-E.c)@E.r;E.a=min(sS,sR)-5.;E.b=max(sS,sR)+5.;E.cs=sorted([(sS,pe[2]),(sR,at(R,tR)[0][2])]);W.cs=[(0.,pw[2])];W.nm,E.nm='西岸','东岸'
# ---- 翼墙：从墩子外侧往外、往下
def wing(p,side,ang,L,end):
    s=p.a if side<0 else p.b;a=np.radians(ang);o=p.xy(s+side*.10,-.05);u=p.o*np.cos(a)+p.r*side*np.sin(a);return dict(o=o,u=u,L=L,z0=COP-.15,z1=end,side=side,n=(p.o*np.sin(a)-p.r*side*np.cos(a)),por=p)   # n 朝轨道
WG=[wing(W,1,7,8.6,None),wing(W,-1,30,9.6,None),wing(E,-1,30,9.6,None),wing(E,1,30,9.6,None)]
# ---- 地面
TK=[R[(R[:,0]>tR)],S[S[:,0]<24990],S[S[:,0]>25046],A]
allp=np.vstack([t[(t[:,0]>PX0-25)] for t in TK])
def railz(x,y):        # 离得近的轨道高度说了算
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));o=np.zeros(x.shape).ravel();P=np.c_[x.ravel(),y.ravel()]
    for i in range(0,len(P),20000):
        d=((P[i:i+20000,None]-allp[None,:,:2])**2).sum(2);w=1/(d+.3)**2;o[i:i+20000]=(w*allp[:,2]).sum(1)/w.sum(1)
    return o.reshape(x.shape)
for w in WG:
    q=w['o']+w['u']*w['L'];w['tip']=q;w['z1']=float(railz(*q))-.55+.75
BED=.55                                    # 路基比轨面低
def zone(p):
    a,b=[w for w in WG if w['por'] is p];a,b=(a,b) if a['side']<0 else (b,a);return Polygon([a['o'],a['tip'],b['tip'],b['o']]).buffer(.0)
ZW,ZE=zone(W),zone(E);front=sh.union_all([ZW,ZE])
def flare(w):        # 翼墙尖到正常路堑宽度，慢慢收窄
    p=w['por'];a=w['tip'];k=10.;f=min(TK,key=lambda t:np.hypot(*(t[:,:2]-(a+p.o*k)).T).min());LS=sh.union_all([LineString(t[:,:2]) for t in TK]).buffer(4.3);b=a+p.o*k;m=a+p.r*(-w['side'])*6;m2=m+p.o*k;q=LineString([b,m2]).intersection(LS);c=np.array(sh.ops.nearest_points(Point(b),LS)[1].coords[0]);return Polygon([a,c,m2,m])
toe=sh.union_all([LineString(t[:,:2]).buffer(4.3,cap_style=2) for t in TK]+[ZW,ZE]+[flare(w).buffer(0) for w in WG]);toe=toe.union(toe.buffer(6).buffer(-6).difference(sh.union_all([LineString([w['o'],w['tip']]).buffer(6) for w in WG]))).buffer(0)
toe=toe.difference(sh.union_all([Polygon([p.xy(-40,-.0),p.xy(40,-.0),p.xy(40,-30),p.xy(-40,-30)]) for p in(W,E)]))
toe=max(sh.get_parts(toe),key=lambda g:g.area) if False else toe
PATCH=Polygon([(PX0,7201.6),(24966,7199.6),(24970.5,7198.9),(24983,7198.4),(24984.5,7188),(25006,7183.5),(25027,7181),(25037,7180),(25050,7175.5),(PX1,7175.5),(PX1,7241),(25072,7243),(25060,7250),(25000,7256),(PX0,7256)])
# 没挖过的地：挖开的、河里的格子不算，别的格子平滑接过去
gx=X0+6*np.arange(Z.shape[1])+3;gy=Y0+6*np.arange(Z.shape[0])+3
i0,i1=np.searchsorted(gx,[24895,25165]);j0,j1=np.searchsorted(gy,[7140,7290]);GX,GY=np.meshgrid(gx[i0:i1],gy[j0:j1]);GZ=Z[j0:j1,i0:i1]
cut=sh.union_all([box(24890,7203,25001,7246.5),box(25033,7181,25170,7229.5),river.buffer(3.5)])
k=~sh.contains_xy(cut,GX.ravel(),GY.ravel());bp=[(x,y,18.4) for x in(24991,24997) for y in np.arange(7206,7238,4.)]+[(x,y,18.4) for x in(25036,25043) for y in np.arange(7199,7224,4.)]
P=np.r_[np.c_[GX.ravel()[k],GY.ravel()[k],GZ.ravel()[k]],bp];NAT=RBFInterpolator(P[:,:2],P[:,2],kernel='thin_plate_spline',smoothing=6.,neighbors=90)
CE=.25;ox,oy=PX0-4,7171.5;nx,ny=int((PX1-PX0+8)/CE)+1,int(89/CE)+1;X,Y=np.meshgrid(ox+CE*np.arange(nx),oy+CE*np.arange(ny))
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
smin=lambda a,b,k:np.minimum(a,b)-(lambda h:h*h*k/4)(np.maximum(k-np.abs(a-b),0)/k)
smax=lambda a,b,k:-smin(-a,-b,k)
pt=sh.points(X,Y);sh.prepare(toe)
c=4;n_=NAT(np.c_[X[::c,::c].ravel(),Y[::c,::c].ravel()]).reshape(X[::c,::c].shape);N=map_coordinates(n_,[np.arange(ny)[:,None]/c+0*X,np.arange(nx)[None]/c+0*X],order=1,mode='nearest')
d=sh.distance(toe,pt);rz=railz(X[::2,::2],Y[::2,::2]);rz=map_coordinates(rz,[np.arange(ny)[:,None]/2+0*X,np.arange(nx)[None]/2+0*X],order=1,mode='nearest');F=rz-BED
# 坡度：一般 1:1.25，西岸北边紧挨着环线隧道，1:1.05
sl=.80+.20*ss((7222-Y)/6)*ss((25000-X)/6);hc=F+sl*(np.sqrt(d*d+1.1**2)-1.1)
# 护岸：河边一条石墙，水面之上 70 厘米左右
wy=np.array([(Y0+6*j+3,np.nanmean(WH[j,i0:i1])) for j in range(j0,j1) if np.isfinite(WH[j,i0:i1]).any()])
waterz=lambda y:np.interp(y,wy[:,0],gaussian_filter1d(wy[:,1],1.2))
dr=sh.distance(river,pt);ins=sh.contains_xy(river,X,Y);edge=sh.distance(river.boundary,pt)
_g=ss((Y-7184.5)/5)*ss((7248.5-Y)/5);bank=waterz(Y)+.12+.60*_g;N=np.where(ins,bank,N);N=smin(N,bank+.16*np.maximum(dr-4.5,0)**1.25,1.2);N=smax(N,bank+.02,.25)
# 洞口后面的平地
for p in(W,E):
    u=(X-p.c[0])*p.o[0]+(Y-p.c[1])*p.o[1];s=(X-p.c[0])*p.r[0]+(Y-p.c[1])*p.r[1];w=ss((u+14)/5)*ss((3.-u)/3)*ss((s-p.a+7)/6)*ss((p.b+7-s)/6);N=N*(1-w)+(COP-.10)*w
TOP=smin(N,hc,2.2)
for w in WG:
    vx,vy=X-w['o'][0],Y-w['o'][1];tt=vx*w['u'][0]+vy*w['u'][1];nn=-(vx*w['n'][0]+vy*w['n'][1]);t=np.clip(tt,0,w['L']);wt=w['z0']-.30+(w['z1']-w['z0'])*t/w['L']-1.15*np.maximum(tt-w['L'],0)-3*np.maximum(-tt-2.5,0)+.42*np.maximum(nn-.35,0)-9*np.maximum(-1.2-nn,0);TOP=smax(TOP,smin(N,wt,.8),.4)
for p in(W,E):
    u=(X-p.c[0])*p.o[0]+(Y-p.c[1])*p.o[1];s_=(X-p.c[0])*p.r[0]+(Y-p.c[1])*p.r[1];TOP=smax(TOP,smin(N,COP-.12-np.where(u>-.35,3.2,.75)*np.maximum(np.maximum(p.a-s_,s_-p.b)-.25,0)+1.1*np.clip(-u,0,14)-3*np.maximum(-u-14,0)-9*np.maximum(u-1.2,0),.8),.4)
yy=np.abs(Y-7206);rr=map_coordinates(rz*0+np.interp(X,R[:,0],R[:,2]),[np.arange(ny)[:,None]+0*X,np.arange(nx)[None]+0*X],order=0);cov=rr+3.8+np.sqrt(np.maximum(3.65**2-np.minimum(yy,3.)**2,0))-1.25*np.maximum(yy-3.,0);TOP=np.where(X<25030,smax(TOP,cov+.05,.5),TOP)
TOPs=gaussian_filter(TOP,1.1/CE*.5)
# 墙背后不能高出墙顶，也不能低太多
TOP=TOPs;beh=np.zeros(X.shape,bool)
for w in WG:
    vx,vy=X-w['o'][0],Y-w['o'][1];tt=vx*w['u'][0]+vy*w['u'][1];nn=-(vx*w['n'][0]+vy*w['n'][1]);beh|=(nn>np.where(tt>w['L']-1.6,-.02,-.55))&(nn<12)&(tt<w['L']-.1)&(tt>-12)
for p in(W,E):beh|=(((X-p.c[0])*p.o[0]+(Y-p.c[1])*p.o[1])<.55)&(np.hypot(X-p.c[0],Y-p.c[1])<22)
FR=F+sl*(np.sqrt(d*d+1.1**2)-1.1);_w=ss(d/2.2);TOP=np.where(beh,TOP,smin(N,FR,2.2)*(1-_w)+TOP*_w);_q=ss((dr-.55)/2.6);TOP=np.where(np.minimum(sh.distance(ZW,pt),sh.distance(ZE,pt))>4,(bank-.02)*(1-_q)+TOP*_q,TOP)
FR=smin(N,FR,2.2)
# 河床：隧道上面铺高到 16.95
bedn=gaussian_filter(np.minimum(hm(X,Y),waterz(Y)-1.0),4);dt=np.minimum(sh.distance(LineString(S[:,:2]),pt),sh.distance(LineString(R[:,:2]),pt));bed=np.maximum(bedn,16.98-.20*np.maximum(dt-3.4,0)**1.1);bed=gaussian_filter(bed,2);bed=np.minimum(bed,waterz(Y)-.45)
# 跟外面老地面接的一圈
wb=ss(sh.distance(PATCH.boundary,pt)/7.)*sh.contains_xy(PATCH,X,Y);h0=np.minimum(hm(X,Y),F+sl*(np.sqrt(d*d+1.1**2)-1.1)+.0);TOP=h0*(1-wb)+TOP*wb;FR=h0*(1-wb)+FR*wb;bed=np.minimum(h0,waterz(Y)-.3)*(1-wb)+bed*wb
def samp(G):
    def f(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));return map_coordinates(G,[(np.atleast_1d(y)-oy)/CE,(np.atleast_1d(x)-ox)/CE],order=1,mode='nearest').reshape(x.shape)
    return f
GZ_=np.where(sh.contains_xy(front,X,Y),FR,TOP);top,frt,bedf,nat=samp(TOP),samp(FR),samp(bed),samp(N)
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    print('W',pw,dw,'E',pe,eR,'E.a',E.a,E.b,E.cs,'rail',W.rail,E.rail);print([ (w['tip'],w['z1']) for w in WG])
    G=np.where(ins,bed,np.where(sh.contains_xy(front,X,Y),FR,TOP));G[~sh.contains_xy(PATCH,X,Y)]=np.nan
    f,a=plt.subplots(figsize=(17,9));q=a.contourf(X,Y,G,np.arange(9.5,24,.5),cmap='YlGn_r');a.contour(X,Y,G,np.arange(10,24,1),colors='k',linewidths=.4)
    for t in(R,S,A):a.plot(t[:,0],t[:,1],'r',lw=1)
    for w in WG:a.plot(*zip(w['o'],w['tip']),'b',lw=3)
    for g in sh.get_parts(toe):a.plot(*g.exterior.xy,'m',lw=.8)
    a.plot(*river.exterior.xy,'c');a.set_xlim(PX0-3,PX1+3);a.set_ylim(7258,7172);a.set_aspect('equal');plt.colorbar(q);f.tight_layout();f.savefig('/tmp/tn/lay.png',dpi=70)
    for nm,L in(('R',R),('S',S)):
        x=np.arange(24990,25046,4.);print(nm,[f"{at(L,v)[0][2]+6.85:.1f}<{float(top(*at(L,v)[0][:2])) if not river.contains(Point(at(L,v)[0][:2])) else float(bedf(*at(L,v)[0][:2])):.1f}" for v in x])
    x=np.arange(24950,24992,4.);print('R haunch',[f"{float(top(v,7208.6)):.1f}" for v in x]); print('S-R',[(round(v),round(at(S,v)[0][2],2),round(at(R,v)[0][2],2)) for v in (25050,25060,25070,25080,25090,25099)])

