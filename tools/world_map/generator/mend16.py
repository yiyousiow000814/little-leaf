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
snow={'雪','云'};big=STRtree([g for g in WQ if g.area>60 and g.area/max(1,g.length)>1.6])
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
exec(open('/tmp/h/matline.py').read())
print('mend16',dict(C));pickle.dump(W,open(P_,'wb'))
