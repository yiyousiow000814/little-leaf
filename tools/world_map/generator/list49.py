import random
# zebras stand where the kerb is straight on both sides; 站前坡 again; tram rails
import json,time
from shapely import clip_by_rect as _clip49
from shapely.prepared import prep as _prep49
_Q49=_c28.Counter()
def _zebra49():
    isz=lambda p:p[0][:3]=='zeb' and p[0][3:].isdigit()
    M=[g for v in S['m'].values() for g in v];mt=_T48(M);W0=list(S['w']);wt=_T48(W0);Z=[i for i,p in enumerate(PT) if isz(p)];ZP=[Point(PT[i][1:3]) for i in Z];zt=_T48(ZP);RF=[i for i,p in enumerate(PT) if p[0]=='refuge'];rt=_T48([Point(PT[i][1:3]) for i in RF])
    OK=[r for r in RD if r['c'] in('hw','main','street','rural','lane','ped','alley') and r['l'].length>4 and not r.get('tn')];L=[LineString([z[:2] for z in r['l'].coords]) for r in OK];lt=_T48(L)
    ST=[i for i,p in enumerate(PT) if p[0] in('busbox','stopline','walksig','signal','xing') or p[0].startswith('bs_')];st=_T48([Point(PT[i][1:3]) for i in ST]);seen=set();mv={};drop=set();VS=(-2.3,-1.15,0,1.15,2.3)
    for a,i in enumerate(Z):
        if i in seen: continue
        p=PT[i];ax=(math.cos(p[3]),math.sin(p[3]));grp=[i];isl=[]
        for b in zt.query(ZP[a],predicate='dwithin',distance=14):
            j=Z[int(b)];q=PT[j]
            if j==i or abs(math.cos(q[3]-p[3]))<.95: continue
            d=(q[1]-p[1],q[2]-p[2])
            if abs(d[0]*-ax[1]+d[1]*ax[0])<1.6: grp.append(j)
        for b in rt.query(ZP[a],predicate='dwithin',distance=8 if len(grp)==1 else 13):
            q=PT[RF[int(b)]];d=(q[1]-p[1],q[2]-p[2])
            if abs(d[0]*-ax[1]+d[1]*ax[0])<1.8: isl.append(RF[int(b)])
        seen.update(grp);cx=sum(PT[j][1] for j in grp)/len(grp);cy=sum(PT[j][2] for j in grp)/len(grp);c0=Point(cx,cy)
        rs=[(L[int(k)].distance(c0),int(k)) for k in lt.query(c0,predicate='dwithin',distance=5)]
        rs=[(d+(9 if abs(math.cos(_dir49(L[k],c0)-p[3]))>.6 else 0),k) for d,k in rs]
        if not rs or min(rs)[0]>8: _Q49['zebra without a road']+=1;continue
        l=L[min(rs)[1]];s0=l.project(c0);b=(cx-55,cy-55,cx+55,cy+55);U=_prep49(unary_union([_clip49(M[k],*b) for k in mt.query(box(*b))]));V=_prep49(unary_union([_clip49(W0[k],*b) for k in wt.query(box(*b))]))
        def ends(c,t):                                     # half widths to both kerbs, None when an end does not stand on straight pavement
            n=(-math.sin(t),math.cos(t));e=(math.cos(t),math.sin(t));o=[]
            for sg in(1,-1):
                P=lambda u,v:Point(c[0]+n[0]*u*sg+e[0]*v,c[1]+n[1]*u*sg+e[1]*v);k=[]
                for v in VS:
                    f=next((u*.1 for u in range(14,170) if not U.contains(P(u*.1,v))),None)
                    if f is None: return None
                    k.append(f)
                al=(k[4]-k[0])/4.6
                if abs(al)>.3 or max(abs(k[x]-(k[2]+al*VS[x])) for x in range(5))>.17: return None
                if not all(V.contains(P(k[x]+y,VS[x])) for x in range(1,4) for y in(.35,1.45)): return None
                o.append(k[2])
            return o
        t0=p[3]+math.pi/2
        if ends((cx,cy),t0): continue
        _Q49['zebras on a corner']+=1;ok=None;oth=[ZP[int(k)] for k in zt.query(c0,predicate='dwithin',distance=60) if Z[int(k)] not in grp and Z[int(k)] not in drop]+[Point(q) for q in mv.get('new',[]) if math.dist(q,(cx,cy))<60]
        sts=[(PT[ST[int(k)]][0],Point(PT[ST[int(k)]][1:3])) for k in st.query(c0,predicate='dwithin',distance=60)]
        for d in [x*.5*g for x in range(0,57) for g in((1,-1) if x else(1,))]:
            s=s0+d
            if not 3<s<l.length-3: continue
            q=l.interpolate(s);t=_dir49(l,q);e=ends((q.x,q.y),t)
            if not e or sum(e)>19: continue
            if any(o.distance(q)<11 for o in oth) or any(o.distance(q)<(10.5 if k=='busbox' else 11 if k=='xing' else 5.5) for k,o in sts if k not in('stopline','walksig','signal')): continue
            ok=(q,t,e);break
        near=[ST[int(k)] for k in st.query(c0,predicate='dwithin',distance=9) if PT[ST[int(k)]][0] in('stopline','walksig','signal')]
        if ok is None:
            drop.update(grp);drop.update(isl);_Q49['taken out, no straight kerb near']+=1
            continue
        q,t,e=ok;n=(-math.sin(t),math.cos(t));m=(e[0]-e[1])/2;C=(q.x+n[0]*m,q.y+n[1]*m);w=sum(e);mv.setdefault('new',[]).append(C);turn=t-t0;turn=(turn+math.pi/2)%math.pi-math.pi/2
        if len(grp)==1 and not isl: k=max(4,min(16,round(w)));PT[i]=('zeb%d'%k,round(C[0],2),round(C[1],2),t+math.pi/2,max(.85,min(1.15,w/k)))
        else:
            ca,sa=math.cos(turn),math.sin(turn)
            for j in grp+isl: x,y=PT[j][1]-cx,PT[j][2]-cy;PT[j]=(PT[j][0],round(C[0]+x*ca-y*sa,2),round(C[1]+x*sa+y*ca,2),PT[j][3]+turn,*PT[j][4:])
        sh=math.dist(C,(cx,cy))
        for j in near:
            if sh<14: PT[j]=(PT[j][0],round(PT[j][1]+C[0]-cx,2),round(PT[j][2]+C[1]-cy,2),*PT[j][3:])
        _Q49['moved']+=1;_Q49['moved m']+=round(sh)
    PT[:]=[p for i,p in enumerate(PT) if i not in drop]
def _dir49(l,p):
    s=l.project(p);a,b=l.interpolate(max(0,s-1.5)),l.interpolate(min(l.length,s+1.5));return math.atan2(b.y-a.y,b.x-a.x)
def _resurf49(new,Z,kind,only=None):      # inside Z the asphalt becomes `new`; what is taken away turns into pavement along the road and grass beyond
    old=[(m,i,g) for m,v in S['m'].items() for i,g in enumerate(v) if g.intersects(Z)];O=unary_union([g.intersection(Z).buffer(.03) for *_,g in old]);R=O.difference(new.buffer(.05)).intersection(Z)
    if only is not None: R=unary_union([g for g in _pg(R.buffer(-1.9).buffer(1.95).intersection(R),1) if only(g)] or [Polygon()])
    if R.is_empty and only is not None: return 0
    if only is not None: V=O.difference(R.buffer(.05));R=unary_union([R]+[g.buffer(.05) for g in _pg(V.difference(V.buffer(-1.7).buffer(1.75)).intersection(R.buffer(9)),.2) if g.distance(R)<.5])
    A=new.intersection(Z).difference(O) if only is None else Polygon()
    for m,i,g in old: S['m'][m][i]=None;S['m'][m].extend(_pg(g.difference(R),.4))
    for m in S['m']: S['m'][m][:]=[g for g in S['m'][m] if g is not None]
    if not A.is_empty: S['m'][kind].extend(_pg(A.buffer(.05),.3))
    b9=Z.buffer(40).bounds;b8=box(*b9);near=[_clip49(g,*b9) for v in S['m'].values() for g in v if g.distance(Z)<4];solid=R if only is not None else Polygon();U=unary_union([g.buffer(.02) for g in near]);hb=unary_union([b['g'] for b in BL if b['g'].distance(Z)<5]);P=U.buffer(3).difference(U).intersection(R.buffer(.1).union(A.buffer(3.2))).union(solid).difference(hb.buffer(.1)).intersection(Z.buffer(3))
    wi=[i for i,g in enumerate(S['w']) if g.distance(P)<.3];W1=unary_union([_clip49(S['w'][i],*b9).buffer(.06) for i in wi]+[P.buffer(.08)]).buffer(.7 if only is not None else 0).buffer(-.76 if only is not None else -.06).difference(U).difference(hb);W1=unary_union([W1.intersection(b8)]+[S['w'][i].difference(b8) for i in wi]);S['w'][:]=[g for i,g in enumerate(S['w']) if i not in set(wi)]+_pg(W1,1)
    ai=[a for a in AR if a['k']=='walk' and a['g'].distance(P)<.3]
    if ai: AR[:]=[a for a in AR if not any(a is b for b in ai)];AR.extend(dict(ai[0],g=g) for g in _pg(W1,1))
    H=unary_union([R,A,P]).buffer(.5)
    for k in('ed',): S[k][:]=[u for e in S[k] for u in(_ls48(e.difference(H)) if e.intersects(H) else [e])]
    S['ed'].extend(_ln48(U.boundary.intersection(H)))
    S['f']=[z for g in S['f'] for z in(_pg(g.difference(A),.5) if g.intersects(A) else [g])]
    for a in AR:
        if a['k'] in('grassverge','verge') and a['g'].intersects(U): a['g']=a['g'].difference(U)
    A6=A.buffer(.6);PT[:]=[p for p in PT if not(b9[0]<p[1]<b9[2] and b9[1]<p[2]<b9[3]) or not(p[0] in('grate','lamp','gaslamp','lantern','glowlamp') and R.distance(Point(p[1:3]))<.8 and P.distance(Point(p[1:3]))>.3) and not(A6.distance(Point(p[1:3]))==0 and not p[0].startswith('zeb'))]
    return round(R.area)
def _smooth49(P,n=3):
    for _ in range(n): P=[P[0]]+[z for a,b in zip(P,P[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[P[-1]]
    return P
def _soft49(q,sg):                              # one flowing curve: points every metre, averaged over a few metres, the ends stay
    import numpy as np
    l=LineString(q);n=max(8,int(l.length));P=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);k=int(sg*3);a=np.concatenate([2*P[0]-P[k:0:-1],P,2*P[-1]-P[-2:-k-2:-1]]);w=np.exp(-.5*(np.arange(-k,k+1)/sg)**2);w/=w.sum();return LineString(np.stack([np.convolve(a[:,i],w,'valid') for i in(0,1)],1))
def _off49(l,d): 
    q=[z[:2] for z in l.coords];o=[]
    for i,(x,y) in enumerate(q):
        a,b=q[max(0,i-1)],q[min(len(q)-1,i+1)];h=math.dist(a,b) or 1;o.append((x-(b[1]-a[1])/h*d,y+(b[0]-a[0])/h*d))
    return LineString(o)
def _deng49():                                   # 灯河港: 站前坡 runs into the road from the north first, square; one leg of 31 m then meets 眠风环路, which now passes 12 m further out
    street=min((r for r in RD if r.get('n')=='站前坡' and r['c']=='street'),key=lambda r:r['l'].distance(Point(24240,13299)));ring=min((r for r in RD if r.get('n')=='眠风环路' and r['c']=='hw'),key=lambda r:r['l'].distance(Point(24218,13309)));side=min((r for r in RD if r['c']=='rural' and r['l'].length>200),key=lambda r:r['l'].distance(Point(24231,13290)))
    X=[(24190.8,13278.4),(24199.5,13294.5),(24212,13314),(24227.5,13331.5),(24244,13344.3),(24262,13354.6),(24281,13364.6)];c=[z[:2] for z in ring['l'].coords];f=c[0][0]>c[-1][0];c=c if f else c[::-1];h=[z for z in c if z[0]>24296]+_smooth49([(24295.5,13371.6)]+X[::-1]);ring['l']=LineString(h if f else h[::-1]);H=LineString(h[-(len(h)-len([z for z in c if z[0]>24330])):])
    c=[z[:2] for z in side['l'].coords];g=c[0][1]<c[-1][1];c=c if g else c[::-1];t=H.interpolate(H.project(Point(24213.2,13317.5)));leg=_smooth49([(24234.6,13280.6),(24229.5,13290),(24222,13304),(24217.5,13311.5),(t.x,t.y)],2);n=[z for z in c if z[1]<13279.5]+leg;side['l']=LineString(n if g else n[::-1]);LG=LineString(leg)
    c=[z[:2] for z in street['l'].coords];u=c[0][0]>c[-1][0];c=c if u else c[::-1];j=LG.interpolate(LG.project(Point(24227.6,13293.4)));n=[z for z in c if z[0]>24262]+[(24254,13303.6),(24240,13297.9),(j.x,j.y)];street['l']=LineString(n if u else n[::-1])
    # the tram: from the street with a bend of 18 m into the leg, with 16 m into the main road, round the ring on both sides
    ax=_smooth49([(24262,13307.1),(24246,13300.4),(24227.6,13293.4)],1);A=LineString([z for z in n if z[0]>24232]);Q=[z[:2] for z in A.coords]
    def bend(p,v,q,R,mx=99):                          # rounded corner at v with radius R
        a=math.atan2(p[1]-v[1],p[0]-v[0]);b=math.atan2(q[1]-v[1],q[0]-v[0]);d=(b-a+math.pi)%(2*math.pi)-math.pi;R=min(R,mx*math.tan(abs(d)/2));T=R/math.tan(abs(d)/2);m=a+d/2;o=(v[0]+math.cos(m)*R/math.sin(abs(d)/2),v[1]+math.sin(m)*R/math.sin(abs(d)/2));s=(v[0]+math.cos(a)*T,v[1]+math.sin(a)*T);e=(v[0]+math.cos(b)*T,v[1]+math.sin(b)*T);a0=math.atan2(s[1]-o[1],s[0]-o[0]);a1=math.atan2(e[1]-o[1],e[0]-o[0]);w=(a1-a0+math.pi)%(2*math.pi)-math.pi
        return [(o[0]+R*math.cos(a0+w*i/12),o[1]+R*math.sin(a0+w*i/12)) for i in range(13)]
    J=(j.x,j.y);T_=(t.x,t.y);_hl=math.dist(J,T_);s0=H.project(t);k=1 if H.interpolate(min(H.length,s0+20)).x<t.x else -1;up=[H.interpolate(s0+k*v) for v in(26,34)];up=[(z.x,z.y) for z in up]
    main=[z for z in n if z[0]>24252]+bend((24252,13302.8),J,T_,14,_hl*.52)+bend(J,T_,up[0],16,_hl*.46)+[z for z in [(H.interpolate(s0+k*v).x,H.interpolate(s0+k*v).y) for v in range(22,int((H.length-s0) if k>0 else s0),3)] if math.dist(z,(24169.4,13250.7))>38]
    TL=LineString(main);_Q49['tram bend']=1
    Z=Polygon([(24188,13268),(24198,13277),(24223,13277),(24243,13277),(24262,13298),(24262,13315),(24236,13314),(24252,13322),(24264,13328),(24290,13343),(24306,13358),(24303,13382),(24287,13384),(24255,13372),(24225,13352),(24200,13322),(24180,13292)]).difference(Point(24169.4,13250.7).buffer(29))
    A_=[(ring['l'],12.),(side['l'],6.8),(street['l'],8.6)];N=unary_union([l.buffer(w/2,cap_style=2) for l,w in A_]+[LineString(leg).buffer(4.3,cap_style=2),TL.buffer(4.4,cap_style=2),Point(24169.4,13250.7).buffer(29.5)]);N=N.buffer(6).buffer(-6);_Q49['灯河港 m2']=_resurf49(N,Z,5)
    K9=unary_union([_clip49(g,24120,13200,24360,13420) for v in S['m'].values() for g in v if g.distance(Z)<6]);D9=Z.intersection(box(24190,13279,24306,13384)).difference(K9.buffer(3.08))      # the pavement of the old street goes
    S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(D9),1.2) if g.intersects(D9) else [g])]
    for a in list(AR):
        if a['k']=='walk' and a['g'].intersects(D9): a['g']=a['g'].difference(D9)
    # marks
    B=Z.buffer(2);S['mk'][:]=[(k_,q) for k_,l in S['mk'] for q in(_ls48(l.difference(B)) if l.intersects(B) else [l]) if q.length>.8]
    HH=LineString([z for z in h if z[0]<24304]);near=lambda l,p,r: l.difference(p.buffer(r));cut=Point(24169.4,13250.7).buffer(35)
    S['mk'].extend(('h',q) for q in _ls48(HH.difference(cut)));S['mk'].extend(('e',q) for d in(4.9,-4.9) for q in _ls48(_off49(HH,d).difference(cut).difference(LG.buffer(11,cap_style=2) if _off49(HH,d).distance(Point(24223,13302))<_off49(HH,-d).distance(Point(24223,13302)) else Polygon())))
    y=substring(LG,LG.project(Point(J))+7,LG.length-8.5);S['mk'].append(('m',y));S['mk'].append(('m',substring(street['l'],*sorted((street['l'].project(Point(24236.5,13296.8)),street['l'].project(Point(24262,13307)))))))
    PT[:]=[p for p in PT if not((p[0] in('giveway','busbox','bs_gas','zeb9') and 24150<p[1]<24350 and Z.buffer(3).contains(Point(p[1:3])) and p[2]>13290 and not(p[1]>24255 and p[2]<13318)) or (p[0]=='arrow' and Z.contains(Point(p[1:3]))))]
    def give(l,s,d,w):                           # l runs toward the main road, s metres along: the line across the left half, teeth toward the driver
        p,q=l.interpolate(s-1),l.interpolate(s);m=math.dist((p.x,p.y),(q.x,q.y));e=((q.x-p.x)/m,(q.y-p.y)/m);v=(e[1],-e[0]);PT.append(('yield',round(q.x+v[0]*w/4,2),round(q.y+v[1]*w/4,2),round(math.atan2(e[1],e[0])-math.pi/2,4),round((w/2-.5)/3.4,3)))
    give(LG,LG.length-7,1,8.6);sl=LineString(n if n[0][0]>n[-1][0] else n[::-1]);give(sl,sl.length-5.6,1,8.6)
    # both bus stops of the main road on its new edge, well past the junction
    for s,sg in((HH.project(Point(24266,13356.8)),1),(HH.project(Point(24250,13348)),-1)):
        p,q=HH.interpolate(s-1),HH.interpolate(s+1);m=math.dist((p.x,p.y),(q.x,q.y));e=((q.x-p.x)/m,(q.y-p.y)/m);e=e if e[0]>0 else(-e[0],-e[1]);v=(e[1],-e[0]);a=math.atan2(e[1],e[0]);c_=HH.interpolate(s);PT.append(('busbox',round(c_.x+v[0]*4.4*sg,2),round(c_.y+v[1]*4.4*sg,2),round(a if sg>0 else a+math.pi,3),1));PT.append(('bs_gas',round(c_.x+(v[0]*8.0+e[0]*1)*sg,2),round(c_.y+(v[1]*8.0+e[1]*1)*sg,2),round(a if sg>0 else a+math.pi,3),1))
    # zebra over the street where it is straight; the one over the northern road stays
    p=street['l'].interpolate(street['l'].project(Point(24243.5,13299.4)));PT.append(('zeb9',round(p.x,2),round(p.y,2),round(math.atan2(-5.7,-14)+math.pi/2,3),1))
    # service lanes behind the houses: the cars of 18 to 32 come out on the northern road, 35 m before the junction
    ex=next(r for r in RD if r['c']=='lane' and 3.9<r['w']<4.5);new=[]
    for nm,P in(('站前坡北一巷',[(24248.4,13256),(24241,13252.2),(24224,13245.6),(24204,13241.5)]),('站前坡北二巷',[(24250.2,13252.8),(24254,13259),(24262,13265.6),(24273,13268.3),(24284,13272.5),(24299,13278.6),(24311,13285.6)])):
        q=side['l'].interpolate(side['l'].project(Point(P[0])));l=LineString(_smooth49([(q.x,q.y)]+P[1:],2));RD.append({**{k_:([] if isinstance(v,list) else v) for k_,v in ex.items()},'l':l,'n':nm,'w':4.2,'c':'lane','bus':0,'rear':1});new.append(l)
    G=unary_union([l.buffer(2.1,cap_style=2) for l in new]+[Point(l.coords[-1]).buffer(5.6) for l in new]+[side['l'].buffer(3.2)]).buffer(3).buffer(-3).difference(side['l'].buffer(3.15)).intersection(unary_union([l.buffer(9) for l in new]));old=[g for v in S['m'].values() for g in v if g.distance(G)<1];sk=next(m for m,v in S['m'].items() for g in v if g.distance(new[0])<.5)
    S['m'][sk].extend(_pg(G.difference(unary_union(old)).buffer(.03),1));S['w'][:]=[u for g in S['w'] for u in(_pg(g.difference(G.buffer(.05)),1) if g.intersects(G) else [g])];S['ed'][:]=[u for e in S['ed'] for u in(_ls48(e.difference(G.buffer(.4))) if e.intersects(G) else [e])];G6=G.buffer(1.2);PT[:]=[p for p in PT if not 24150<p[1]<24350 or G6.distance(Point(p[1:3]))>0]
    for a in AR:
        if a['k']=='walk' and a['g'].intersects(G): a['g']=a['g'].difference(G.buffer(.05))
    for l in list(LN):
        if l['l'].intersects(G) and l['k'] in('fence','hedge','lowwall','notch'):
            e=_ls48(l['l'].difference(G.buffer(.8)));l['l']=e[0] if e else LineString([(0,0),(0,.01)]);LN.extend(dict(l,l=x) for x in e[1:])
    # what lies between the houses and the main road: a small square with trees and benches
    hb=unary_union([b['g'] for b in BL if b['g'].distance(Point(24215,13296))<50]);yd=unary_union([a['g'] for a in AR if a['k'] in('yard','garden','court','court_d') and a['g'].area<900 and a['g'].distance(Point(24215,13296))<50]);W_=unary_union([g for g in S['w'] if g.distance(Point(24215,13300))<60]);M_=unary_union([g for v in S['m'].values() for g in v if g.distance(Point(24215,13300))<60])
    for nm,P in(('a',Polygon([(24196,13276),(24236,13282),(24226,13316),(24213,13318),(24192,13282)])),('b',Polygon([(24224,13296),(24262,13306),(24268,13325),(24290,13340),(24304,13354),(24300,13362),(24262,13350),(24216,13318)]))):
        F=P.difference(unary_union([hb.buffer(.2),yd,W_,M_]).buffer(.05));F=[g for g in _pg(F.buffer(-.7).buffer(.7),14)]
        for g in F:
            AR.append(dict(k='plaza' if nm=='a' else 'park',g=g.buffer(.12),pri=1.2));PT[:]=[p for p in PT if not 24150<p[1]<24350 or not g.contains(Point(p[1:3]))];q=random.Random(int(g.area));got=[];b=g.bounds
            for _ in range(500):
                p=Point(q.uniform(b[0],b[2]),q.uniform(b[1],b[3]));kd='tree' if len(got)%3!=2 else 'bench'
                if g.buffer(-2.2 if kd=='tree' else -1.3).contains(p) and all(p.distance(z)>(6.2 if kd=='tree' else 3.6) for z in got) and len(got)<g.area/26: got.append(p);PT.append((q.choice(('redmaple','jpine','ginkgo')),round(p.x,2),round(p.y,2),q.uniform(0,6),round(q.uniform(.55,.7),2)) if kd=='tree' else ('bench',round(p.x,2),round(p.y,2),.41,1))
    # tram lines
    c_=(24169.4,13250.7);L1=[l for l in LN if l['k']=='tram' and l['l'].distance(Point(24212,13287))<6];nt=L1[0];LN[:]=[l for l in LN if not any(l is z for z in L1)]
    a=[z[:2] for z in next(l['l'] for l in L1 if l['l'].coords[0][0]>24400 or l['l'].coords[-1][0]>24400).coords];a=a if a[0][0]>a[-1][0] else a[::-1];LN.append(dict(nt,l=LineString([z for z in a if z[0]>24262]+[z for z in main if z[0]<24262])));b_=[z[:2] for z in next(l['l'] for l in L1 if l['l'].coords[-1][0]<24100 or l['l'].coords[0][0]<24100).coords];b_=b_ if b_[0][0]>b_[-1][0] else b_[::-1];wst=[z for z in b_ if math.dist(z,c_)>39 and z[0]<24150];LN.append(dict(nt,l=LineString(wst)))
    e1=main[-1];e2=wst[0];pe=main[-2];pw=wst[1]
    def side_(p,q,d): h_=math.dist(p,q);return(p[0]-(q[1]-p[1])/h_*d,p[1]+(q[0]-p[0])/h_*d)
    for sg in(1,-1):                           # one track round each side of the island
        s=side_(e1,(2*e1[0]-pe[0],2*e1[1]-pe[1]),-2.15*sg);e=side_(e2,pw,-2.15*sg);a0=math.atan2(e1[1]-c_[1],e1[0]-c_[0]);a1=math.atan2(e2[1]-c_[1],e2[0]-c_[0]);w=(a1-a0)%(2*math.pi) if sg>0 else -((a0-a1)%(2*math.pi));m=[(c_[0]+20.3*math.cos(a0+w*x),c_[1]+20.3*math.sin(a0+w*x)) for x in [.23+.54*i/24 for i in range(25)]];s2=(s[0]+(e1[0]-pe[0])/math.dist(e1,pe)*4,s[1]+(e1[1]-pe[1])/math.dist(e1,pe)*4);e3=(e[0]-(pw[0]-e2[0])/math.dist(e2,pw)*4,e[1]-(pw[1]-e2[1])/math.dist(e2,pw)*4);LN.append(dict(nt,k='tram1',l=_soft49([s]+_smooth49([s2]+m+[e3],3)+[e],5)))
    W['tram49']=dict(main=main,west=wst)
    print('deng49',round(TL.length),[round(z) for z in Z.bounds])
def _link49():                                   # 小叶镇: five lanes behind 站前街 had no way out for a car
    m=min((r for r in RD if r.get('n')=='站前街' and r['c'] in('main','street')),key=lambda r:r['l'].distance(Point(8795,7124)));a=min((r for r in RD if r['c']=='lane' and r['l'].length>20),key=lambda r:r['l'].distance(Point(8796,7165)))
    p,q=m['l'].interpolate(m['l'].project(Point(8795.5,7124))),a['l'].interpolate(a['l'].project(Point(8795,7165)));l=LineString([(p.x,p.y),(8795.6,7146),(q.x,q.y)]);ex=next(r for r in RD if r['c']=='lane' and 3.9<r['w']<4.5);RD.append({**{k_:([] if isinstance(v,list) else v) for k_,v in ex.items()},'l':l,'n':None,'w':5.,'c':'lane','bus':0})
    Z=box(8784,7118,8808,7172);N=unary_union([l.buffer(2.5,cap_style=2)]+[_clip49(g,8700,7050,8900,7250) for v in S['m'].values() for g in v if g.distance(Z)<1]);N=N.buffer(4).buffer(-4);k=next(m_ for m_,v in S['m'].items() for g in v if g.distance(a['l'])<.1);_resurf49(N,Z,k);S['mk'].append(('m',LineString([l.interpolate(7),l.interpolate(l.length-5)])))
    for x in AR:
        if x['k'] in('court','court_d','park') and x['g'].intersects(l.buffer(2.6)): x['g']=x['g'].difference(l.buffer(2.6))
    LN[:]=[dict(u,l=e) for u in LN for e in(_ls48(u['l'].difference(l.buffer(3))) if u['l'].distance(l)<3 and u['k'] not in('canal','drain','tram') else [u['l']])]
def _rail49():                                   # tram tracks turn in a bend of 11 m, they never stop dead at a corner
    G=_c28.defaultdict(list)
    for l in LN:
        if l['k']=='tram': G[l.get('n')].append(l)
    def rd(q):
        o=[q[0]]
        for a,v,b in zip(q,q[1:],q[2:]):
            a1=math.atan2(a[1]-v[1],a[0]-v[0]);b1=math.atan2(b[1]-v[1],b[0]-v[0]);d=abs((b1-a1+math.pi)%(2*math.pi)-math.pi);la,lb=math.dist(a,v),math.dist(b,v)
            if d>math.radians(150) or d<.3: o.append(v);continue
            T=min(11/math.tan(d/2),la*.48,lb*.48);p0=(v[0]+math.cos(a1)*T,v[1]+math.sin(a1)*T);p1=(v[0]+math.cos(b1)*T,v[1]+math.sin(b1)*T)
            o+=[((1-t)**2*p0[0]+2*t*(1-t)*v[0]+t*t*p1[0],(1-t)**2*p0[1]+2*t*(1-t)*v[1]+t*t*p1[1]) for t in [i/8 for i in range(9)]];_Q49['tram bends']+=1
        return o+[q[-1]]
    for n,L in G.items():
        U=[LineString([z[:2] for z in l['l'].coords]).simplify(.4) for l in L];C=[list(u.coords) for u in U];E=_c28.defaultdict(list)
        for i,c in enumerate(C):
            for e in(0,-1): E[tuple(round(z/2) for z in c[e])].append((i,e))
        ar=[]
        for k,v in E.items():
            for x in range(len(v)):
                for y in range(x):
                    (i,e),(j,f)=v[x],v[y];p=C[i][e];a=U[i].interpolate(11 if e==0 else U[i].length-11);b=U[j].interpolate(11 if f==0 else U[j].length-11);a1=math.atan2(a.y-p[1],a.x-p[0]);b1=math.atan2(b.y-p[1],b.x-p[0]);d=abs((b1-a1+math.pi)%(2*math.pi)-math.pi)
                    if .6<d<math.radians(150): ar.append(LineString([((1-t)**2*a.x+2*t*(1-t)*p[0]+t*t*b.x,(1-t)**2*a.y+2*t*(1-t)*p[1]+t*t*b.y) for t in [z/10 for z in range(11)]]));_Q49['tram bends at stops']+=1;_q=(i,e)
        nl=[]
        for i,u in enumerate(U):                    # the same street is drawn once
            r=LineString(rd(C[i]))
            for w in nl: r=r.difference(w.buffer(.25,cap_style=2))
            nl+=_ls48(r)
        for l in L: l['_x']=1
        LN.extend({k_:v_ for k_,v_ in dict(L[0],l=u).items() if k_!='_x'} for u in nl+ar)
    LN[:]=[l for l in LN if not l.get('_x')]
    for l in LN: l.pop('_x',None)
for _f in(_zebra49,_deng49,_link49,_rail49):
    _t0=time.time()
    try: _f();print(_f.__name__,round(time.time()-_t0,1),flush=True)
    except Exception as _e: import traceback;print('list49',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list49',dict(_Q49))
