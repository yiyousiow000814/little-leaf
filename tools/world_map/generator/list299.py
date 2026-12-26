# things in the yards: whole outline inside the yard, clear of houses, walls, paving and each other
import shapely,math
from shapely.geometry import Point,Polygon,LineString,box
from shapely import affinity
from collections import Counter
# one loose bit of wall that ran into the river
LN[:]=[l for l in LN if not(l['k']=='whitewall' and l['l'].length<16 and l['l'].distance(Point(24736,6468))<4 and l['l'].centroid.y<6471)]
_HS={'cloth':(5.5,1.2),'cloth_w':(4.8,1.2),'greens':(1.85,.95),'sandpit':(1.9,1.9),'flowerbed':(1.9,1.2),'tableset':(1.2,1.2),'table':(1.,.8),'swing':(2.1,.9),'bikerack':(1.2,.9),'bench':(1.1,.4),'pottedtree':(.5,.5),'toro':(.5,.5),'stone':(.6,.5),'barrel':(.45,.45),'crate':(.5,.5),'bin':(.4,.4),'bike':(.9,.35),'blooms':(.8,.7),'bamboo_t':(.9,.6),'pine':(.4,.4),'ginkgo':(.4,.4),'round':(.4,.4),'orange_t':(.4,.4),'redmaple':(.4,.4),'sakura':(.4,.4),'rug':(1.3,1),'rug_b':(1.3,1),'rug_g':(1.3,1)}
_WK={'hedge','fence','lowwall','wall','stonewall','bamboo','picket','whitewall','adobewall','mudwall','wall2'};yc=Counter();_oa={a['g'].wkb for a in _live['areas']}
_yd=[a['g'] for a in AR if (a['k'] in('garden','court','jgarden','court_d','lawn') or a.get('yd')) and a['k'] not in('park','quay','asphalt') and 8<a['g'].area<1500 and a['g'].geom_type=='Polygon' and a['g'].is_valid];_nw=[l['l'] for l in LN if l['k'] in _WK];_ow2={l['l'].wkb for l in _live['lines']}
_yT=shapely.STRtree(_yd);_wT2=shapely.STRtree(_nw);_nn=[z for z in _nw if z.wkb not in _ow2];_nT=shapely.STRtree(_nn);_bg=[b['g'] for b in BL];_bT=shapely.STRtree(_bg)
_pv=[g for g in S['w']+S['f'] if g.is_valid]+[a['g'] for a in AR if (a['k'][:2]=='dv' or a['k'] in('pond','water') and a['g'].area<200) and a['g'].is_valid];_pT=shapely.STRtree(_pv)
def _fp(k,x,y,r,s):
    w,h=_HS[k];c,q=math.cos(r)*s,math.sin(r)*s;return Polygon([(x+a*c-b*q,y+a*q+b*c) for a,b in((-w,-h),(w,-h),(w,h),(-w,h))])
IX=[i for i,p in enumerate(PT) if p[0] in _HS];P_=[Point(PT[i][1],PT[i][2]) for i in IX];iy={}
A1,A2=_yT.query(P_,'dwithin',distance=.8)
for a,j in zip(A1,A2): iy.setdefault(int(a),[]).append(int(j))
A1,A2=_yT.query(P_,'dwithin',distance=3.5)
for a,j in zip(A1,A2):
    if int(a) not in iy and PT[IX[a]][0] in ("cloth","cloth_w","greens"): iy['x%d'%a]=int(j)
for k_ in [k for k in iy if isinstance(k,str)]: iy.setdefault(int(k_[1:]),[]).append(iy.pop(k_)) if False else iy.__setitem__(int(k_[1:]),iy.get(int(k_[1:]),[])+[iy.pop(k_)])
F={};cell={}
def _c(g): x0,y0,x1,y1=g.bounds;return [(x,y) for x in range(int(x0//8),int(x1//8)+1) for y in range(int(y0//8),int(y1//8)+1)]
for a in iy:
    p=PT[IX[a]];F[a]=_fp(p[0],p[1],p[2],p[3] if len(p)>3 else 0,p[4] if len(p)>4 else 1)
AA=sorted(F);G=[F[a] for a in AA];bad=set()
for T,L,lim in((_bT,_bg,.12),(_pT,_pv,.35)):
    q,j=T.query(G,'intersects');ar=shapely.area(shapely.intersection([G[i] for i in q],[L[i] for i in j]));bad|={AA[i] for i,v in zip(q,ar) if v>lim*min(1,G[i].area)}
q,j=_nT.query(G,'intersects');bad|={AA[i] for i in q}
q,j=shapely.STRtree(G).query(G,'intersects');m=q<j;q,j=q[m],j[m];ar=shapely.area(shapely.intersection([G[i] for i in q],[G[i] for i in j]))
print('bad',len(bad),'overlaps',int((ar>.5).sum()))
for i,k,v in zip(q,j,ar):
    if v>.5 and (PT[IX[AA[i]]][0][:5]=='cloth' or PT[IX[AA[k]]][0][:5]=='cloth'): bad.add(AA[i] if PT[IX[AA[i]]][0][:5]=='cloth' else AA[k])
for a in AA:
    if a not in bad:
        for c in _c(F[a]): cell.setdefault(c,[]).append(F[a])
drop=set()
for a in sorted(bad,key=lambda a:-F[a].area):
    p=PT[IX[a]];k=p[0];x,y=p[1],p[2];r=p[3] if len(p)>3 else 0;s=p[4] if len(p)>4 else 1;q=Point(x,y);Yg=min((_yd[j] for j in iy[a]),key=lambda g:g.distance(q));best=None
    C=Yg.exterior.coords;e=max(zip(C,C[1:]),key=lambda t:math.dist(*t));ax=math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]);big=_HS[k][0]>1.5
    B=Yg.bounds;In=Yg.buffer(-.45);ob=[_bg[int(j)] for j in _bT.query(Yg,'dwithin',distance=1)]+[_pv[int(j)] for j in _pT.query(Yg,'intersects')]+[_nw[int(j)].buffer(.15) for j in _wT2.query(Yg,'intersects')]
    pos=sorted(((math.hypot(dx,dy),x+dx,y+dy) for dx in [i*.8 for i in range(-13,14)] for dy in [i*.8 for i in range(-13,14)]),key=lambda t:t[0]);ss=(s,.72*s,.52*s) if k[:5]=='cloth' else (s,)
    for s2 in ss:
        for d,X,Yy in pos:
            if not In.contains(Point(X,Yy)): continue
            for r2 in ((r,ax,ax+math.pi/2) if big else (r,)):
                f=_fp(k,X,Yy,r2,s2)
                if In.contains(f) and not any(o.intersects(f) for o in ob) and not any(o.intersects(f) for c in _c(f) for o in cell.get(c,[])): best=(X,Yy,r2,s2,f);break
            if best: break
        if best: break
    if best is None: drop.add(IX[a]);yc['away '+k]+=1;continue
    PT[IX[a]]=(k,best[0],best[1],best[2],best[3])+tuple(p[5:]);yc['moved']+=1
    for c in _c(best[4]): cell.setdefault(c,[]).append(best[4])
PT[:]=[p for i,p in enumerate(PT) if i not in drop];print('yard things',dict(yc))
