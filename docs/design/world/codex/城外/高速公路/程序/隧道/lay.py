"""高速隧道：中线、断面、洞口、挖坡。全部尺寸在这里。坐标：地图 x、地图 y、海拔。
中线就是高速.json 的中线；x 正 = 沿中线往前看的右边；u = 离中线多远。靠左走：左洞的车往 s 大的方向开，右洞往回开。"""
import sys,os,json,math,numpy as np
import cfg;from cfg import OUT,ROOT,KEY,DATA
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
直=cfg.Q.get('直',False);H_=np.array(Image.open(DATA+'/h.png')).astype(float)/50-200
def hm(x,y):
    if 直:return np.full(np.shape(np.asarray(x,float)+np.asarray(y,float)),130.)
    c=(np.asarray(x,float)-3)/6;r=(np.asarray(y,float)-3)/6;c0=np.floor(c).astype(int);r0=np.floor(r).astype(int);a=c-c0;b=r-r0
    return (H_[r0,c0]*(1-a)+H_[r0,c0+1]*a)*(1-b)+(H_[r0+1,c0]*(1-a)+H_[r0+1,c0+1]*a)*b
SA,SB=cfg.Q['a'],cfg.Q['b']
# ---- 断面（米）。u：离高速中线；外面的路：车道线 6.6、边线 2.3 和 10.7、护栏 12.9（城外说明）
U0,U1=1.0,13.4                 # 洞的里边墙、外边墙：中间的石墩厚 2.0
TCU=(U0+U1)/2;W=(U1-U0)/2      # 一个洞的中线离高速中线 7.2；净宽一半 6.2
RI,RO=1.85,12.05               # 路面的里边、外边
PAR=.25                        # 外边矮护墙厚
HK=.14;HD=2.85;SPR=3.30;RISE=3.50;CR=SPR+RISE      # 走道高、墙板顶、起拱、拱高、洞顶 6.80：高矮跟公路隧道一样
LN_=(2.3,6.6,10.7)             # 标线
RIB=20.;LAMP=4.;LAMPL=2.7      # 石圈、灯的距离、灯长
TH=1.1                         # 洞口墙厚
# ---- 洞口的墙：一条大弧线
COPF=lambda x:9.45-.0056*np.asarray(x,float)**2
WX=23.6                        # 墙一半长，两头插进山坡
# ---- 挖开的坡
DI0,DI1=13.72,14.60          # 坡脚的水沟
CU0=14.7;CSL=1.25;CB=8.0;CBW=2.2      # 坡脚离中线、1:1.25（约 39 度，长得住草）、每 8 米高一级、平台宽
WLA,WLB,WTOP=14.86,15.36,1.50          # 坡脚的矮石墙：朝路那面、背面、墙顶（比路面高）
SHB=16.75                              # 墙后面的花台到这里，再往上就是原来的坡
APR=14.95                              # 沟外面的水泥边到这里；路面到这里都不长草
BRK=(12.97,DI0,DI1,APR,15.16,15.20,SHB,CU0+CB*CSL,CU0+CB*CSL+CBW,CU0+2*CB*CSL+CBW,CU0+2*CB*CSL+2*CBW)          # 地面转折的地方
if cfg.Q.get('陡'):BRK=BRK+tuple(CU0+k*(CB*.6+CBW)+x for k in range(10) for x in(CB*.6,CB*.6+CBW))
STP=cfg.Q.get('陡',())          # 哪一边（-1 左、1 右）的山太陡：坡改 1:0.6，坡面做水泥格子
csl=lambda e:.6 if e in STP else CSL
def cutf(a,st=None):
    """离中线 a 米的地方，挖完以后比路面高多少：沟、矮石墙、花台、1:1.25 的坡，每 8 米一级平台"""
    a=np.asarray(a,float);q_=CSL if st is None or not STP else np.where(st,.6,CSL);d=np.maximum(a-CU0,0);p=CB*q_+CBW;k=np.floor(d/p);r=d-k*p;g=-.10+k*CB+np.minimum(r/q_,CB);s0=(SHB-CU0)/q_-.10;return np.where(a<15.18,-.10,np.where(a<SHB,1.28+(s0-1.28)*(a-15.18)/(SHB-15.18),g))
h=json.load(open(DATA+'/hw.json'));P_=np.array(h['中线'],float);d_=np.r_[0,np.cumsum(np.hypot(*np.diff(P_,axis=0).T))];_z=h['每100米的路面高度']
# 中线：高速.json 的折线每半米一点，再抹平 12 米（整条高速都用这一条：高速中线_细.json）。直接穿过那些点的曲线会偏出去 1.7 米，折线又会一折一折
_s=np.arange(0,d_[-1]+.01,.5);_pad=lambda v,n=200:np.r_[2*v[0]-v[n:0:-1],v,2*v[-1]-v[-2:-n-2:-1]];_gs=lambda v:gaussian_filter1d(_pad(v),24)[200:-200]          # 两头照直线接出去再抹平，头尾才不会缩进来
_X=np.c_[[_gs(np.interp(_s,d_,P_[:,i])) for i in(0,1)]].T;_Zf=_gs(np.interp(_s,np.r_[np.arange(len(_z))*100.,d_[-1]],np.r_[_z,h['终点高度']]))
if 直:_X=np.c_[10000+_s,np.full(len(_s),10000.)];_Zf=np.full(len(_s),100.)
def cs(s):s=np.asarray(s,float);return np.stack([np.interp(s,_s,_X[:,0]),np.interp(s,_s,_X[:,1])],-1)
cz=lambda s:np.interp(s,_s,_Zf)
LEN=SB-SA;SPW=430. if os.environ.get('TUN','高速_6330')=='高速_6330' else 200.;S_=np.arange(-200,LEN+SPW,.25);XY=cs(S_+SA);ZZ=cz(S_+SA);XY=np.c_[[gaussian_filter1d(XY[:,i],6,mode='nearest') for i in(0,1)]].T          # SPW：标准路段做到多远
OX,OZ=(float(round(v/10)*10) for v in cs((SA+SB)/2))
TT=np.gradient(XY,axis=0);TT/=np.hypot(*TT.T)[:,None];NN=np.c_[-TT[:,1],TT[:,0]];CURV=gaussian_filter1d(np.gradient(np.unwrap(np.arctan2(TT[:,1],TT[:,0])),.25),12)
def at(s):
    s=np.asarray(s,float);i=lambda a:np.interp(s,S_,a);return np.stack([i(XY[:,0]),i(XY[:,1]),i(ZZ)],-1),np.stack([i(NN[:,0]),i(NN[:,1])],-1),np.stack([i(TT[:,0]),i(TT[:,1])],-1)
KT=cKDTree(XY)
def sx(x,y):
    p=np.c_[np.ravel(x),np.ravel(y)];_,i=KT.query(p);v=p-XY[i];return S_[i]+(v*TT[i]).sum(1),(v*NN[i]).sum(1),ZZ[i]
class Por:
    def __init__(p,s,sg,nm):
        c,n,t=at(s);p.s=s;p.c=c[:2];p.z=float(c[2]);p.o=-t*sg;p.o/=np.hypot(*p.o);p.r=np.array([-p.o[1],p.o[0]]);p.nm=nm;p.sg=sg
    def xy(p,x,t=0.):return p.c+p.r*x+p.o*t
    def loc(p,x,y):v=np.c_[np.ravel(x),np.ravel(y)]-p.c;return v@p.r,v@p.o
PO=[Por(0.,1,cfg.Q['口'][0]),Por(LEN,-1,cfg.Q['口'][1])]
BR0=next((q['从']-SA for q in h['分段'] if q['样子']=='高架' and q['从']>=SB and q['从']<SB+SPW-30),None)          # 西口外面的桥从哪里开始
LONG=2 if LEN>300 else 1 if LEN>150 else 0
EXT=34.          # 洞口外面场景带到多远
# ---- 场景带的地面：每个洞口一块，宽到挖坡碰到原来的地
import shapely as sh
from shapely.geometry import LineString as LS,Polygon as PG,Point
def backf(u,t):   # 墙背后：墙顶下 42 厘米、2.4 米平台，再往上 1:1.25
    return COPF(np.minimum(np.abs(u),WX+1))-.42+np.maximum(-t-TH-2.4,0)/CSL
BSL=1. if STP else CSL          # 洞口后面的坡：山很陡的地方 45 度，不然挖到 46 米还接不回原来的山
COV=8.6;FILL=cfg.Q.get('补土',False)
def ground(x,y):
    x,y=np.ravel(x).astype(float),np.ravel(y).astype(float);nat=hm(x,y);s,d,rz=sx(x,y);a=np.abs(d);g=nat.copy()
    c=cutf(a,np.isin(np.sign(d),STP));emb=-.10-np.maximum(a-CU0,0)/1.6
    for p in PO:
        u,t=p.loc(x,y);far=SPW-20 if p.sg<0 else 165.;k=(t>-60)&(np.abs(s-p.s)<far)&((t<160)|(p.sg*(p.s-s)>100));emb=emb-(np.maximum(s-BR0,0)/1.5 if p.sg<0 and BR0 else 0);front=np.clip(nat-rz,np.minimum(emb,c),c);bk=np.maximum(-t-TH-2.4,0);b=np.maximum(c,backf(u,t)) if not FILL else np.maximum(c+bk/BSL,backf(u,t)+bk/BSL-bk/CSL);back=np.minimum(nat-rz,b);back=np.maximum(back,np.where((a<U1+1.5)&(t<(-.5 if FILL else -TH)),CR+.65,-99))
        if FILL:          # 山不够高的地方：洞顶、墙两头补土
            w_=COPF(np.minimum(np.abs(u),WX+1))-np.maximum(np.abs(u)-WX-1.2,0)/1.25;back=np.maximum(back,np.minimum(b,np.where(t<-.5,np.maximum(w_-.5+.35*np.clip((np.abs(u)-WX+3)/2.5,0,1)-np.maximum(-t-TH-4,0)*.3,COV-np.maximum(a-15.5,0)/1.25),-99)));front=np.maximum(front,np.minimum(c,np.where(a>CU0,w_-1.1+.95*np.clip((np.abs(u)-WX+3)/2.5,0,1)-np.maximum(t-.3,0)/1.25,-99)))
        v=np.where(t>-.5,front,back);g=np.where(k,rz+v,g);in_=np.where(k,False,True)&(in_ if p is PO[1] else True)
    if FILL:g=np.where(in_&(s>0)&(s<LEN),np.maximum(g,rz+COV-np.maximum(a-15.5,0)/1.25),g)
    return g
def _patch(p):
    st=np.arange(-46.,EXT+.1,2.);L=[];R=[]
    for t in st:
        w=[]
        for e in(-1,1):
            xs=np.arange(16,85,1.);q=p.xy(e*xs[:,None],t);n=hm(q[:,0],q[:,1]);g=ground(q[:,0],q[:,1]);ok=np.where(np.abs(n-g)<.25)[0];i=np.where(np.abs(n-g)>=.25)[0];w.append(min(max((xs[i[-1]] if len(i) else 16)+4,30.),84.))
        L.append(w[0]);R.append(w[1])
    from scipy.ndimage import maximum_filter1d
    L,R=(gaussian_filter1d(maximum_filter1d(np.array(v),5),2) for v in(L,R))
    return sh.simplify(PG(np.r_[[p.xy(-a,t) for a,t in zip(L,st)],[p.xy(a,t) for a,t in zip(R[::-1],st[::-1])]]).buffer(0),.15)
PATCH=[_patch(p) for p in PO]
def extline(P,p):
    """盖土的外边：1.5 米一点，再加上坡脚、平台那几条线穿过的地方。盖土和外面的地用同一串点，才接得上"""
    t=np.arange(-50,EXT+6,1.5);c,n,_=at(p.s-p.sg*t);e=P.exterior;a=[e.project(Point(q)) for v in BRK for k in(-1,1) for q in sh.get_coordinates(LS(c[:,:2]+n*k*v).intersection(e))];a=np.unique(np.round(np.r_[[e.project(Point(q)) for q in sh.get_coordinates(sh.segmentize(e,1.5))[:-1]],a],3));a=a[np.r_[True,np.diff(a)>.02]];q=np.array([e.interpolate(v).coords[0] for v in a]);return PG(np.round(q,3))
PATCH=[extline(P,p) for P,p in zip(PATCH,PO)]
def fills():          # 洞身中间山太薄的地方：补土的范围
    if not FILL:return []
    s=np.arange(20.,LEN-20,1.);u=np.arange(-70.,70.1,1.);c,n,_=at(s);P=c[:,None,:2]+n[:,None]*u[None,:,None];x,y=P[...,0].ravel(),P[...,1].ravel();d=(ground(x,y)-hm(x,y)).reshape(len(s),-1);k=(np.abs(d)>.05)&~sh.contains_xy(sh.union_all(PATCH).buffer(.5),x,y).reshape(d.shape);o=[sh.box(x[i]-.8,y[i]-.8,x[i]+.8,y[i]+.8) for i in np.flatnonzero(k)]
    if not o:return []
    z=sh.union_all(o).buffer(2.5).buffer(-1.);z=sh.simplify(z.difference(sh.union_all(PATCH)),.4)
    return [PG(np.round(sh.get_coordinates(sh.segmentize(q.exterior,1.5)),3)) for q in sh.get_parts(z) if q.area>12]
FPATCH=fills()
if __name__=='__main__':
    print('长',LEN,'最小半径',round(1/np.abs(CURV[(S_>0)&(S_<LEN)]).max()),'坡',round(np.abs(np.gradient(ZZ,.25)[(S_>0)&(S_<LEN)]).max(),3),'原点',OX,OZ)
    for p,q in zip(PO,PATCH):print(p.nm,p.c.round(1),round(p.z,2),p.o.round(3),[round(v) for v in q.bounds],round(q.area))
    print('补土',[(round(q.area),[round(float(v)) for v in sx(*q.centroid.coords[0])[0]],[round(float(v)) for v in (sx(*q.exterior.coords.xy)[1].min(),sx(*q.exterior.coords.xy)[1].max())]) for q in FPATCH])
