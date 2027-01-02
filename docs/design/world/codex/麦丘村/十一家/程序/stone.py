# 麦丘村石墙的砌法：大小石头混着、缝浅而细、转角和门窗边用整块的大石
import numpy as np, math
from shapely.geometry import Polygon as _PG, box as _BX
SW_=dict(field='cdbf9f',light='dccfb0',warm='c9b491',cool='bdb59d',mortar='d6c9ab',dress='ddd0b3',sill='e0d5bb')
RW=np.random.default_rng(90)
def _tone(c,s=.022,w=.010):k=RW.normal(1,s);return np.clip(np.array(lin(c))*k*(1+RW.normal(0,w,3)),0,1)
class _Mesh:
    def __init__(s):s.P=[];s.F=[];s.C=[];s.U=[];s.n=0
    def stone(s,g,p,c,r=.030,tilt=.0):
        """g: 面上的形状（x,z），p: 凸出墙面多少"""
        g=g.buffer(-r).buffer(r*.92,quad_segs=3)
        if g.is_empty or g.geom_type!='Polygon' or g.area<.004:return
        g=g.simplify(.0025);o=np.array(g.exterior.coords)[:-1]
        if g.exterior.is_ccw is False:o=o[::-1]
        b=min(.016,r*.45);i=g.buffer(-b,join_style='round')
        if i.is_empty or i.geom_type!='Polygon':return
        m=o.mean(0);q=m+(o-m)*(1-b/np.maximum(np.linalg.norm(o-m,axis=1),.03))[:,None];n=len(o);b0=len(s.P)
        for x,z in o:s.P.append((x,.012,z))
        for x,z in o:s.P.append((x,-p*.45,z))
        for x,z in q:s.P.append((x,-p,z))
        s.P.append((m[0],-p,m[1]))
        of=RW.uniform(0,40,2)
        cc=[]
        def f(*t):
            for q in((t[0],t[1],t[2]),(t[0],t[2],t[3])) if len(t)==4 else(t,):
                s.F.append(q)
                for k in q:x,y,z=s.P[k];s.U.append((x+of[0],z+of[1]))
        for k in range(n):
            j=(k+1)%n
            f(b0+k,b0+j,b0+n+j,b0+n+k);cc+=[.94]*2;f(b0+n+k,b0+n+j,b0+2*n+j,b0+2*n+k)
            up=(o[k][1]+o[j][1])/2-m[1];cc+=[1.06 if up>0 and abs(o[k][1]-o[j][1])<abs(o[k][0]-o[j][0])*.5 else (.96 if up<0 else 1.)]*2
            f(b0+2*n+k,b0+2*n+j,b0+3*n);cc.append(1.)
        for v in cc:s.C.append(np.clip(c*v,0,1))
    def out(s,name,t):
        if s.F:tris(name,s.P,s.F,np.array(s.C),'stone',s.U,parent=t,smooth=False)
def field(ms,LW,z0,top,ops,hr=(.16,.27),ln=(.20,.60),p=(.008,.020),edge=0.):
    if CFG.get('静'):hr,ln,p=(.21,.32),(.34,.80),(.007,lnv(.010,.016,.020)) # 石头大一点、少一点、缝浅
    z=z0;zmax=max(top(0),top(-LW/2+.01));taken=[]
    while z<zmax-.04:
        h=RW.uniform(*hr);nxt=[];iv=[(-LW/2+edge,LW/2-edge)]
        for a,b,zt in taken:iv=[q for s in iv for q in((s[0],min(s[1],a)),(max(s[0],b),s[1])) if q[1]-q[0]>.05]
        for a,b in iv:
            x=a
            while x<b-.01:
                l=RW.uniform(*ln);l=b-x if b-x-l<ln[0]*.75 else l;hh=h
                if RW.random()<.15 and .28<l<.50:hh=h+RW.uniform(*hr)*.9;nxt.append((x,x+l,z+hh))
                j=RW.normal(0,.010,(4,2));g=_PG([(x+j[0,0],z+j[0,1]),(x+l+j[1,0],z+j[1,1]),(x+l+j[2,0],z+hh+j[2,1]),(x+j[3,0],z+hh+j[3,1])]).buffer(-.0055)
                xs=np.linspace(x-.05,x+l+.05,5);g=g.intersection(_PG([(x-.05,z0-1),(x+l+.05,z0-1)]+[(v,top(v)-.01) for v in xs[::-1]]))
                for c,ob,w,oh in ops:
                    if x<c+w/2 and x+l>c-w/2 and z<ob+oh and z+hh>ob:g=g.difference(_BX(c-w/2,ob,c+w/2,ob+oh))
                q=RW.random();col='light' if q<.07 else 'warm' if q<.15 else 'cool' if q<.20 else 'field'
                for gg in(g.geoms if hasattr(g,'geoms') else [g]):
                    if gg.geom_type=='Polygon' and gg.area>.006:ms.stone(gg,RW.uniform(*p),_tone(SW_[col]),r=min(.045,.19*min(l,hh)))
                x+=l
        taken=[(a,b,zt-0) for a,b,zt in nxt];
        # 跨两层的石头占住下一层；下一层的高度跟着它
        z+=h
        if taken:hr_=np.mean([q[2] for q in taken])-z;hr_=min(max(hr_,hr[0]),hr[1]);h2=hr_;taken=[(a,b,z+h2) for a,b,_ in taken]
def dress(ms,x0,z0,x1,z1,p=.036,c='dress'):
    j=RW.normal(0,.004,(4,2));ms.stone(_PG([(x0+j[0,0],z0+j[0,1]),(x1+j[1,0],z0+j[1,1]),(x1+j[2,0],z1+j[2,1]),(x0+j[3,0],z1+j[3,1])]).buffer(-.005),p+RW.normal(0,.002),_tone(SW_[c],.014,.005),r=.028)
def stonewall(f,bk,LW,e_,r_,ops,ws,ds,t,top):
    tp=top or (lambda x:e_);_cw(f'wallm',LW,-1.2,r_ if top else e_,ops,np.array(lin(SW_['field' if CFG.get('静') else 'mortar']))*(1.4 if CFG.get('静') else 1),'joint' if CFG.get('静') else 'plaster',t,top)
    ms=_Mesh();field(ms,LW,-.80,tp,ops);ms.out('wallst',t)
    md=_Mesh();par=0 if f in'SN' else 1
    for s in(-1,1): # 转角石：长短交错，两面墙咬住
        if bk==1 and ((f=='S' and s>0) or (f=='N' and s<0)):continue
        n=round((e_+.80)/.30);h=(e_+.80)/n
        for k in range(n):
            l=(.52 if (k+par)%2==0 else .27)+RW.uniform(-.03,.03);a=s*(LW/2+.036);b=s*(LW/2-l);dress(md,min(a,b),-.80+k*h,max(a,b),-.80+(k+1)*h)
    for c,z,w,h,*a in ws+ds:
        door=(c,z,w,h) in [tuple(q[:4]) for q in ds];lh=.30 if door else .24;n=max(3,round(h/.30));hh=h/n
        for s in(-1,1):
            for k in range(n):
                l=(.33 if (k+(s>0))%2==0 else .20)+RW.uniform(-.02,.02);x=c+s*w/2;dress(md,min(x,x+s*l),z+k*hh,max(x,x+s*l),z+(k+1)*hh)
        # 过梁：中间一块拱心石，两边两块斜着接
        L_=w/2+.24;kx=.10 if w<1.5 else .12;zb,zt=z+h,z+h+lh
        for s in(-1,1):md.stone(_PG([(c+s*kx*.8,zb),(c+s*L_,zb),(c+s*(L_+.03),zt-.02),(c+s*kx*1.25,zt)]).buffer(-.005),.038,_tone(SW_['dress'],.012,.004),r=.026)
        md.stone(_PG([(c-kx*.8,zb-.012),(c+kx*.8,zb-.012),(c+kx*1.3,zt+.05),(c-kx*1.3,zt+.05)]).buffer(-.005),.052,_tone(SW_['light'],.01,.004),r=.024)
    md.out('wallq',t)
    for c,z,w,h,*a in ws: # 窗台：整块，往外伸
        box((w+.34,.20,.10),(c,-.005,z-.05),axis=0,col=lin(SW_['sill']),bev=.014,kind=.2)
    if f=='S' and bk==0 and top: # 山墙上通阁楼的小木门
        lw,lz,lh=.74,3.72,.98;gw_=CFG.get('山墙窗')   # 设计数字里写了山墙窗的，这里是玻璃窗，不是木门
        if gw_:lw,lz,lh=gw_['宽'],gw_['底'],gw_['高']
        for k in range(0 if gw_ else 5):box((lw/5-.006,.045,lh),(-lw/2+(k+.5)*lw/5,-.030,lz+lh/2),axis=2,col=lin('8a6a4a'),bev=.006,kind=1.1,va=.05)
        for q in(() if gw_ else (.20,.78)):box((lw-.06,.03,.09),(0,-.062,lz+lh*q),axis=0,col=lin('7d5f42'),bev=.006,kind=1.1);box((lw*.5,.008,.035),(-lw*.22,-.080,lz+lh*q),axis=0,col=lin('3f474d'),bev=.003,kind=.1)
        m2=_Mesh();n=3
        for s in(-1,1):
            for k in range(n):l=.30 if (k+(s>0))%2 else .19;x=s*lw/2;dress(m2,min(x,x+s*l),lz+k*lh/n,max(x,x+s*l),lz+(k+1)*lh/n,.050)
        for s in(-1,1):m2.stone(_PG([(s*.08,lz+lh),(s*.60,lz+lh),(s*.62,lz+lh+.20),(s*.11,lz+lh+.22)]).buffer(-.005),.052,_tone(SW_['dress'],.01,.004),r=.024)
        m2.stone(_PG([(-.08,lz+lh-.01),(.08,lz+lh-.01),(.115,lz+lh+.27),(-.115,lz+lh+.27)]).buffer(-.005),.062,_tone(SW_['light'],.01,.004),r=.024);m2.out('wallq',t)
        box((lw+.34,.20,.10),(0,-.01,lz-.05),axis=0,col=lin(SW_['sill']),bev=.014,kind=.2)
