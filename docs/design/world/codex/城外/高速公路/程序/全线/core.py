"""高速全线：分段、加宽、灯、挖填的算法。所有程序共用。坐标：地图 x、y、海拔；u = 离中线多远（右正）"""
import os,sys,json,math,numpy as np
MK='工作目录/高速/mk';W='工作目录/资料/';HERE='工作目录/高速/line/';os.environ.setdefault('TUN','高速_6330');sys.path.insert(0,MK)
import lay
from lay import hm,cutf,DI0,DI1,APR,WLA,WLB,WTOP,SHB,CU0,CB,CSL,CBW
from scipy.ndimage import gaussian_filter1d,minimum_filter1d,maximum_filter1d
from scipy.spatial import cKDTree
import shapely as sh
NET=json.load(open(HERE+'网页_高速.json'));G=json.load(open(W+'wd/高速.json'));BR=json.load(open(W+'ref/高速桥.json'));L=float(lay._s[-1]);cs,cz=lay.cs,lay.cz
g=np.arange(0,L,.5);C=cs(g);Tn=np.gradient(C,axis=0);Tn/=np.hypot(*Tn.T)[:,None];Z=cz(g);SL=np.gradient(Z,.5);KT=cKDTree(C);CUR=gaussian_filter1d(np.gradient(np.unwrap(np.arctan2(Tn[:,1],Tn[:,0])),.5),12)
def fr(s):s=np.asarray(s,float);c=cs(s);t=np.stack([np.interp(s,g,Tn[:,0]),np.interp(s,g,Tn[:,1])],-1);t/=np.hypot(t[...,0],t[...,1])[...,None];return c,t,np.stack([-t[...,1],t[...,0]],-1)
def xy(s,u):c,t,n=fr(s);return c+n*np.asarray(u,float)[...,None]
def su(x,y):
    p=np.c_[np.ravel(x),np.ravel(y)];d,i=KT.query(p);v=p-C[i];return g[i]+(v*Tn[i]).sum(1),v[:,0]*-Tn[i][:,1]+v[:,1]*Tn[i][:,0]
S0,S1=75.,40200.;EXT=34.;BAYL,BAYW=42.,4.2
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(np.asarray(t,float),0,1))
BR['高架']=[b for b in BR['高架'] if b['从']!=15210]          # 15210–15230 的小桥：底下没有路、水、铁路，路面还比原地低 9 米，照贴地做
import cfg;TUNQ=[q for k,q in cfg.T.items() if k!='零件'];TUNS=[(q['a'],q['b']) for q in TUNQ]          # 高3 西口往山里收了 16 米：原来的口离桥头只有 20 米，洞口两边的墙站不下
SPAN=[(1208.,1252.,1.48)];VIA=[]
for b in BR['高架']:
    a=b['从']
    for i,j in enumerate(b['跨']):z=a+j['长'] if i<len(b['跨'])-1 else b['到'];SPAN.append((float(a),float(z),j['路面到底面']));a=z
    VIA.append((float(b['从']),float(b['到'])))
GRAND=[(b['a'],b['b'],b['名'],d) for b,d in zip(BR['大桥'],(1.,1.98,2.1,2.1,2.2))];SPAN+=[(float(a),float(z),d) for a,z,n,d in GRAND];SPAN.sort()
# 桥：连在一起的并成一段；贴地的：桥和隧道（连洞口外 34 米）以外剩下的
_u=sh.union_all([sh.box(a-.01,0,b+.01,1) for a,b,_ in SPAN]);BRG=[(round(q.bounds[0]+.01,2),round(q.bounds[2]-.01,2)) for q in sh.get_parts(_u)];BRG=[(max(a,S0),min(b,S1)) for a,b in BRG if b>S0 and a<S1]
_t=sh.union_all([sh.box(a-EXT,0,b+EXT,1) for a,b in TUNS]);GND=[(round(q.bounds[0],2),round(q.bounds[2],2)) for q in sh.get_parts(sh.box(S0,0,S1,1)-sh.union_all([sh.box(a,0,b,1) for a,b in BRG])-_t) if q.bounds[2]-q.bounds[0]>.5]
def depth(s):
    s=np.asarray(s,float);d=np.zeros(s.shape);
    for a,b,v in SPAN:d=np.where((s>=a)&(s<=b),np.maximum(d,v),d)
    for (a,b,v),(a2,b2,v2) in zip(SPAN[:-1],SPAN[1:]):
        if abs(b-a2)<.1 and v!=v2:m=max(v,v2);k=np.abs(s-b)<5;d=np.where(k,np.maximum(d,m+(min(v,v2)-m)*sm(np.abs(s-b)/5)),d)
    return d
# ---- 开口：能用的出入口（坡在 8% 以内的）。其他出口等重画
OPEN={'渡口村口','绿洲北口','风口立交'}
RAMP=[r for r in NET['r'] if r['n'] in OPEN]
BAY=[(float(a),int(b)) for a,b in NET['bay']]
# ---- 停车湾：不能压到桥头、隧道口、开口；压到的往旁边挪
def du(s,e):
    """外边多宽出去多少：停车湾"""
    s=np.asarray(s,float);d=np.zeros(s.shape)
    for a,k in BAY_:
        if k==e:d=np.maximum(d,BAYW*sm((BAYL-np.abs(s-a))/20.))
    return d
def _bayfix():
    o=[];mv=[]
    bad=[(a-EXT-60,b+EXT+60) for a,b in TUNS]+[(a-50,a+50) for a,b in BRG]+[(b-50,b+50) for a,b in BRG]+[(a-50,b+50) for a,b,n,d in GRAND]+[(0,200),(L-250,L)]
    for s,e in BAY:
        ms=[(m[0]-70,m[1]+70) for m in NET['mo'] if m[2]==e]
        for q in sorted(np.arange(-700,701,10),key=abs):
            if all(not(a<s+q<b) for a,b in bad+ms) and all(abs(s+q-t)>400 for t,f in o if f==e) and np.abs(CUR[int((s+q)*2)])<1/400:
                o.append((s+q,e));mv+=[(s,s+q,e)] if q else [];break
        else:mv.append((s,None,e))
    return o,mv
BAY_,BAYMV=_bayfix()
def relnat(s,e,a):q=xy(s,e*(np.asarray(a)+du(s,e)));return hm(q[...,0],q[...,1])-cz(s)
STEEP={}
def cutk(a,k):
    """k=0 照标准 1:1.25；k=1 又陡又多石头的山：1:0.6，坡面做水泥格子。墙、花台、平台一样"""
    a=np.asarray(a,float);cs_=CSL*(1-k)+.6*k;d=np.maximum(a-CU0,0);p=CB*cs_+CBW;n=np.floor(d/p);r=d-n*p;g_=-.10+n*CB+np.minimum(r/cs_,CB);s0=(SHB-CU0)/cs_-.10;return np.where(a<15.18,-.10,np.where(a<SHB,1.28+(s0-1.28)*(a-15.18)/(SHB-15.18),g_))
_ns=json.load(open(HERE+'坡让开.json')) if os.path.exists(HERE+'坡让开.json') else []
def bm(s,e):
    """靠近出入口：石墙 16 米里慢慢低下去，坡从水泥边直接起"""
    s=np.asarray(s,float);m=np.zeros(s.shape)
    for a,b,f in _ns:
        if f==e:m=np.maximum(m,1-np.clip(np.maximum(a-s,s-b)/16.,0,1))
    return sm(m)
def kst(s,e):return np.interp(s,g,STEEP[e]) if e in STEEP else np.zeros(np.shape(s))
def gh(s,e,a,k=None):
    """贴地路段旁边的地面，比路面高多少（a 不算加宽）"""
    k=kst(s,e) if k is None else k;n=relnat(s,e,a);m=bm(s,e);c=cutk(a,k)*(1-m)+m*(-.05+np.maximum(np.asarray(a)-APR-.3,0)/1.25);emb=-.10-np.maximum(np.asarray(a)-CU0,0)/(1.6-.8*k);return np.clip(n,np.minimum(emb,c),c),n
def wtop(s,e,lo,hi):
    """矮石墙顶（比路面高）；lo、hi 是这一段的两头"""
    t=np.clip(np.minimum(relnat(s,e,16.2),relnat(s,e,SHB+1.2)+.1)+.22,0,WTOP);t=gaussian_filter1d(minimum_filter1d(t,5),3);t=np.where((s<lo+(9 if lo>S0+1 and not istun(lo) else 0))|(s>hi-(9 if not istun(hi) else 0)),0,t);t=np.minimum(t,1.28*(1-bm(s,e))+.22);return np.where(t>.46,t,0)
def istun(s):return any(abs(s-(a-EXT))<1 or abs(s-(b+EXT))<1 for a,b in TUNS)
def uend(s,e,k=None,mx=140.):
    """挖填碰到原来的地面：离中线多远（第一次碰到，再往外就照原来的地）"""
    A=np.arange(16.,mx,1.);S_=np.repeat(s[:,None],len(A),1);k=np.repeat((kst(s,e) if k is None else np.full(len(s),k))[:,None],len(A),1);h,n=gh(S_,e,np.broadcast_to(A,S_.shape),k);o=np.abs(h-n)<=.05;o=o&np.roll(o,-1,1);o[:,-1]=True;return A[np.argmax(o,1)]+1.
for e in(-1,1):          # 标准坡要挖填到 46 米以外才收得住的地方，换陡坡
    v=np.zeros(len(g))
    for a,b in GND:
        s=np.arange(a,b+.1,5.);u=uend(s,e);f=np.interp(g,s,maximum_filter1d((u>46).astype(float),5));v=np.maximum(v,np.where((g>=a-20)&(g<=b+20),f,0))
    for a,b in TUNS:
        st=e in next(z for z in TUNQ if z['a']==a).get('陡',())
        for q in(a-EXT,b+EXT):v[np.abs(g-q)<100]=0
        if st:v[(g>a-EXT-40)&(g<b+EXT+300)]=1          # 跟隧道那边的坡一样陡
    STEEP[e]=np.clip(gaussian_filter1d(maximum_filter1d((v>0).astype(float),81),14),0,1)
if __name__=='__main__':
    print('桥',len(BRG),round(sum(b-a for a,b in BRG)),'贴地',len(GND),round(sum(b-a for a,b in GND)),'停车湾',len(BAY_),'挪了',[m for m in BAYMV])
    for e in(-1,1):
        m=[]
        for a,b in GND:s=np.arange(a,b,5.);u=uend(s,e);m.append((u.max(),a,b,s[u.argmax()]))
        print('最宽的坡',[(round(float(q[0])),q[1],q[2],float(q[3])) for q in sorted(m)[::-1][:12]])
