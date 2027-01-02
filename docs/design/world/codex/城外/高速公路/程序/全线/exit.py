"""能用的出入口：匝道的平面照地图网页，高度照这里算。给 line.py 用"""
from core import *
import clash
from scipy.ndimage import gaussian_filter1d as gf
RD=clash.RD;dec=lambda l:np.array(l,float).reshape(-1,2)
CAR=[i for i,r in enumerate(RD) if r['种类'] in('hw','main','rural','street','lane','ramp')];TC=sh.STRtree([clash.ln[i] for i in CAR])
def rz(i,p):a=np.array(RD[i]['线形'],float);l=clash.ln[i];L_=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];q=sh.Point(*p);return float(np.interp(l.project(q),L_,a[:,2])),q.distance(l)
class R:pass
TIP=45.
def tip(r,P,h):
    """标准路口：匝道到旧路边以后，再用 45 米慢慢收窄，边线顺着并进旧路"""
    if r.get('j')!=1 or r.get('o') or r.get('n2'):return P,h,0.
    e=sh.Point(*P[-1]);c=TC.query(e,'dwithin',13.);b=CAR[min(c,key=lambda v:e.distance(clash.ln[CAR[v]])-.4*clash.wd[CAR[v]])];l=clash.ln[b];w=clash.wd[b];s0=l.project(e);tn=lambda s:(lambda a:a/np.hypot(*a))(np.array(l.interpolate(min(s+1.5,l.length)).coords[0])-np.array(l.interpolate(max(s-1.5,0)).coords[0]))
    d=P[-1]-P[-4];sg=1. if tn(s0)@d>0 else -1.;room=(l.length-s0 if sg>0 else s0)-4.;E=min(TIP,3*int(room/3))
    if E<15:return P,h,0.
    n0=np.array([-tn(s0)[1],tn(s0)[0]]);sd=np.sign((P[-1]-np.array(l.interpolate(s0).coords[0]))@n0);o0=l.distance(e)-w-h[-1];x=np.arange(3.,E+.1,3.);hx=.05+(h[-1]-.05)*(1-sm(x/E));A=[]
    for v,hh in zip(x,hx):t_=tn(s0+sg*v);A.append(np.array(l.interpolate(s0+sg*v).coords[0])+np.array([-t_[1],t_[0]])*sd*(w+hh+o0*(1-sm(v/15.))-.02))
    return np.r_[P,A],np.r_[h,hx],float(E)
def load():
    o=[]
    for i,r in enumerate(NET['r']):
        if r['n'] not in OPEN:continue
        q=R();q.i,q.n,q.over=i,r['n'],r['o'];P=dec(r['p']);h=np.array(r['h']) if 'h' in r else np.full(len(P),3.3);P,h,q.tip=tip(r,P,h);l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];k=np.r_[True,np.diff(l)>.05];P,h,l=P[k],h[k],l[k];ns=r.get('ns') or 0;n2=r.get('n2') or 0
        t=np.linspace(0,l[-1],int(l[-1]/3)+1);q.h=np.interp(t,l,h);lns,ln2=l[min(ns,len(l)-1)],l[n2] if n2 else None;q.P=np.c_[[gf(np.r_[2*c[0]-c[12:0:-1],c,2*c[-1]-c[-2:-14:-1]],1.2)[12:-12] for c in(np.interp(t,l,P[:,0]),np.interp(t,l,P[:,1]))]].T;q.L=t;q.ns=int(np.searchsorted(t,lns));q.n2=int(np.searchsorted(t,ln2)) if n2 else 0
        d=np.gradient(q.P,axis=0);d/=np.hypot(*d.T)[:,None];q.T=d;q.N=np.c_[-d[:,1],d[:,0]];q.s,q.d=su(*q.P.T);q.e=int(np.sign(q.d[0]));q.dir=1 if q.d[0]<0 else -1;q.lv=(q.s[q.ns]>q.s[0])==(q.d[0]<0);q.j=r.get('j');q.fd=(r.get('fd') or 0)+q.tip
        if q.over:q.z=None
        else:
            z=np.full(len(t),np.nan);z[:q.ns+1]=cz(q.s[:q.ns+1])
            if q.n2:z[q.n2:]=cz(q.s[q.n2:])
            elif q.n!='风口立交':
                e=sh.Point(*q.P[-1]);c=TC.query(e,'dwithin',13.);b=min(c,key=lambda v:e.distance(clash.ln[CAR[v]])-.4*clash.wd[CAR[v]]);q.road=CAR[b];tl=12.+q.tip if q.j==1 else 10.
                for v in np.where(t>t[-1]-tl)[0]:z[v]=rz(q.road,q.P[v])[0]
            q.z=z
        o.append(q)
    by={q.i:q for q in o}
    # 风口立交两条上跨的：从 s=0 的桥头升起来，跨过高速，再接 66、68
    for a,b in((67,66),(69,68)):
        A,B=by[a],by[b];n=len(A.P);z=np.full(n,np.nan);z[0]=float(cz(0.));near=(np.abs(A.d)<13.2+3.6+2)&(A.s>1000);zc=float(cz(A.s[near]).max())+6.1 if near.any() else None;i=np.flatnonzero(near);
        if len(i):z[i]=zc
        A.cross=(i[0],i[-1]) if len(i) else None;ze=max(float(hm(*A.P[-1]))+.3,zc-.045*(A.L[-1]-A.L[i[-1]]) if len(i) else -99);z[-1]=ze;A.z=z;B.z[-1]=ze
    for q in o:
        z=q.z;k=np.isfinite(z);n=len(z);dl=np.diff(q.L).mean();D1=np.diff(np.eye(n),axis=0)/dl;D2=np.diff(np.eye(n),2,axis=0)/dl**2
        wt=np.where(k,300.,0.);e_=np.flatnonzero(k)          # 靠近转折的几点放松一点，坡才不会一折
        for v in e_:
            m=min([abs(v-u) for u in np.flatnonzero(~k)] or [99]);wt[v]=300. if m>3 or v in(0,n-1) else [300.,1.5,6.,40.][m]
        if q.over:wt[k]=30.
        A=np.r_[D2*25.,D1*1.,np.diag(wt)];b=np.r_[np.zeros(len(D2)+len(D1)),np.where(k,z,0)*wt];w=np.linalg.lstsq(A,b,rcond=None)[0]
        q.z=w;q.gr=np.abs(np.diff(w)/np.diff(q.L));gap=np.abs(q.d)-q.h-12.7;b=np.flatnonzero((np.arange(len(q.L))>q.ns)&(gap>2.9));q.sp=int(b[0]) if len(b) and not q.over else 0;q.nat=hm(*q.P.T);q.gap=gap
        if q.n2:b=np.flatnonzero((np.arange(len(q.L))<q.n2)&(gap>2.9));q.sp2=int(b[-1])
        else:q.sp2=None
    return o,by
RAMPS,BY=load()
OPENS=[]          # 高速那边护栏、沟、坡让开的地方
for q in RAMPS:
    if q.over:continue
    a,b=sorted((float(q.s[0]),float(q.s[q.sp])));OPENS.append((a-1,b,q.e))
    if q.n2:a,b=sorted((float(q.s[-1]),float(q.s[q.sp2])));OPENS.append((a-1,b,int(np.sign(q.d[-1]))))
json.dump(OPENS,open(HERE+'开口.json','w'))
NOSL=[]          # 匝道旁边 62 米以内：高速那边的石墙和坡收掉，跟匝道的土一起做
for q in RAMPS:
    if not q.over:
        for (i0,e) in [(0,q.e)]+([(len(q.L)-1,int(np.sign(q.d[-1])))] if q.n2 else []):
            k=np.flatnonzero((np.abs(q.d)<62)&(q.d*e>0)&(np.abs(q.s-q.s[i0])<500));NOSL.append((float(q.s[k].min())-4,float(q.s[k].max())+4,e))
json.dump(NOSL,open(HERE+'坡让开.json','w'))
if __name__=='__main__':
    for q in RAMPS:print(q.i,q.n,'离开' if q.lv else '进来','长',round(q.L[-1]),'最陡 %.1f%%'%(q.gr.max()*100),'分开',q.sp,'高出地面',round(float((q.z-q.nat).max()),1),round(float((q.z-q.nat).min()),1),'最急的弯',round(1/max(1e-9,np.abs(gf(np.gradient(np.unwrap(np.arctan2(q.T[:,1],q.T[:,0])),q.L),2))[2:-2].max())))
    B=[]
    for q in RAMPS:
        p=sh.LineString(q.P[q.sp:]).buffer(5.);
        for i in clash.TB.query(p,'intersects'):B.append(('房子',q.i,int(i),round(p.intersection(clash.B[i]).area)))
        for i in clash.TL.query(p,'intersects'):B.append(('铁路',q.i,int(i)))
        for i in clash.TR.query(p,'intersects'):
            x=clash.ln[i].intersection(p)
            if x.length>2 and i!=getattr(q,'road',-1):c=x.centroid;j=np.argmin(np.hypot(*(q.P-[c.x,c.y]).T));B.append(('旧路',q.i,int(i),RD[i]['种类'],RD[i]['名字'],'长',round(x.length),'匝道比它高',round(float(q.z[j])-rz(i,(c.x,c.y))[0],1),'离尾巴',round(float(q.L[-1]-q.L[j]))))
    [print(b) for b in B]
