import shapely as _sh,shapely.geometry.base as _sgb
def _robust(nm,fn):                                       # GEOS now and then stumbles over two nearly equal lines: try again with clean input on a fine grid
    o=getattr(_sgb.BaseGeometry,nm)
    def f(self,other,*a,**k):
        try: return o(self,other,*a,**k)
        except _sh.errors.GEOSException:
            def _top(g):                                   # make_valid can leave stray lines beside the polygons; keep the highest dimension only
                g=_sh.make_valid(g);p=_sh.get_parts(g).tolist() if g.geom_type=='GeometryCollection' else None
                if not p: return g
                p=[u for q in p for u in _sh.get_parts(q).tolist()];d=max(_sh.get_dimensions(u) for u in p);return _sh.unary_union([u for u in p if _sh.get_dimensions(u)==d])
            return fn(_top(self),_top(other),grid_size=1e-4)
    setattr(_sgb.BaseGeometry,nm,f)
if not hasattr(_sgb,'_rb'): _sgb._rb=1;_robust('difference',_sh.difference);_robust('intersection',_sh.intersection);_robust('union',_sh.union)
# how ways meet: widths by the traffic they carry, ends joined, pavements, zebra crossings. Works on world.pkl after touch.py (terrain.py reads the result); joints2.py makes the rounded corners for the drawing
import pickle,math,json,os,collections,numpy as np
from shapely.geometry import Point,LineString,Polygon,MultiPolygon,box
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
from shapely import affinity
W=pickle.load(open('/tmp/h/world.pkl','rb'));RD,BL,AR,PT,LN=[W[k] for k in('roads','blds','areas','pts','lines')];C9=pickle.load(open('/tmp/h/coast9.pkl','rb'));NT=collections.Counter()
for _q in W['pois']:                                   # 'nobody may speak of fallen leaves' was dropped
    if isinstance(_q.get('d'),str): _q['d']=_q['d'].replace('在这里不准谈论落叶。','')
if any(a['k']=='walk' for a in AR): raise SystemExit('joints already made')
CAR=('hw','ramp','main','street','rural','lane');FOOT=('path','ped','alley','steps','trail','track');RK=dict(hw=6,ramp=5,main=5,street=4,rural=4,lane=3,ped=2,alley=2,steps=1,track=1,path=1,trail=0,ghost=-1)
poly=lambda g:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and not u.is_empty]
WG=[u for a in AR if a['k'] in('water','canalw','moat','pool','pond','lake') for u in poly(a['g'])]+[u for g in C9['RIVS'] for u in poly(g)];WT=STRtree(WG);SEA=C9['LAND']
bridged=lambda r:unary_union([b.buffer(2.5) for k in('br','tn','ov') for b in(r.get(k) or [])]) if any(r.get(k) for k in('br','tn','ov')) else None
def dirat(l,s): a,b=l.interpolate(max(0,s-3)),l.interpolate(min(l.length,s+3));return math.atan2(b.y-a.y,b.x-a.x)
exec(open('/tmp/h/wanggui.py').read())
exec(open('/tmp/h/watermove.py').read())
exec(open('/tmp/h/depotroad.py').read())
exec(open('/tmp/h/railfix.py').read())
exec(open('/tmp/h/tidy.py').read())
exec(open('/tmp/h/harbour.py').read())
exec(open('/tmp/h/seaways.py').read())
exec(open('/tmp/h/highway.py').read())
_RMP=[(r,r['l']) for r in RD if r['c']=='ramp']
def _rg(at):
    """a motorway ramp keeps its shape: no program that ties loose ends together may draw it on across the fields"""
    for r,l in _RMP:
        if r['l'].length>l.length+8: print('ramp put back',at,round(r['l'].length),round(l.length),[round(v) for v in l.coords[0][:2]]);r['l']=l
# ---------------------------------------------------------------- who drives where
BUSL=[];n_=json.load(open('/tmp/h/net1.json'))
for l in n_['lines']:
    if l['m']=='bus':
        for p in l['p']:
            if len(p)>=4: BUSL.append(LineString([(p[i],p[i+1]) for i in range(0,len(p),2)]))
TRK=[LineString(c) for c in pickle.load(open('/tmp/h/truck.pkl','rb')) if len(c)>1] if os.path.exists('/tmp/h/truck.pkl') else []
HV=[l.buffer(3.2) for l in BUSL];HT=STRtree(HV) if HV else None;TV=[l.buffer(3.2) for l in TRK];TT_=STRtree(TV) if TV else None
def used(l,T,V):
    if T is None: return 0
    q=[V[i] for i in T.query(l,predicate='intersects')];return l.intersection(unary_union(q)).length if q else 0
for r in RD:
    if r['c'] in CAR: r['bus']=used(r['l'],HT,HV)>min(25,r['l'].length*.6);r['trk']=used(r['l'],TT_,TV)>min(25,r['l'].length*.6)
# ---------------------------------------------------------------- a lane that runs along inside a brook goes on the bank; two footbridges from one spot become one
def beside(r,x0,y0):
    """push the part of a road that lies in narrow water to one bank; it crosses once, squarely, at the end"""
    l=r['l'];n=max(3,int(l.length/4));P=[l.interpolate(i/n,normalized=True) for i in range(n+1)];w=unary_union([WG[i] for i in WT.query(l,predicate='intersects')]).buffer(r['w']/2+1.6);R=[i for i,p in enumerate(P) if w.contains(p)]
    if len(R)<5: return
    a,b=R[0],R[-1];t=dirat(l,l.project(P[a]));S=None;Q=[]
    for i in range(a,b+1):
        p=P[i];best=None
        for sg in((1,-1) if S is None else (S,)):
            for d in np.arange(0,22,.5):
                q=Point(p.x-math.sin(t)*d*sg,p.y+math.cos(t)*d*sg)
                if not w.contains(q):
                    if best is None or d<best[0]: best=(d,sg,q)
                    break
        if best is None: return
        S=best[1];Q.append(best[2])
    P[a:b+1]=Q;m=LineString([(p.x,p.y) for p in P]).simplify(.8);r['l']=m;r['br']=[];NT['lane taken out of a brook']+=1
for r in RD:
    if r['c'] in('lane','alley') and any(b.length>45 for b in(r.get('br') or [])) and r['l'].distance(Point(8598,6834))<60: beside(r,0,0)
    if r['c']=='main' and r['l'].length<150 and r['l'].distance(Point(25280,6912))<4: r['c']='street'
_bk=[r for r in RD if r['c'] in('lane','alley') and r['l'].distance(Point(8591,6834))<6 and r['l'].length>60]
for r in RD:                                             # the side lane now goes square over the brook to the moved lane
    c=list(r['l'].coords)
    if r['c']=='lane' and _bk and r is not _bk[0] and math.dist(c[0],(8596,6804))<6 and math.dist(c[1],(8603,6831))<6:
        i=next(k for k,p in enumerate(c) if p[0]>8605);q=min((_b['l'] for _b in _bk if _b is not r),key=lambda l:l.distance(Point(c[i])));z=q.interpolate(q.project(Point(c[i])));r['l']=LineString([(z.x,z.y)]+c[i:]);r['br']=[u for u in getattr(r['l'].intersection(unary_union([WG[k] for k in WT.query(r['l'],predicate='intersects')]).buffer(1.5)),'geoms',[r['l'].intersection(unary_union([WG[k] for k in WT.query(r['l'],predicate='intersects')]).buffer(1.5))]) if u.length>2];NT['side lane square over the brook']+=1
_d=[r for r in RD if r['c']=='path' and not r['n'] and r['l'].distance(Point(23942,13031))<12 and r['l'].length<60]
if len(_d)>1: RD.remove(max(_d,key=lambda r:r['l'].length));NT['twin footbridge gone']+=1
for r in RD:                                             # the castle gate stands over its road, the road does not walk round it
    if r['n']=='内河路' and r['l'].distance(Point(25501,11614))<3:
        c=list(r['l'].coords);i=next(k for k,p in enumerate(c) if math.dist(p,(25497,11600))<3);j=next(k for k,p in enumerate(c) if math.dist(p,(25479,11630))<3);r['l']=LineString(c[:i]+[(25496,11602),(25494,11611),(25491,11618),(25486,11624)]+c[j:])
        for b in BL:
            if b.get('use')=='城门，天黑关一半' and b['g'].distance(Point(25490,11614))<5: dx,dy=25493-25490,0;b['g']=affinity.translate(b['g'],dx,dy);b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['k']='canopy';NT['castle gate over its road']+=1
def tight_corners(R_):                                           # a road that turns a street corner turns there, and does not cut through the houses on the inside
    for r in R_:
        c=list(r['l'].coords)
        if len(c)<5 or r['c']=='ghost': continue
        C=9 if r['c'] in('hw','main') else 7 if r['c'] in CAR else 4;o=[c[0]];n=0
        for a,b,d in zip(c,c[1:],c[2:]):
            la,lb=math.dist(a,b),math.dist(b,d);t=abs((math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0])+math.pi)%(2*math.pi)-math.pi)
            if t<.45: o.append(b);continue
            if la>2.2*C: o.append((b[0]+(a[0]-b[0])*C/la,b[1]+(a[1]-b[1])*C/la));n+=1
            o.append(b)
            if lb>2.2*C: o.append((b[0]+(d[0]-b[0])*C/lb,b[1]+(d[1]-b[1])*C/lb));n+=1
        o.append(c[-1])
        if n: r['l']=LineString(o);NT['corner kept tight']+=1
tight_corners(RD)
# ---------------------------------------------------------------- nothing stands in the road
BT=STRtree([b['g'] for b in BL]);gone=set();keepk=('arcade','canopy','footbridge')
for r in RD:                                             # a road that ends inside a house stops in front of it
    if r['c'] not in CAR: continue
    for i in BT.query(r['l'],predicate='intersects'):
        b=BL[i]
        if b['k'] in keepk: continue
        for e in(0,-1):
            l=r['l']
            if b['g'].buffer(9).contains(Point(l.coords[e])) and l.length>40:
                x=l.difference(b['g'].buffer(6));x=max(getattr(x,'geoms',[x]),key=lambda u:u.length)
                if x.length>l.length*.6: r['l']=x;NT['road stops before a house']+=1
def mv(b,dx,dy):
    b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['g']=affinity.translate(b['g'],dx,dy)
    if b.get('door'): b['door']=(b['door'][0]+dx,b['door'][1]+dy)
KU=[(r['l'].buffer(r['w']/2-.1,cap_style=2),r) for r in RD if r['c'] in CAR and not r.get('tn')];KT=STRtree([k[0] for k in KU])
def hit(g,skip=()): return [KU[i] for i in KT.query(g,predicate='intersects') if KU[i][0].intersection(g).area>.8]
for i,b in enumerate(BL):
    if b['k'] in keepk: continue
    h=hit(b['g'])
    if sum(k[0].intersection(b['g']).area for k in h)<1.5: continue
    k,r=max(h,key=lambda k:k[0].intersection(b['g']).area);c=b['g'].centroid;q=r['l'].interpolate(r['l'].project(c));t=dirat(r['l'],r['l'].project(c));sg=1 if (c.x-q.x)*-math.sin(t)+(c.y-q.y)*math.cos(t)>=0 else -1;ok=0
    for d in np.arange(1,26,1.):
        for s_ in(sg,-sg):
            dx,dy=-math.sin(t)*d*s_,math.cos(t)*d*s_;g=affinity.translate(b['g'],dx,dy)
            if hit(g.buffer(.6)) or any(j!=i and j not in gone and BL[j]['g'].intersection(g).area>.5 for j in BT.query(g,predicate='intersects')) or not SEA.contains(g) or any(WG[j].intersects(g) for j in WT.query(g)): continue
            ok=1;break
        if ok: break
    if ok:
        for p in W['pois']:
            if b['g'].buffer(1).contains(Point(p['x'],p['y'])): p['x']+=dx;p['y']+=dy
        mv(b,dx,dy);NT['house moved off the road']+=1
    elif not b.get('n') and not b.get('who'): gone.add(i);NT['house taken off the road']+=1
    else: print('still in the road',b['k'],b.get('n'),[round(v) for v in b['g'].centroid.coords[0]],r['c'],r.get('n'))
BL[:]=[b for i,b in enumerate(BL) if i not in gone];BT=STRtree([b['g'] for b in BL])
# ---------------------------------------------------------------- loose ends are tied up
AR[:]=[a for a in AR if a['k']!='turn'];YK=('plaza','parking','asphalt','court','yard','quay','plaza_d','court_d','gravelc','snowlot','schoolyard','sandlot','platform','site','solarfield','grass_p','lawn');YA=[a for a in AR if a['k'] in YK and not a.get('us')];YT=STRtree([a['g'] for a in YA])
dry=lambda s:SEA.contains(s) and not any(WG[i].intersects(s) for i in WT.query(s))
RT=STRtree([r['l'] for r in RD])
def setend(r,e,z,drop=0):
    c=list(r['l'].coords)
    if e==0: c=[z]+c[drop:]
    else: c=c[:len(c)-drop]+[z]
    if len(c)>1 and LineString(c).length>2: r['l']=LineString(c)
for i,r in enumerate(RD):
    if r['c'] in('ghost','trail') : continue
    for e in(0,-1):
        l=r['l'];p=Point(l.coords[e]);c=[]
        for j in RT.query(p.buffer(26)):
            o=RD[j]
            if j==i or o['c'] in('ghost','trail') or RK[o['c']]<RK[r['c']]-2 : continue
            c.append((o['l'].distance(p),j))
        if not c: continue
        d,j=min(c);o=RD[j];z=o['l'].interpolate(o['l'].project(p));z=(z.x,z.y)
        if d<.05: continue
        if any(YA[n]['g'].distance(p)<2 for n in YT.query(p.buffer(2))) and d>o['w']/2+r['w']/2: continue
        if d<o['w']/2+r['w']/2+1.2 or (d<5 and r['c'] in FOOT): setend(r,e,z,0 if d>1.2 or len(l.coords)<4 else 1);NT['end brought to the middle of the road']+=1
        elif r['c'] in CAR and o['c'] in CAR:
            s=LineString([p,z]);q=l.interpolate(8 if e==0 else l.length-8);f=((z[0]-p.x)*(p.x-q.x)+(z[1]-p.y)*(p.y-q.y))/max(.1,d*math.dist((p.x,p.y),(q.x,q.y)))
            if f>-.2 and dry(s) and not BT.query(s.buffer(r['w']/2+.5),predicate='intersects').size: setend(r,e,z);NT['gap closed']+=1
for r in RD:                                             # a road that dies a few steps from a yard goes into it
    if r['c'] not in CAR: continue
    for e in(0,-1):
        l=r['l'];p=Point(l.coords[e])
        if any(RD[j] is not r and RD[j]['l'].distance(p)<1.5 for j in RT.query(p.buffer(2))) or l.length<15: continue
        c=[(YA[n]['g'].distance(p),n) for n in YT.query(p.buffer(14))]
        if not c: continue
        d,n=min(c)
        if not .01<d<14 or YA[n]['g'].area<60: continue
        g=YA[n]['g'];z=g.exterior.interpolate(g.exterior.project(p)) if g.geom_type=='Polygon' else None
        if z is None: continue
        c_=g.representative_point();L_=max(.1,z.distance(c_));z=(z.x+(c_.x-z.x)/L_*1.2,z.y+(c_.y-z.y)/L_*1.2);s=LineString([p,z])
        if dry(s) and not BT.query(s.buffer(r['w']/2),predicate='intersects').size: setend(r,e,z);NT['road led into the yard']+=1
# footpaths: corners become bends, and every one that meets water gets a bridge
def chaik(c,n=2):
    for _ in range(n):
        o=[c[0]]
        for a,b in zip(c,c[1:]): o+=[(a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75)]
        c=o+[c[-1]]
    return c
for r in RD:
    c=list(r['l'].coords)
    if r['c'] in('path','alley','lane','rural') and 3<=len(c)<=9 and not (r.get('br') or r.get('tn') or r.get('ov')):
        n=LineString(chaik(c)).simplify(.05)
        a=[k for k in BT.query(n.buffer(r['w']/2),predicate='intersects')];b=[k for k in BT.query(r['l'].buffer(r['w']/2),predicate='intersects')]
        if len(a)<=len(b): r['l']=n;NT['corners bent']+=1
for r in RD:
    if r['c']=='ghost': continue
    bz=bridged(r)
    for i in WT.query(r['l'],predicate='intersects'):
        x=r['l'].intersection(WG[i]);x=x if bz is None else x.difference(bz)
        for u in getattr(x,'geoms',[x]):
            if u.geom_type!='LineString' or u.length<1.2: continue
            a,b=sorted((r['l'].project(Point(u.coords[0])),r['l'].project(Point(u.coords[-1]))));s=substring(r['l'],max(0,a-2),min(r['l'].length,b+2))
            if s.length>2: 
                if r['c'] in('path','alley') and s.length>2:         # the deck is straight, so the way over it is too
                    q0_,q1_=max(0,a-2),min(r['l'].length,b+2);cc=[tuple(q) for q in r['l'].coords];pj=[r['l'].project(Point(q)) for q in cc];e0_,e1_=r['l'].interpolate(q0_),r['l'].interpolate(q1_)
                    if len(cc)>2 and not r.get('br'): r['l']=LineString([q for q,t_ in zip(cc,pj) if t_<q0_-.3]+[(e0_.x,e0_.y),(e1_.x,e1_.y)]+[q for q,t_ in zip(cc,pj) if t_>q1_+.3]);s=LineString([(e0_.x,e0_.y),(e1_.x,e1_.y)])
                r['br']=list(r.get('br') or [])+[s];r['bt']=(list(r.get('bt') or [])+[0]*9)[:len(r['br'])-1]+[3 if r['c'] in('path','trail','alley') else 0];NT['missing bridge built']+=1
# ---------------------------------------------------------------- houses step back from the street, so that people can walk past: 3 m, more on main streets
WALK=dict(main=3.2,street=3.,lane=1.7);MIN=dict(main=9,street=8,lane=4.2);SH=np.zeros((len(BL),2));ALLR=[r for r in RD if r['c'] in WALK and r['l'].length>14];AT=STRtree([r['l'] for r in ALLR])
for i,b in enumerate(BL):
    if b['k'] in keepk or b['g'].area>4000: continue
    c=b['g'].centroid
    for j in AT.query(b['g'].buffer(9)):
        r=ALLR[j];d=r['l'].distance(b['g']);w=max(r['w'],(9 if r['c']=='main' else 8.6 if r['c']=='street' else 6.6) if r.get('bus') else MIN[r['c']]);need=w/2+WALK[r['c']]+.2-d
        if need<.15 or d<.5: continue
        s=r['l'].project(c);q=r['l'].interpolate(s);bb=b['g'].bounds
        if (s<.5 or s>r['l'].length-.5) and q.distance(c)>d+max(bb[2]-bb[0],bb[3]-bb[1]): continue
        t=dirat(r['l'],s);sg=1 if (c.x-q.x)*-math.sin(t)+(c.y-q.y)*math.cos(t)>=0 else -1;v=np.array((-math.sin(t)*sg,math.cos(t)*sg));h=float(SH[i]@v)
        if h<need: SH[i]+=v*(need-h)
SH*=np.minimum(1,5.6/np.maximum(np.hypot(*SH.T),.01))[:,None];old=[b['g'] for b in BL];BT=STRtree(old)
OB=[r['l'].buffer(r['w']/2+(1.6 if r['c'] in CAR else .3),cap_style=2) for r in RD if r['c'] not in('ghost','trail') and not r.get('tn')]+WG+[r['l'].buffer(4) for r in W['rails'] if not r.get('tn')];OBT=STRtree(OB);act=[i for i in range(len(BL)) if np.hypot(*SH[i])>.1]
G=lambda i:affinity.translate(old[i],*SH[i])
for rnd in range(7):
    bad=0
    for i in act:
        m=np.hypot(*SH[i])
        if m<.05: continue
        g=G(i);x=False
        for j in BT.query(old[i].buffer(m+6)):
            if j==i: continue
            a=G(j)
            if g.intersects(a) and g.intersection(a).area>old[i].intersection(old[j]).area+.35: x=True;break
        if not x:
            for j in OBT.query(g,predicate='intersects'):
                if g.intersection(OB[j]).area>old[i].intersection(OB[j]).area+.3: x=True;break
        if x: SH[i]*=.6 if rnd<5 else 0;bad+=1
    if not bad: break
mvd=[i for i in act if np.hypot(*SH[i])>.1];PT[:]=[tuple(p) for p in PT];PB=STRtree([Point(p[1],p[2]) for p in PT]);PO=STRtree([Point(p['x'],p['y']) for p in W['pois']])
for i in mvd:
    dx,dy=map(float,SH[i]);b=BL[i]
    for j in PO.query(old[i].buffer(.5),predicate='intersects'): W['pois'][j]['x']+=dx;W['pois'][j]['y']+=dy
    for j in PB.query(affinity.translate(old[i],dx,dy).union(old[i]).buffer(.4),predicate='intersects'): p=PT[j];PT[j]=(p[0],p[1]+dx,p[2]+dy,*p[3:])
    mv(b,dx,dy)
print('houses stepped back',len(mvd),'of',len(act),'mean',round(float(np.hypot(*SH[mvd].T).mean()),2) if mvd else 0);BT=STRtree([b['g'] for b in BL])
# ---------------------------------------------------------------- widths
TG=dict(hw=(12,12,15),main=(9,9,11),street=(8,8.6,9),rural=(6.4,7.2,8),lane=(4.2,6.6,7))   # the game's cars are 2.8 m wide with mirrors, its buses 2.9, its street 9        # normal, with buses or lorries, most
FEN=[l['l'] for l in LN if l['k'] in('wall','fence','lowwall','whitewall','stonewall','hedge','adobewall','brickwall')];FT=STRtree(FEN);RL=[r['l'] for r in W['rails']];RLT=STRtree(RL)
def clr(r,side,m=16):                                    # free width on one side, metre by metre
    l=r['l'];o=[];n=max(2,int(l.length/4))
    for q in np.linspace(min(7,l.length*.2),l.length-min(7,l.length*.2),n):
        p=l.interpolate(q);t=dirat(l,q);s=LineString([(p.x,p.y),(p.x-math.sin(t)*side*m,p.y+math.cos(t)*side*m)]);d=m
        for T,G in((BT,None),(WT,WG),(FT,FEN),(RLT,RL)):
            for i in T.query(s,predicate='intersects'):
                g=BL[i]['g'] if G is None else G[i];d=min(d,g.distance(p) if g.geom_type!='LineString' else g.intersection(s).distance(p))
        o.append(d)
    return np.array(o)
WL=[];narrow=[]
for r in RD:
    if r['c'] not in TG: continue
    a,b=clr(r,1),clr(r,-1);r['_c']=(a,b);hv=r['bus'] or r['trk'];lo,hi,mx=TG[r['c']];w0=r['w'];t=hi if hv else lo;room=2*min(np.percentile(a,6),np.percentile(b,6))-.7
    if r['c']=='lane' and not hv and w0<3 : r['c']='alley';NT['narrow lane is for walking']+=1;continue
    w=w0 if w0>=t else max(w0,min(t,room));r['w']=round(float(min(w,max(w0,mx))),1)
    if r['w']>w0+.05: NT['road widened']+=1;WL.append((r,w0))
    if hv and r['w']<4.4: narrow.append((round(r['w'],1),r['c'],r.get('n'),[round(v) for v in r['l'].interpolate(.5,normalized=True).coords[0]]))
print('bus or lorry on less than 4.4 m',len(narrow),narrow[:12])
# ways for people: 3 to 4 m
for r in RD:
    t=dict(path=3,alley=3,steps=3,ped=5,trail=3).get(r['c'])
    if not t or r['w']>=t: continue
    if r['c']=='trail': r['w']=3.;NT['footway widened']+=1;continue
    a,b=clr(r,1,6),clr(r,-1,6);w=min(t,2*min(np.percentile(a,10),np.percentile(b,10))-.2);r['w']=round(float(max(r['w'],w)),1);NT['footway widened' if r['w']>=2.95 else 'footway has no room for 3 m']+=1
# a street whose houses cannot move gets one lane for cars, so that people still have room
for r in RD:
    if r['c']=='street' and not r.get('bus') and not r.get('trk') and '_c' in r and r['w']<=8.1:
        c=float(min(np.percentile(clr(r,1),12),np.percentile(clr(r,-1),12)))
        if 4<c<r['w']/2+1.7: x=2*(c-1.7);r['w']=round(max(6.2,x) if x>=6 else max(4.2,min(x,5)),1);r['ow']=int(r['w']<6);NT['one way street' if r['ow'] else 'street a little narrower']+=1
# bends a bus cannot take: ease the corner
def rad(l):
    m=9;s=np.arange(0,l.length+.1,3);P=np.array([l.interpolate(x).coords[0] for x in s]);k=3
    if len(P)<2*k+1: return np.full(len(P),1e9),s
    a,b,c=P[:-2*k],P[k:-k],P[2*k:];A=np.abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))/2;L=np.hypot(*(b-a).T)*np.hypot(*(c-b).T)*np.hypot(*(c-a).T);R=np.full(len(P),1e9);R[k:-k]=L/np.maximum(4*A,1e-6);return R,s
tight=0;eased=0
for r in RD:
    if r['c'] not in TG or not (r.get('bus') or r.get('trk')): continue
    R,s=rad(r['l'])
    if R.min()<11 and r['l'].length>24 and not r.get('br') and not r.get('tn') and not r.get('ov'):
        tight+=1;n=max(8,int(r['l'].length/2));P=np.array([r['l'].interpolate(i/n,normalized=True).coords[0] for i in range(n+1)])
        for wd in(5,8,12):
            Q=P.copy()
            for i in range(1,n): h=min(wd,i,n-i);Q[i]=P[i-h:i+h+1].mean(0)
            l=LineString(Q)
            if BT.query(l.buffer(r['w']/2),predicate='intersects').size>BT.query(r['l'].buffer(r['w']/2),predicate='intersects').size: break
            r['l']=l
            if rad(l)[0].min()>=11: eased+=1;break
        # side ways follow the new line
        for j in RT.query(LineString(P).buffer(3)):
            o=RD[j]
            for e in(0,-1):
                p=Point(o['l'].coords[e])
                if o is not r and LineString(P).distance(p)<.4 and r['l'].distance(p)>.2 and min(p.distance(Point(P[0])),p.distance(Point(P[-1])))>1: z=r['l'].interpolate(r['l'].project(p));setend(o,e,(z.x,z.y))
print('bends too tight for a bus',tight,'eased',eased)
# places to pass on single-track country roads
RT=STRtree([r['l'] for r in RD])
for r in RD:
    if r['c']=='rural' and r['w']<5.6 and r['l'].length>260:
        l=r['l'];bz=bridged(r)
        for q in np.arange(130,l.length-100,230):
            s=substring(l,q-9,q+9);t=dirat(l,q);sd=1 if int(q)%2 else -1;g=LineString([(x-math.sin(t)*sd*1.5,y+math.cos(t)*sd*1.5) for x,y in s.coords]).buffer(r['w']/2,cap_style=2)
            if BT.query(g.buffer(1),predicate='intersects').size or WT.query(g.buffer(1),predicate='intersects').size or RLT.query(g.buffer(4),predicate='intersects').size or not SEA.contains(g) or(bz is not None and bz.intersects(g)) or sum(1 for j in RT.query(g,predicate='intersects') if RD[j] is not r and RD[j]['c']!='trail'): continue
            r.setdefault('bay',[]).append(g);NT['passing place']+=1
_rg('joins')
# ---------------------------------------------------------------- one joined surface for all roads, and the pavements round it (surf.py)
import shapely
from shapely.geometry import MultiLineString
K=[r['l'].buffer(r['w']/2,cap_style=1) for r in RD if r['c'] in CAR and not r.get('tn')];KT=STRtree(K);hous=[b['g'] for b in BL if b['k'] not in keepk]
for r in RD: r.pop('_c',None)
import os,time
def _ck(name):                                           # a stage that fails can be tried again from here: mend the program, then touch ck.go
    import sys
    while True:
        sys.stdout.flush();pid=os.fork()
        if pid==0: return
        _,st=os.waitpid(pid,0)
        if st==0: os._exit(0)
        open('/tmp/h/ck.fail','w').write(name)
        while not os.path.exists('/tmp/h/ck.go'): time.sleep(1)
        os.remove('/tmp/h/ck.go');os.path.exists('/tmp/h/ck.fail') and os.remove('/tmp/h/ck.fail')
_ck('hubs')
exec(open('/tmp/h/hubs.py').read())
_rg(315)
exec(open('/tmp/h/parkpath.py').read())
exec(open('/tmp/h/elbow.py').read())
tight_corners(RD)
exec(open('/tmp/h/straighten.py').read())
_rg(319)
exec(open('/tmp/h/movers.py').read(),dict(globals()))
_ck('farmyards')
exec(open('/tmp/h/farmyards.py').read(),dict(globals()))
exec(open('/tmp/h/backyards.py').read(),dict(globals()))
exec(open('/tmp/h/trailjoin.py').read())
_lg=dict(globals());exec(open('/tmp/h/linkup.py').read(),_lg);exec(open('/tmp/h/deadend.py').read(),_lg)
_ck('fieldways')
_lh=dict(globals());exec(open('/tmp/h/fieldways.py').read(),_lh);exec(open('/tmp/h/sitefix11.py').read(),_lh);exec(open('/tmp/h/sitevary.py').read(),_lh);exec(open('/tmp/h/sitefix12.py').read(),_lh);exec(open('/tmp/h/sitefix13.py').read(),_lh);exec(open('/tmp/h/sitefix14.py').read(),_lh);exec(open('/tmp/h/sitefix15.py').read(),_lh);exec(open('/tmp/h/sitefix16.py').read(),_lh);exec(open('/tmp/h/sitefix17.py').read(),_lh)
_rg(325)
_ck('stationyard')
exec(open('/tmp/h/stationyard.py').read(),dict(globals()))
_rg(327)
_ht0=STRtree([b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')])
exec(open('/tmp/h/alongside.py').read())
exec(open('/tmp/h/waterways.py').read())
exec(open('/tmp/h/square.py').read())
exec(open('/tmp/h/pathtidy.py').read(),dict(globals()));exec(open('/tmp/h/doubles.py').read(),dict(globals()));exec(open('/tmp/h/netjoin.py').read(),dict(globals()))
_ck('surf')
_rg('ends')
for _z in W['rbt']:                                        # nobody walks to the middle of a ring
    _c=Point(_z['x'],_z['y']);RD[:]=[r for r in RD if not(r['c'] in('path','ped','alley','trail','steps') and r['l'].distance(_c)<_z['半径']-6)]
exec(open('/tmp/h/surf.py').read())
_ck('clearhouse')
exec(open('/tmp/h/clearhouse.py').read())
pickle.dump({k:globals()[k] for k in('W','UP','WP','WKU','LOTS','XREC') if k in globals()},open('/tmp/h/park_in.pkl','wb'))
exec(open('/tmp/h/parks.py').read())
for g in shard(WKU,420,0): AR.append(dict(k='walk',g=g.simplify(.03),pri=3.4))
# ---------------------------------------------------------------- zebras, lights, foot bridges (crossings.py)
_ck('crossings')
exec(open('/tmp/h/crossings.py').read())
exec(open('/tmp/h/yards.py').read())
WK=[a['g'] for a in AR if a['k']=='walk'];KTT=STRtree(WK) if WK else None;o=[]                 # fences stop at the pavement
for l in LN:
    if l['k'] in('wall','fence','lowwall','whitewall','stonewall','hedge','adobewall','brickwall') and KTT is not None:
        q=[WK[i] for i in KTT.query(l['l'],predicate='intersects')]+[K[i] for i in KT.query(l['l'],predicate='intersects')]
        if q:
            x=l['l'].difference(unary_union(q));NT['fence cut back']+=1
            for u in getattr(x,'geoms',[x]):
                if u.geom_type=='LineString' and u.length>.8: o.append({**l,'l':u})
            continue
    o.append(l)
LN[:]=o
# ---------------------------------------------------------------- things that now stand in the roadway step onto the pavement
KU=[(r['l'].buffer(r['w']/2,cap_style=2),r) for r,_ in WL];TR={'round','palm','pine','sakura','redmaple','bamboo','jpine','ginkgo','cypress','shrub','birch','olive','cloudtree','blooms','flowerbed'};OK={'zebra','arrow','bay','baya','xing','barrier','bus','van','car','car2','lorry','tramcar','board'}|CROSSN
if KU:
    T=STRtree([k[0] for k in KU]);o=[]
    for p in PT:
        q=[KU[i][1] for i in T.query(Point(p[1],p[2]),predicate='intersects')] if p[0] not in OK else []
        if not q: o.append(p);continue
        r=q[0];s=r['l'].project(Point(p[1],p[2]));c=r['l'].interpolate(s);d=math.dist((c.x,c.y),p[1:3]);w0=next(w for a,w in WL if a is r)
        if d<w0/2-.2: o.append(p);continue
        if p[0] in TR: NT['tree out of the way']+=1;continue
        f=(r['w']/2+.7)/max(d,.1);o.append((p[0],c.x+(p[1]-c.x)*f,c.y+(p[2]-c.y)*f,*p[3:]));NT['lamp or bench moved']+=1
    PT[:]=o
json.dump(dict(标准={k:dict(平常=v[0],有巴士或货车=v[1]) for k,v in TG.items()},窄=narrow),open('/tmp/h/widths.json','w'),ensure_ascii=False)
exec(open('/tmp/h/drains.py').read())
_ue=STRtree([l for l in ED]);_n0=len(PT);PT[:]=[p for p in PT if p[0]!='grate' or any(ED[i].distance(Point(p[1],p[2]))<.8 for i in _ue.query(Point(p[1],p[2]).buffer(.8)))];NT['grate away from the kerb left out']=_n0-len(PT)
for i,p in enumerate(PT):                                # every grate lies along the kerb it drains
    if p[0]!='grate': continue
    q=Point(p[1],p[2]);l=min((ED[j] for j in _ue.query(q.buffer(.8))),key=lambda l:l.distance(q));s=l.project(q);e=l.interpolate(s);a=dirat(l,s);n=(-math.sin(a),math.cos(a));g=[(e.x+n[0]*.3*k,e.y+n[1]*.3*k) for k in(1,-1)];g=[z for z in g if len(UT.query(Point(z),predicate='intersects'))]
    if g: z=min(g,key=lambda z:math.dist(z,(p[1],p[2])));PT[i]=('grate',*z,a,*p[4:])
exec(open('/tmp/h/signs.py').read())
PT[:]=[p for p in PT if p[0]!='zebra' or len(UT.query(Point(p[1],p[2]),predicate='intersects'))]
# what still stands on a carriageway steps back over the kerb
_OK=OK|{'arrow','bayg','bayh','giveway','boom','signal','car_r','car_g','car_y','car_w','car_v','cartrans','stairs','lift','subway','cctv','person'}|{'neon_'+c for c in 'abcde'}|{'neonw_'+c for c in 'abcde'};o=[]
for p in PT:
    q=Point(p[1],p[2])
    if p[0] in _OK or not len(UT.query(q,predicate='intersects')): o.append(p);continue
    d=min((ED[i].distance(q),i) for i in _ue.query(q.buffer(9))) if len(_ue.query(q.buffer(9))) else None
    if d is None or d[0]>5: 
        if p[0] in TR or p[0]=='lamp': NT['tree out of the way']+=1
        else: o.append(p)
        continue
    if d[0]<.35 and p[0]=='grate': o.append(p);continue
    if p[0]=='grate': o.append(p);continue
    if p[0] in TR and d[0]>.8: NT['tree out of the way']+=1;continue
    e=ED[d[1]].interpolate(ED[d[1]].project(q));w=1.5 if p[0].startswith('bs_') else .8;f=(d[0]+w)/max(d[0],.05);z=(q.x+(e.x-q.x)*f,q.y+(e.y-q.y)*f)
    if len(_ht.query(Point(z).buffer(.3),predicate='intersects')): NT['no room beside the road, left out']+=1;continue
    o.append((p[0],*z,*p[3:]));NT['stepped back over the kerb']+=1
PT[:]=o;_wl=list(getattr(WKU,'geoms',[WKU]));_wq=STRtree(_wl)
for i,p in enumerate(PT):                                # nobody waits for a bus in the middle of a crossing
    q=Point(p[1],p[2])
    if p[0].startswith('bs_') and len(UT.query(q,predicate='intersects')):
        j=_wq.query_nearest(q,max_distance=30)
        if len(j):
            z=shapely.shortest_line(q,_wl[int(j[0])]);d=max(z.length,.01);e=z.coords[-1];PT[i]=(p[0],e[0]+(e[0]-q.x)/d*.8,e[1]+(e[1]-q.y)/d*.8,*p[3:]);NT['bus stop put on the pavement']+=1
_ck('streetkit')
exec(open('/tmp/h/streetkit.py').read(),dict(globals()))
W.pop('surfU',None);pickle.dump(W,open('/tmp/h/world.pkl','wb'));print('joints',dict(NT));print('widths',{c:collections.Counter(r['w'] for r in RD if r['c']==c).most_common(6) for c in TG})

exec(open('/tmp/h/ships.py').read())
_rfq=STRtree([b['g'] for b in BL if b['k'] not in keepk]);_n0=len(PT);PT[:]=[p for p in PT if p[0] not in TR or not len(_rfq.query(Point(p[1],p[2]).buffer(.6),predicate='intersects'))];NT['tree on a roof gone']=_n0-len(PT)
exec(open('/tmp/h/seam.py').read())
