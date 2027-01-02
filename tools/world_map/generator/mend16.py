# gardens laid on ploughed land by mistake, islands without a zebra, boards on every track of a crossing. exec'd at the end of mend15.py's stage
import pickle,math,collections,sys
from shapely.geometry import *;from shapely import STRtree;from shapely.ops import unary_union
P_=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(P_,'rb'));AR,PT,LN,RD=W['areas'],W['pts'],W['lines'],W['roads'];C=collections.Counter()
F=[a['g'].buffer(0) for a in AR if a['k']=='farm'];FT=STRtree(F);PK=[a for a in AR if a['k']=='pkwalk'];PKT=STRtree([a['g'] for a in PK]);gone=[]
gone=[a['g'].buffer(0) for a in AR if a['k']=='green' and a['g'].area>150 and len(FT.query(a['g'].representative_point(),predicate='within'))]      # 'green' inside a farm is a field of leaf vegetables, no lawn: no ring walk, benches or beds in it
GT=STRtree(gone) if gone else None
for a in PK:
    g=a['g'].buffer(0);w=sum(g.intersection(F[int(i)]).area for i in FT.query(g,predicate='intersects'))/max(g.area,1)
    if w>.5: a['_x']=1;C['ring walks taken off ploughed land']+=1
if gone:                                                 # benches and beds of those gardens
    k0=len(PT);PT[:]=[p for p in PT if not(p[0] in('bench','flowerbed','pottedtree','lamp','bin','swing','slide','seesaw','picnic','parkbed','roundbed') and len(GT.query(Point(p[1],p[2]),predicate='intersects')))];C['things of theirs']+=k0-len(PT)
AR[:]=[a for a in AR if not a.pop('_x',0)]
Z=STRtree([Point(p[1],p[2]) for p in PT if p[0].startswith('zeb')]);k0=len(PT);PT[:]=[p for p in PT if not(p[0]=='refuge' and not len(Z.query(Point(p[1],p[2]),predicate='dwithin',distance=9)))];C['islands without a zebra']+=k0-len(PT)
k0=len(PT);PT[:]=[p for p in PT if not(p[0]=='tactile' and not len(Z.query(Point(p[1],p[2]),predicate='dwithin',distance=13)))];C['tactile paving without a zebra']+=k0-len(PT)
# ---- both ends of a footbridge stand on a way
S=W['surf'];HARD=S['w']+[g for v in S['m'].values() for g in v]+[a['g'] for a in AR if a['k'] in('court','court_d','plaza','yard','parking','walk','pkwalk','gravelc','schoolyard','platform','deck','asphalt','slab')]+[r['l'].buffer(r['w']/2) for r in RD if r['c'] in('path','trail','steps','alley','ped','track')]
HT=STRtree(HARD);BL=W['blds'];BT=STRtree([b['g'] for b in BL]);tp=next(r for r in RD if r['c']=='path' and not r.get('br'));from shapely.ops import nearest_points
for b in BL:
    if b.get('k')!='footbridge': continue
    q=list(b['g'].minimum_rotated_rectangle.exterior.coords);e=sorted(((math.dist(q[i],q[i+1]),((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)) for i in range(4)),key=lambda t:t[0])[:2]
    for _,p in e:
        P=Point(p)
        if len(HT.query(P,predicate='dwithin',distance=2.4)): continue
        c=[HARD[int(i)] for i in HT.query(P,predicate='dwithin',distance=60)]
        for g in sorted(c,key=lambda g:g.distance(P))[:12]:
            z=nearest_points(g,P)[0];d=math.dist((z.x,z.y),p) or 1;L=LineString([p,(z.x+(z.x-p[0])/d*.8,z.y+(z.y-p[1])/d*.8)])
            if any(BL[int(i)] is not b for i in BT.query(L.buffer(1.2),predicate='intersects')): continue
            RD.append(dict(tp,l=L,w=2.4,n=None,br=[],tn=[]));C['ways to a footbridge']+=1;break
        else: C['footbridge end without a way']+=1
# ---- a hedge never runs through a house or across the yard of a farm
Yd=[a['g'].buffer(-1.2) for a in AR if a['k']=='yard' and 300<a['g'].area<9000 and len(FT.query(a['g'],predicate='dwithin',distance=2))];YT=STRtree(Yd)
for l in [l for l in LN if l['k']=='hedge']:
    g=l['l'];q=[BL[int(i)]['g'].buffer(1.1) for i in BT.query(g,predicate='intersects') if g.intersection(BL[int(i)]['g'].buffer(-.4)).length>1]+[Yd[int(i)] for i in YT.query(g,predicate='intersects') if g.length>30 and g.intersection(Yd[int(i)]).length>6]
    if not q: continue
    d=g.difference(unary_union(q));LN.remove(l);C['hedges cut back at a yard']+=1;LN.extend(dict(l,l=u) for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>3)
# ---- a line on the sea that joins another one touches it
SL=[l for l in LN if l['k'] in('ferry','cargo')]
for l in SL:
    c=list(l['l'].coords)
    for e in(0,-1):
        p=Point(c[e]);b=min(((o['l'].distance(p),k) for k,o in enumerate(SL) if o is not l),default=(99,0))
        if .3<b[0]<30: q=SL[b[1]]['l'];z=q.interpolate(q.project(p));c=[(z.x,z.y)]+c if e==0 else c+[(z.x,z.y)];C['sea lines joined']+=1
    l['l']=LineString(c)
# ---- where a stream begins one sees the spring: a ring of stones with ferns and reeds round a small basin
WQ=[a['g'] for a in AR if a['k'] in('water','moat') and a['g'].area>12];WT=STRtree(WQ);BR=[l['l'] for l in LN if l['k'] in('brook','canal','drain','ditch')];BRT=STRtree(BR);HB=STRtree([b['g'] for b in BL]);h=lambda a,b:(math.sin(a*127.1+b*311.7)*43758.5453)%1
snow={'雪','云'};big=STRtree([a['g'] for a in AR if a['k'] in('water','moat') and not a.get('brook') and a['g'].area>60 and a['g'].area/max(1,a['g'].length)>1.6])
for l in [l for l in LN if l['k']=='brook']:
    L=l['l'];p=Point(L.coords[0])
    if L.length<60 or BRT.query(p,predicate='dwithin',distance=5).size>1 or any(g.distance(p)<4 for g in [big.geometries[int(j)] for j in big.query(p,predicate='dwithin',distance=4)]) or len(HB.query(p,predicate='dwithin',distance=5)) or len(HT.query(p,predicate='dwithin',distance=5)): continue
    x,y=p.x,p.y;q=L.interpolate(6);th=math.atan2(q.y-y,q.x-x);n=5+int(h(x,y)*4);s0=1.7+h(y,x)*1.1
    AR.append(dict(k='water',g=Polygon([(x+math.cos(u*.3927)*s0*(1+.22*h(u,x)),y+math.sin(u*.3927)*s0*(.82+.25*h(u,y))) for u in range(16)])))
    for j in range(n):
        u=th+.75+(5.0/n)*(j+.35*h(j,x));d=s0+.7+.5*h(j,y);PT.append(('rock',x+math.cos(u)*d,y+math.sin(u)*d,u*2,.45+.55*h(j+3,x)))
    for j in range(3):
        u=th+1.5+1.7*j+h(j,y)*.6;PT.append(('reed',x+math.cos(u)*(s0+1.9),y+math.sin(u)*(s0+1.9),u,.8+.4*h(j,x)))
    C['springs']+=1
# ---- a field reaches the verge of a roundabout, without a bite left over from an older plan
import json as _js
_CR=('wheat','fallow','bean','veg','vine','flower','olive','lav','farm');_rg=[Point(q['x'],q['y']).buffer(q['半径']+46) for q in _js.load(open('/tmp/h/roundabouts.json'))];_RT=STRtree([r['l'].buffer(r['w']/2+3.4) for r in RD if r['c']!='ghost']);_FA=[a for a in AR if a['k'] in _CR or str(a['k']).startswith('fr_')]
for z in _rg:
    for a in _FA:
        if a['k']=='farm' or not a['g'].intersects(z): continue
        n=a['g'].buffer(14,join_style=2).buffer(-14,join_style=2).intersection(z)
        n=n.difference(unary_union([_RT.geometries[int(i)] for i in _RT.query(n)]+[o['g'].buffer(1.2) for o in _FA if o is not a and o['k']!='farm' and o['g'].intersects(n)]+[b['g'].buffer(4) for b in BL if b['g'].distance(n)<4]))
        g=max(getattr(a['g'].union(n).buffer(.05),'geoms',[a['g'].union(n).buffer(.05)]),key=lambda u:u.area)
        if g.area>a['g'].area+15: C['bites out of a field filled']+=1;print('  bite',a['k'],round(g.area-a['g'].area),[round(v) for v in g.centroid.coords[0]]);a['g']=g
# ---- the slope that leads up to a bridge ends at a roundabout, it does not run on through the middle of it
for q in _js.load(open('/tmp/h/roundabouts.json')):
    z=Point(q['x'],q['y']).buffer(q['半径']+3)
    for r in RD:
        if r.get('oa') and r['l'].distance(z)<60:
            o=[]
            for l in r['oa']:
                if l.intersects(z):
                    d=l.difference(z);v=[u for u in getattr(d,'geoms',[d]) if u.length>6];v=[min(v,key=lambda u:min([u.distance(b) for b in r.get('ov') or []] or [0]))] if v else [];C['slopes ended at a ring']+=1;o+=v
                else: o.append(l)
            r['oa']=o
# ---- a level crossing: boards on every track of it, the bank opens for the road, and no boards where no road is
_CR=[r for r in RD if r['c']!='ghost'];_CT=STRtree([r['l'] for r in _CR]);_RR=W['rails'];_RL=STRtree([r['l'] for r in _RR]);_XP=[p for p in PT if p[0]=='xing'];_open=[]
for p in _XP:
    P=Point(p[1],p[2]);i=_CT.query(P,predicate='dwithin',distance=6)
    if not len(i): PT[:]=[q for q in PT if not(q[0] in('xing','barrier') and math.dist(q[1:3],p[1:3])<3)];C['boards without a road gone']+=1;continue
    r=min((_CR[int(j)] for j in i),key=lambda r:r['l'].distance(P));sc=p[4] if len(p)>4 else 1;s_=r['l'].project(P);u,v=r['l'].interpolate(max(0,s_-3)),r['l'].interpolate(min(r['l'].length,s_+3));t=math.atan2(v.y-u.y,v.x-u.x);seg=r['l'].intersection(P.buffer(12));far=0
    for j in _RL.query(seg,predicate='intersects'):
        x=seg.intersection(_RR[int(j)]['l'])
        for q in getattr(x,'geoms',[x]):
            if q.is_empty or q.geom_type!='Point' or any(o[0]=='xing' and math.dist((q.x,q.y),o[1:3])<2.6 for o in PT): continue
            L=_RR[int(j)]['l'];k=L.project(q);a_,b_=L.interpolate(max(0,k-3)),L.interpolate(min(L.length,k+3));PT.append(('xing',q.x,q.y,math.atan2(b_.y-a_.y,b_.x-a_.x),sc));C['boards on the second track']+=1
            for n_,o in enumerate(PT):
                if o[0]=='barrier' and math.dist(o[1:3],p[1:3])<3: PT[n_]=('barrier',(q.x+p[1])/2,(q.y+p[2])/2,*o[3:4],max(1.,o[4] if len(o)>4 else 1)*(1+math.dist((q.x,q.y),p[1:3])/7))
    _open.append(r['l'].intersection(P.buffer(16)).buffer(r['w']/2+3.2,cap_style=2))
if _open:
    _OT=STRtree(_open)
    for r in _RR:
        for key in('bk','cu'):
            if not r.get(key): continue
            o=[]
            for b in r[key]:
                q=[_open[int(i)] for i in _OT.query(b,predicate='intersects')]
                if not q: o.append(b);continue
                d=b.difference(unary_union(q));o+=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>8];C['bank opened at a crossing']+=1
            r[key]=o
# ---- a way over water always has its bridge, also where two ways were made one and the bridge lay on the other
_WA=[u for g in pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for u in getattr(g,'geoms',[g]) if u.area>1]+[a['g'].buffer(0) for a in AR if a['k'] in('water','canalw','moat') and a['g'].area>25];_WT=STRtree(_WA);_DK=[a['g'].buffer(.6) for a in AR if a['k'] in('deck','boardwalk','quay','pier','platform','court','plaza','slab','mole','bund','dam')];_DKK=[a['k'] for a in AR if a['k'] in('deck','boardwalk','quay','pier','platform','court','plaza','slab','mole','bund','dam')];_DT=STRtree(_DK);_bl=[];_TB=[]
from shapely.ops import substring as _sb
for r in RD:
    if r['c'] in('ghost','steps9') or r['l'].length<3: continue
    i=_WT.query(r['l'],predicate='intersects')
    if not len(i): continue
    w=unary_union([_WA[int(u)] for u in i]).intersection(r['l'].buffer(3));x=r['l'].intersection(w)
    have=[b.buffer(1.2) for b in(r.get('br') or [])+(r.get('tn') or [])]+[_DK[int(u)] if _DKK[int(u)] not in('deck','boardwalk') else _DK[int(u)].buffer(-r['w']/2-1.4) for u in _DT.query(r['l'],predicate='intersects')]
    if have: x=x.difference(unary_union(have))
    for u in getattr(x,'geoms',[x]):
        if u.geom_type!='LineString' or u.length<1.6: continue
        a_,b_=sorted((r['l'].project(Point(u.coords[0])),r['l'].project(Point(u.coords[-1]))));m=1.6 if r['c'] in('path','trail','alley') else 3.
        if b_-a_>u.length+6: continue
        if u.length>8 and max(min(_WA[int(j)].boundary.distance(u.interpolate(t,normalized=True)) for j in i if _WA[int(j)].distance(u)<.1) for t in(.25,.5,.75))<r['w']/2+(1.5 if r['w']<4 else 7):     # it only runs along the edge: the water gives way, no bridge
            v=r['l'].buffer(r['w']/2+1.6)
            for a in AR:
                if a['k'] in('water','canalw','moat') and a['g'].intersects(u): a['g']=a['g'].buffer(0).difference(v);C['banks beside a road']+=1
            continue
        b=_sb(r['l'],max(0,a_-m),min(r['l'].length,b_+m));r['br']=[q for q in(r.get('br') or []) if q.distance(b)>.3]+[unary_union([q for q in(r.get('br') or []) if q.distance(b)<=.3]+[b]) if 0 else b]+[q for q in(r.get('br') or []) if q.distance(b)<=.3];C['bridges given back']+=1;_bl.append((r['c'],round(b.centroid.x),round(b.centroid.y),round(u.length,1)))
        if r['c']=='trail' and u.length>5: _TB.append(dict(tp,l=b,w=max(2.,r['w']),n=None,br=[b],tn=[]))
RD+=_TB
print('bridges given back',_bl[:70])
# ---- a scrap of brook that no other water reaches, not even below a road, is no brook
_wa=[(a['g'],a) for a in AR if a['k'] in('water','canalw','moat','oasis','pond')]+[(u,None) for g in pickle.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for u in getattr(g,'geoms',[g])]+[(l['l'],None) for l in LN if l['k'] in('brook','canal','stream','ditch','rill')]
_T9=STRtree([w[0] for w in _wa]);_i,_j=_T9.query([w[0] for w in _wa],predicate='dwithin',distance=16);import scipy.sparse as _sp;from scipy.sparse.csgraph import connected_components as _cc
import numpy as _np9;_n9,_c9=_cc(_sp.coo_matrix((_np9.ones(len(_i)),(_i,_j)),shape=(len(_wa),)*2));_ar=collections.Counter()
for q,(g,a) in zip(_c9,_wa): _ar[q]+=1e9 if a is None or not(a.get('brook') or a.get('canal')) else g.area
_go={id(a) for q,(g,a) in zip(_c9,_wa) if a is not None and _ar[q]<430};print('scraps of brook',[(round(a['g'].centroid.x),round(a['g'].centroid.y),round(a['g'].area)) for a in AR if id(a) in _go]);AR[:]=[a for a in AR if id(a) not in _go];C['scraps of brook']=len(_go)
# ---- two paths that stop short: at the eastern stairs of 星川 station, and before the head of the breakwater
r=next((r for r in RD if r['n']=='中央站东口小路'),None)
if r and Point(25801,10378).distance(r['l'])>3:
    c=list(r['l'].coords);c=c[::-1] if math.dist(c[0],(25829,10379))>math.dist(c[-1],(25829,10379)) else c
    r['l']=LineString([(25801,10378),(25812,10379),(25821,10383)]+[p for p in c if math.dist(p,c[0])>14]);C['path to the station stairs']+=1
r=next((r for r in RD if r['n']=='防波堤小径'),None)
if r and Point(11134,10117).distance(r['l'])>3:
    c=list(r['l'].coords);c=c[::-1] if math.dist(c[0],(11112,10111))<math.dist(c[-1],(11112,10111)) else c
    r['l']=LineString(c+[(11124,10111),(11134,10117)]);AR.append(dict(k='gravelc',g=Point(11127,10112).buffer(4.5),a=0));C['path to the breakwater']+=1
# ---- a landing stage at a sea bridge keeps out of the way of the ships: it moves two piers along
_SW=STRtree([l['l'] for l in LN if l['k'] in('ferry','cargo')]);_dm=[]
for n_,p in enumerate(PT):
    if p[0]!='landstage': continue
    P=Point(p[1],p[2]);b=min((b for r in W['rails'] for b in(r.get('br') or [])),key=lambda b:b.distance(P))
    if b.distance(P)>30: continue
    x=[q for i in _SW.query(b.buffer(4),predicate='intersects') for q in[b.intersection(_SW.geometries[int(i)])] if not q.is_empty]
    if not x or min(q.distance(P) for q in x)>42: continue
    s0=b.project(P);f=lambda s:(b.interpolate(s),math.atan2(b.interpolate(min(b.length,s+4)).y-b.interpolate(max(0,s-4)).y,b.interpolate(min(b.length,s+4)).x-b.interpolate(max(0,s-4)).x))
    for d in(66.6,-66.6,99.9,-99.9,133.2,-133.2):
        if not 20<s0+d<b.length-20: continue
        q0,t0=f(s0);q1,t1=f(s0+d);w=t1-t0;dx,dy=p[1]-q0.x,p[2]-q0.y;Q=(q1.x+dx*math.cos(w)-dy*math.sin(w),q1.y+dx*math.sin(w)+dy*math.cos(w))
        if min(q.distance(Point(Q)) for q in x)<42 or any(o[0]=='landstage' and o is not p and math.dist(o[1:3],Q)<40 for o in PT): continue
        PT[n_]=('landstage',*Q,p[3]+w,*p[4:]);C['landing stages out of the ship lane']+=1;break
# ---- a fishing village needs a few drying grounds by its yard, not a field of equal squares
_P=Point(4200,11545);_Y=sorted([a for a in AR if a['k']=='yard' and a['g'].within(box(4080,11405,4275,11630)) and 600<a['g'].area<2600],key=lambda a:a['g'].distance(_P))
if len(_Y)>6:
    _go={id(a) for a in _Y[4:]};_z=unary_union([a['g'].buffer(3) for a in _Y[4:]]).difference(unary_union([a['g'].buffer(3) for a in _Y[:4]]));AR[:]=[a for a in AR if id(a) not in _go];C['drying grounds given back']=len(_go)
    LN[:]=[l for l in LN if not(l['k'] in('fence','hedge','rope','net','clothes','wall') and l['l'].within(_z))]
# ---- water that lies hidden under a paved square is not there
_pz=STRtree([a['g'] for a in AR if a['k']=='plaza']);_n=len(AR);AR[:]=[a for a in AR if not(a['k']=='water' and len(_pz.query(a['g'],predicate='covered_by')))];C['water under a square']=_n-len(AR)
exec(open('/tmp/h/matline.py').read())
exec(open('/tmp/h/mend17.py').read())
print('mend16',dict(C));pickle.dump(W,open(P_,'wb'))
