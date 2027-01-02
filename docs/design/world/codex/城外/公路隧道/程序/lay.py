"""公路隧道：中线、断面、洞口的位置。全部尺寸在这里。坐标：地图 x、地图 y、海拔"""
import sys,json,math,numpy as np
sys.path[:0]=['/home/user/m','/home/user/tn/mk']
import cfg;from cfg import OUT,ROOT,KEY
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
import os
os.chdir('/home/user/m')
from prof import hh as hm,R as ROADS
ROAD,SA,SB=cfg.Q['road'],cfg.Q['a'],cfg.Q['b']          # 道路高度.json 的第几条、从第几米到第几米，在 cfg.py
# ---- 断面（离中线多远、离路面多高）
RH=ROADS[ROAD]['宽']/2      # 路面一半宽：大路 6.0，乡道 3.6 或 3.2
NAR=RH<5     # 窄的乡道
KB=RH+.18     # 路缘石外边
W=RH+(1.2 if NAR else 1.5)       # 净宽一半：大路 7.5
KM_=KB+(W-KB)/2 if NAR else 6.84     # 走道两排石板的缝
RL_=RH+.32     # 栏杆
HK=.14      # 走道比路中间高
HD=2.85     # 墙板顶
SPR=3.30    # 起拱
RISE=2.60 if NAR else 3.50   # 拱高，洞顶大路 6.80、乡道 5.90
CR=SPR+RISE
LANE=RH-.45 if NAR else 3.60   # 边线
LAMP=10.;RIB=10.
P_=np.array(ROADS[ROAD]['线形'],float)
if '接' in cfg.Q:P_=np.r_[P_,np.array(ROADS[cfg.Q['接']]['线形'],float)[::-1][1:]]          # 路在洞口外就到头、换成另一条路的，接着那条画
d_=np.r_[0,np.cumsum(np.hypot(*np.diff(P_[:,:2],axis=0).T))]
cs=CubicSpline(d_,P_[:,:2]);cz=PchipInterpolator(d_,P_[:,2])
s0=np.arange(SA-80,min(SB+60,d_[-1]-1),.1);q=cs(s0);L0=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
if 'org' in cfg.Q:OX,OZ=cfg.Q['org']
else:OX,OZ=(float(round(v/10)*10) for v in cs((SA+SB)/2))
kA,kB=np.interp([SA,SB],s0,L0);S_=np.arange(-kA,L0[-1]-kA,.25);f=np.interp(S_+kA,L0,s0)          # S：从东口的墙面量起
from scipy.ndimage import gaussian_filter1d
XY=cs(f);_g=gaussian_filter1d(XY,24,axis=0,mode='nearest');_w=np.clip(np.minimum(S_-3,(kB-kA)-3-S_)/12,0,1)[:,None];_w=_w*_w*(3-2*_w);XY=XY*(1-_w)+_g*_w          # 洞里把线形顺一顺，离原来的线最多几十厘米；洞口两头不动
ZZ=gaussian_filter1d(cz(f),16,mode='nearest');LEN=kB-kA;DEV=float(np.hypot(*(XY-cs(f)).T).max())
TT=np.gradient(XY,axis=0);TT/=np.hypot(*TT.T)[:,None];NN=np.c_[-TT[:,1],TT[:,0]]
CURV=np.gradient(np.unwrap(np.arctan2(TT[:,1],TT[:,0])),.25);CURV=gaussian_filter1d(CURV,12)
def at(s):
    s=np.asarray(s,float);i=lambda a:np.interp(s,S_,a);return np.stack([i(XY[:,0]),i(XY[:,1]),i(ZZ)],-1),np.stack([i(NN[:,0]),i(NN[:,1])],-1),np.stack([i(TT[:,0]),i(TT[:,1])],-1)
KT=cKDTree(XY)
def sx(x,y):          # 地图点 -> 沿线第几米、右边多远、那里的路面高
    p=np.c_[np.ravel(x),np.ravel(y)];_,i=KT.query(p);v=p-XY[i];return S_[i]+(v*TT[i]).sum(1),(v*NN[i]).sum(1),ZZ[i]
def crossfall(s,x):  # 路面往两边低百分之一，洞口 6 米里慢慢变平，接外面的路
    k=np.clip(np.minimum(s,LEN-s)/6,0,1);return -.01*np.abs(x)*k
class Por:
    def __init__(p,s,sg,nm):
        c,n,t=at(s);p.s=s;p.c=c[:2];p.z=float(c[2]);p.o=-t*sg;p.o/=np.hypot(*p.o);p.r=np.array([-p.o[1],p.o[0]]);p.nm=nm;p.sg=sg
    def xy(p,x,t=0.):return p.c+p.r*x+p.o*t
    def loc(p,x,y):v=np.c_[np.ravel(x),np.ravel(y)]-p.c;return v@p.r,v@p.o
def _side(p):a=math.degrees(math.atan2(p[0],-p[1]))%360;return '北东南西'[int((a+45)//90)%4]+'口'
PO=[Por(0.,1,''),Por(LEN,-1,'')]
for p,n in zip(PO,cfg.Q.get('口') or [_side(p.o) for p in PO]):p.nm=n
if PO[0].nm==PO[1].nm:PO[0].nm+='甲';PO[1].nm+='乙'
LONG=2 if LEN>300 else 1 if LEN>150 else 0          # 0 短、1 中、2 长：里面的设备按这个加
TH=.9;PW=W+2.8;COP=CR+1.55;WL=7.5 if NAR else 9.5;WA=.62      # 墙厚、墙一半宽、压顶底、翼墙长、翼墙往外张开的斜度(横/纵)
# ---- 补土的范围：两边各 34 米，山低的地方更宽，让坡慢慢接到原来的地；两头各 20 米；洞口外面是深谷（接桥）的，往外放一个小土台再往下斜。别的路让开
def _ext():
    import shapely as sh
    from shapely.geometry import LineString as LS,Polygon as PG
    for p in PO:
        q=p.xy(0,np.arange(0,21,4.)[:,None]);p.dp=max(0.,float(p.z-hm(q[:,0],q[:,1]).min()));p.deep=p.dp>7;p.WL=min(WL,6.) if p.deep else WL
        p.WL=min(p.WL,cfg.Q.get('翼墙长',{}).get(PO.index(p),99));p.ext=min(p.WL+1+p.dp*1.15+6,52.) if p.deep else 20.
    OT=cfg.Q.get('ext')
    if OT:
        for p,v in zip(PO,OT):p.ext=v or p.ext
    st=np.arange(-PO[0].ext,LEN+PO[1].ext+.1,2.);c,n,_=at(np.clip(st,S_[0]+.5,S_[-1]-.5));xs=np.arange(W+1.5,78,1.5);hw=[]
    for e in(-1,1):
        w=[]
        for s,ci,ni in zip(st,c,n):
            g=hm(ci[0]+e*ni[0]*xs,ci[1]+e*ni[1]*xs)-ci[2];i0=min(max(s,0),LEN)
            if 0<=s<=LEN:f=CR+.65-.62*np.maximum(xs-W-1.2,0)
            else:
                t=-s if s<0 else s-LEN;p=PO[0] if s<0 else PO[1];f=np.where(True,-.1-np.maximum(xs-RH-3,0)/1.6-(max(t-p.WL-.5,0)*.9 if p.deep else 0),0)
            de=min(s,LEN-s) if 0<=s<=LEN else 0;up_=COP-.42+de*.85+np.maximum(xs-PW-.85,0)*.75 if 0<=s<=LEN else -.1+np.maximum(xs-RH-7.5,0)*.75
            ok=np.where((g>=f-.3)&(g<=up_+.3))[0];w.append(min(max(xs[ok[0]]+7 if len(ok) else 78,34),78))
        from scipy.ndimage import maximum_filter1d
        hw.append(gaussian_filter1d(maximum_filter1d(np.array(w),9),3))
    L,Rr=c[:,:2]-n*hw[0][:,None],c[:,:2]+n*hw[1][:,None]
    P=sh.union_all([sh.convex_hull(sh.multipoints([L[i],L[i+1],Rr[i],Rr[i+1],c[i,:2],c[i+1,:2]])) for i in range(len(st)-1)]).buffer(1.5).buffer(-1.5)
    me=LS(c[:,:2]).buffer(W+3.5,cap_style=2);ot=[]
    for j,r in enumerate(ROADS):
        if j==ROAD:continue
        g=LS(np.array(r['线形'],float)[:,:2])
        if g.distance(P)>0:continue
        w=r['宽']/2+2.;z=np.array(r['线形'],float);k=KT.query(z[:,:2])[0]<90
        ot.append((g.buffer(w,cap_style=2)).difference(me))
    _h=json.load(open('hw.json'));_C=np.array([(p if isinstance(p,list) else list(p.values()))[:2] for p in _h['中线']],float);_d=np.r_[0,np.cumsum(np.hypot(*np.diff(_C,axis=0).T))];_c=CubicSpline(_d,_C)
    for g in _h['分段']:          # 高速贴着地面走的地方也让开；高架和它自己的隧道不用
        if g['样子'] in('高架','隧道') or '桥' in g['样子']:continue
        q=LS(_c(np.linspace(g['从']-2,min(g['到']+2,_d[-1]),max(3,int((g['到']-g['从'])/5)))))
        if q.distance(P)<20:ot.append(q.buffer(17,cap_style=2).difference(me))
    if ot:
        P=P.difference(sh.union_all(ot).buffer(.01))
        ln=LS(c[:,:2]);P=max(sh.get_parts(P),key=lambda g:g.intersection(ln).length)
    if '分界' in cfg.Q:          # 跟旁边另一条隧道的盖土分开，以这条线为界（地图坐标），各留自己那边
        from shapely.ops import split
        Q_=np.array(cfg.Q['分界'],float)
        if len(Q_)==2:u=(Q_[1]-Q_[0])/np.hypot(*(Q_[1]-Q_[0]));Q_=np.array([Q_[0]-u*200,Q_[1]+u*200])
        ln=LS(c[:,:2]);P=max(split(P,LS(Q_)).geoms,key=lambda g:g.intersection(ln).length)
    P=sh.simplify(P,.15)
    if P.geom_type!='Polygon':P=max(P.geoms,key=lambda g:g.area)
    return PG(P.exterior)
PATCH=LINE20=None
if cfg.Q.get('旧范围'):
    from shapely.geometry import LineString as _LS
    for p in PO:p.deep=False;p.dp=0;p.WL=WL;p.ext=20.
    PATCH=_LS(at(np.arange(-20,LEN+20.1,1.))[0][:,:2]).buffer(34,cap_style=2).buffer(0)
    if PATCH.geom_type!='Polygon':PATCH=max(PATCH.geoms,key=lambda g:g.area)
else:PATCH=_ext()
# ---- 当地的地面：颜色从游戏地面的底色图里取（PR 765 的 earth_tint，6 米一格）。红和绿差 20 以上的是沙地、红土，不长草，不挂藤
TINT=np.load('地面底色.npy')
def tint(x,y):
    a=np.clip(np.ravel(x)/6-.5,0,TINT.shape[1]-2);b=np.clip(np.ravel(y)/6-.5,0,TINT.shape[0]-2);i,j=a.astype(int),b.astype(int);u,v=(a-i)[:,None],(b-j)[:,None];T=lambda j,i:TINT[j,i]/255.
    return (T(j,i)*(1-u)+T(j,i+1)*u)*(1-v)+(T(j+1,i)*(1-u)+T(j+1,i+1)*u)*v
_q=at(np.arange(-20,LEN+21,5.))[0];_q=np.median(tint(_q[:,0],_q[:,1]),0)*255;DRY=float(_q[0]-_q[1]);GMAT='沙地' if DRY>20 else '草地'
GK=np.array([1.,1.,1.]) if GMAT=='沙地' else np.array([.784,.885,.67])
def gcol(x,y):c=np.clip(tint(x,y)*GK,0,1);return c
PGX=lambda x:np.floor((np.asarray(x)-3)/768).astype(int)          # 游戏的地面 768 米一页，盖土也照页分开，才能直接用那一页的地面材质

if __name__=='__main__':
    print('离原线最多',DEV,'长',LEN,'最小半径',1/np.abs(CURV[(S_>0)&(S_<LEN)]).max(),'坡',np.abs(np.gradient(ZZ,.25)[(S_>0)&(S_<LEN)]).max())
    for p in PO:print(p.nm,p.c,p.z,p.o)
    s=np.arange(-40,LEN+41,10);c,n,t=at(s);print('覆土',np.round(hm(c[:,0],c[:,1])-c[:,2],1).tolist())
    for x in(-14,-9,9,14):print(x,np.round(hm(c[:,0]+n[:,0]*x,c[:,1]+n[:,1]*x)-c[:,2],1).tolist())
    print('曲率半径',[int(1/max(abs(v),1e-3)) for v in np.interp(s,S_,CURV)])
