# list of version b59f: single places
import json
from shapely.geometry import MultiPoint
from shapely.ops import substring
_Q44=_c28.Counter()
def _mat44(x,y):
    return min((g.distance(Point(x,y)),m) for m,v in S['m'].items() for g in v)[1]
def _paint44(Z,m,at=None):                                    # everything paved inside Z takes surface m
    near=[]
    for k in S['m']:
        if k==m: continue
        n=[]
        for g in S['m'][k]:
            if g.intersects(Z): near.append(g.intersection(Z));n+=_pg(g.difference(Z),.3)
            else: n.append(g)
        S['m'][k][:]=n
    if near:
        A=unary_union([q.buffer(.03) for q in near]);t=[g for g in S['m'][m] if g.distance(A)<.1];ids={id(g) for g in t}
        S['m'][m][:]=[g for g in S['m'][m] if id(g) not in ids]+_pg(unary_union([g.buffer(.03) for g in t]+[A]).buffer(-.03),.2)
    if at is not None: S.setdefault('jz',[]).append((at[0],at[1],Z))
    _Q44['painted']+=1
def _road44(n,x,y): return min((r for r in RD if r.get('n')==n),key=lambda r:r['l'].distance(Point(x,y)))
def _surf44():
    _paint44(box(24815.5,7110.65,24826.5,7116.5),_mat44(24821,7118))
    w=lambda x,y,s,P:Polygon([(x+px/380*s-s/2,y+py/380*s-s/2) for px,py in P])
    _paint44(w(11363,8396,60,[(108,152),(123,127),(202,172),(186,200)]),_mat44(11372,8407))
    _paint44(w(12327,6810,60,[(104,234),(120,206),(148,221),(170,239),(158,250),(125,250)]),_mat44(12309,6800))
    r=_road44('环湖路',14235,7220);m=_mat44(14140,7270)
    s=r['l'].project(Point(14235,7212));M_=[]
    Z=unary_union([r['l'].intersection(Point(14225,7215).buffer(95)).buffer(r['w']/2+2.2,cap_style=2)]);q=r['l'].interpolate(r['l'].project(Point(14150,7270)));m=_mat44(q.x,q.y);print('ring road',m,_mat44(14235,7203));_paint44(Z.buffer(0),m,(q.x,q.y))
    for c,R in(((14150,6980),110),((14230,7100),0)):
        if R:
            h=[r for r in RD if r['c']=='hw' and r['l'].distance(Point(c))<30]
            if h: _paint44(unary_union([r['l'].buffer(r['w']/2+5.2) for r in h]).intersection(Point(c).buffer(R)),5)
def _mouth44():                                               # three streets of 樱花小镇 that stopped before the crossing
    for n,y in(('庭院街',12848),('茶屋街',12692),('和果子巷',12769)):
        r=_road44(n,21612,y);l=r['l'];cross=_road44('东桥巷',21617,y);xc=cross['l'].interpolate(cross['l'].project(Point(21617,y+2))).x-cross['w']/2+.6;X=l.intersection(box(21585,y-30,21640,y+30)).intersection(box(21580,y-30,xc+1.5,y+30));P=X.buffer(r['w']/2,cap_style=2);q_=l.interpolate(l.project(Point(21580,y)));m=_mat44(q_.x,q_.y)
        cross=_road44('东桥巷',21617,y);xc=cross['l'].interpolate(cross['l'].project(Point(21617,y+2))).x-cross['w']/2+.6;C_=cross['l'].intersection(box(21590,y-25,21640,y+25)).buffer(cross['w']/2,cap_style=2)
        F=P.union(C_);F=F.buffer(4.5).buffer(-4.5).difference(C_).intersection(box(21583,y-13,xc,y+13));F=F.difference(unary_union([b['g'].buffer(.3) for b in BL if b['g'].distance(F)<2]+[g for v in S['m'].values() for g in v if g.distance(F)<1]))
        F=unary_union(_pg(F,.5));S['m'][m].extend(_pg(F.buffer(.05),.5));FF=F.buffer(.02)
        S['w'][:]=[q for g in S['w'] for q in (_pg(g.difference(FF),.4) if g.intersects(FF) else [g])]
        for a in list(AR):
            if a['g'].intersects(FF) and a['k'] in('walk','lawn','green','yard','garden'):
                q=sorted(_pg(a['g'].difference(FF),.4),key=lambda z:-z.area);a['g']=q[0] if q else Polygon();AR.extend(dict(a,g=z) for z in q[1:])
        AR[:]=[a for a in AR if not a['g'].is_empty]
        BB=box(21583,y-14,xc,y+14);road=unary_union([g for v in S['m'].values() for g in v if g.distance(BB)<1]).buffer(.05).buffer(-.05)
        for k in('ed',):                                      # kerbs drawn again round the new mouth
            S[k][:]=[u for e in S[k] for u in ([q for q in getattr(e.difference(BB),'geoms',[e.difference(BB)]) if q.geom_type=='LineString' and q.length>.3] if e.intersects(BB) else [e])]
            b=road.boundary.intersection(BB);S[k].extend(q for q in getattr(b,'geoms',[b]) if q.geom_type=='LineString' and q.length>.5 and not (abs(q.coords[0][0]-21583)<.1 and abs(q.coords[-1][0]-21583)<.1))
        W_=road.buffer(3).difference(road).intersection(BB).difference(unary_union([b['g'].buffer(.05) for b in BL if b['g'].distance(BB)<2]+[g for g in S['w'] if g.distance(BB)<1]))
        n_=_pg(W_,.15);S['w'].extend(q.buffer(.02) for q in n_);k_=next(a for a in AR if a['k']=='walk');AR.extend(dict(k_,g=q) for q in n_)
        _Q44['street led to the crossing']+=1
def _things44():
    RT=STRtree([r['l'] for r in W['rails'] if not r.get('tn')]);bad=[p[1:3] for p in PT if p[0][:3]=='zeb' and p[0][3:].isdigit() and len(RT.query(Point(p[1:3]),predicate='dwithin',distance=7.5))]
    n=len(PT);PT[:]=[p for p in PT if not ((p[0][:3]=='zeb' and p[0][3:].isdigit() and tuple(p[1:3]) in {tuple(b) for b in bad}) or (p[0]=='tactile' and any(math.dist(p[1:3],b)<7 for b in bad)))];_Q44['zebra at a level crossing']+=len(bad)
    con=[p for p in PT if p[0][:4]=='cont'];CT=STRtree([Point(p[1:3]) for p in con]);dr=[g for v in S['m'].values() for g in v];DT=STRtree(dr)
    TR={'round','maple','redmaple','pine','sakura','ginkgo','orange','birch','palm','bush'}
    def bad_(p):
        if p[0] not in TR and 'maple' not in p[0]: return False
        q=Point(p[1:3])
        if p[0]!='bush' and len(CT.query(q,predicate='dwithin',distance=5)): return True
        return p[0]!='bush' and len(DT.query(q,predicate='dwithin',distance=.35))>0
    k=[p for p in PT if bad_(p)];ids={id(p) for p in k};PT[:]=[p for p in PT if id(p) not in ids];_Q44['trees off containers and roads']+=len(k)
    PT[:]=[p for p in PT if math.dist(p[1:3],(24880.3,6672))>1.5]
    n=len(S['f']);al=STRtree(S['f']);dr2=S['w'];WT=STRtree(dr2)
    kp=[]
    for i,g in enumerate(S['f']):
        if g.area<3 and len(al.query(g,predicate='dwithin',distance=.4))<2 and not len(DT.query(g,predicate='dwithin',distance=.4)) and not len(WT.query(g,predicate='dwithin',distance=.4)): continue
        kp.append(g)
    S['f'][:]=kp;_Q44['scraps of path']+=n-len(kp)
def _deck44():                                                # the boardwalk goes past the end of the lane: no round end on its far side
    D=[r for r in RD if r.get('n')=='芦苇栈道'];B=unary_union([r['l'].buffer(r['w']/2) for r in D])
    for q in((8326,7755),(8327,7791)):
        P=Point(q)
        for i,g in enumerate(S['w']):
            if g.distance(P)<9 and g.area<45: S['w'][i]=None;_Q44['round ends at the boardwalk']+=1
        S['w'][:]=[g for g in S['w'] if g is not None]
        AR[:]=[a for a in AR if not(a['k']=='walk' and a['g'].distance(P)<9 and a['g'].area<45)]
        S['ed'][:]=[e for e in S['ed'] if not(e.distance(P)<9 and e.length<26)]
def _notch44():
    Z=LineString([(10259,8735.5),(10268,8748)]).buffer(4);a=min((a for a in AR if a['k']=='farm' and a['g'].area>3000),key=lambda a:a['g'].distance(Point(10275,8752)))
    o=unary_union([r['l'].buffer(r['w']/2+1.3) for r in RD if r['l'].distance(Point(10262,8740))<40]+[b['g'] for b in AR if b is not a and b['k'] in('farm','water') and b['g'].distance(Z)<1]);g0=a['g'].area
    n=a['g'].union(Z.intersection(a['g'].convex_hull).difference(o));a['g']=max(_pg(n),key=lambda z:z.area);_Q44['notch m2']+=round(a['g'].area-g0)
def _walk44():                                                # pavement for the lane between the warehouses
    r=min((r for r in RD if r['c']=='lane' and r['w']==5.6),key=lambda r:r['l'].distance(Point(9541,7358)));l=substring(r['l'],5,r['l'].length-14)
    A,B=l.offset_curve(3.6+.2),l.offset_curve(-3.8);s=max((A,B),key=lambda q:q.interpolate(.5,normalized=True).y);g=s.buffer(1.0,cap_style=2).difference(unary_union([b['g'].buffer(.1) for b in BL if b['g'].distance(s)<4]+[q for v in S['m'].values() for q in v if q.distance(s)<3]))
    k_=next(a for a in AR if a['k']=='walk')
    for q in _pg(g,4): S['w'].append(q);AR.append(dict(k_,g=q));_Q44['warehouse pavement']+=1
def _bridge44():                                              # the path stays on its side of the canal and meets the street where there is ground
    for r in RD:
        if r['c']=='path' and r['l'].distance(Point(10105,10657))<1 and r['l'].distance(Point(10108,10577.8))<1:
            o=r['l'];C=[c[:2] for c in o.coords][:4]+[(10117,10598.6),(10113.5,10594.3),(10108,10589.4),(10103.8,10585.6),(10102.6,10577.5)];n=LineString(C);r['l']=n;r['br']=[];r['bt']=[]
            for k in('ov','un','tn'): r[k]=[]
            A=substring(o,o.project(Point(10121.4,10606.8)),o.length).buffer(1.9);N=substring(n,n.project(Point(10121.4,10606.8))-2,n.length).buffer(1.5).difference(unary_union([g for v in S['m'].values() for g in v if g.distance(n)<3]+[g for g in S['w'] if g.distance(n)<3]))
            S['f'][:]=[q for g in S['f'] for q in (_pg(g.difference(A),.3) if g.intersects(A) else [g])]+_pg(N,.5);_Q44['path beside the canal']+=1
            for k in('ed','pa'): S[k][:]=[u for e in S[k] for u in ([q for q in getattr(e.difference(A),'geoms',[e.difference(A)]) if q.geom_type=='LineString' and q.length>.3] if e.length<120 and e.intersects(A) and not any(e.distance(Point(p))<.3 for p in((10099,10582),(10121,10583))) else [e])]
for _f in(_surf44,_mouth44,_things44,_deck44,_notch44,_walk44,_bridge44):
    try: _f()
    except Exception as _e: import traceback;print('list44',_f.__name__,'failed',traceback.format_exc()[-700:])
print('list44',dict(_Q44))
