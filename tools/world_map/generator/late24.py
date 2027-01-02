# late mends after the second look at version 0ea4: small things and paths only, nothing that carries a pavement. exec'd by mend17.py
import random as _rl,traceback as _tl
from shapely.ops import substring,unary_union,nearest_points
from shapely.geometry import LineString,Point,Polygon,box
from shapely import STRtree
import shapely.affinity as _afl
_L=collections.Counter()
def _late(no):
    def f(fn):
        try: fn()
        except Exception: print('late24',no,'failed',_tl.format_exc()[-350:],flush=True)
        return fn
    return f
_CROP=('paddy','paddyw','paddyg','wheat','veg','terr1','terr2','terr3','bean','hayfield','flower','vine','herb','tea','date1','date2','date3','swath','green','fallow')
def _road(a,b,c=None): return min((r for r in RD if c is None or r['c']==c),key=lambda r:min(math.dist(a,r['l'].coords[0][:2])+math.dist(b,r['l'].coords[-1][:2]),math.dist(b,r['l'].coords[0][:2])+math.dist(a,r['l'].coords[-1][:2])))
def _way(l,c='path',w=2.6):
    r={**next(r for r in RD if r['c']==c and not r.get('br') and not r.get('tn')),'l':l if hasattr(l,'coords') else LineString(l),'n':None,'w':w};[r.pop(k,None) for k in('br','tn','bt','ov','oa','un','_x','pr','st','bus','trk','town','sw','fl','bay','isl','bk','cu')];r.update(br=[],tn=[],bt=[],ov=[],oa=[],un=[]);RD.append(r);return r
def _clear(g,keep=()): PT[:]=[p for p in PT if p[0] in keep or not g.contains(Point(p[1],p[2]))]
def _spot(x,y,a=0,kind='seat'):                            # the end of a way is somewhere: gravel, a table, a bench, flowers, a board
    AR.append(dict(k='gravelc',g=Point(x,y).buffer(4.6),pri=2.6));PT.extend([('tableset',x+1.2,y-1.4,a,.9),('bench',x-2.6,y+1.2,a+1.57,1),('board',x-1.2,y-3.4,a,.8),('flowerbed',x+3,y+2.6,a,.6),('stone',x-3.6,y-1.2,a,.8)]);_L['ends of ways made a resting place']+=1
@_late('boards')
def _():
    for i,p in enumerate(PT):
        if p[0]=='xing' and p[4]<.95: PT[i]=(*p[:4],.95);_L['boards over the rails wide enough']+=1
@_late(1318)
def _():
    T=STRtree([r['l'] for r in W['rails']])
    for i,p in enumerate(PT):
        if p[0]!='landstage': continue
        P=Point(p[1:3]);l=T.geometries[T.nearest(P)];q=l.interpolate(l.project(P));d=P.distance(q)
        if d<4.4 and d>.2: PT[i]=('landstage',q.x+(P.x-q.x)*4.5/d,q.y+(P.y-q.y)*4.5/d,*p[3:]);_L['landing stages beside the bridge, not on it']+=1
@_late(484)
def _():                                                   # the way through the bean fields and terraces led to nothing
    t=_road((13786,10635),(13408,10204),'trail')
    if t['l'].length>500: RD.remove(t);_L['way across terraces to nothing gone']+=1
@_late('margins')
def _():                                                   # a way through a crop has a grass verge both sides
    W9=[r['l'].buffer(r['w']/2+1.1) for r in RD if r['c'] in('trail','path','track','alley','lane') and not r.get('us')];T=STRtree(W9);new=[];drop=set()
    for a in list(AR):
        if a['k'] not in _CROP or a['g'].area<60: continue
        k=[W9[i] for i in T.query(a['g'],predicate='intersects')]
        if not k: continue
        g=a['g'].difference(unary_union(k));g=g.buffer(-1.2).buffer(1.2)
        if a['g'].area-g.area<9: continue
        P=sorted([q.simplify(.15) for q in getattr(g,'geoms',[g]) if q.area>60],key=lambda q:-q.area);_L['crops kept off the way']+=1
        if not P: drop.add(id(a));continue
        a['g']=P[0];new+=[dict(a,g=q) for q in P[1:]]
    AR[:]=[a for a in AR if id(a) not in drop];AR.extend(new)
@_late(466)
def _():
    t=_road((3264,10126),(2864,9845),'trail');o=_road((3335,10134),(3136,10109),'track');x=t['l'].intersection(o['l']);q=[g for g in getattr(x,'geoms',[x]) if g.geom_type=='Point']
    if q: k=max(t['l'].project(g) for g in q);t['l']=substring(t['l'],k,t['l'].length);_L['second way over the same field gone']+=1
@_late(294)
def _():
    a=_road((22020,6120),(23140,5800),'trail');b=_road((22020,6120),(21999,6205),'trail');c=[p[:2] for p in b['l'].coords][::-1]+[p[:2] for p in a['l'].coords][1:]
    if math.dist(c[len(b['l'].coords)-1],(22020,6120))>4: return
    l=LineString(c);L0=b['l'].length;h=substring(l,0,L0-26);t=substring(l,L0+26+22,l.length);A,B=h.coords[-1],t.coords[0];C9=l.interpolate(L0+6);m=[((1-u)**2*A[0]+2*u*(1-u)*C9.x+u*u*B[0],(1-u)**2*A[1]+2*u*(1-u)*C9.y+u*u*B[1]) for u in(i/12 for i in range(1,12))]
    a['l']=LineString([*h.coords,*m,*t.coords]);RD.remove(b);_clear(LineString(m).buffer(2.4),('bench','board'));_L['climb in one bend']+=1
@_late(347)
def _(): r=_road((6418,7074),(6379,7058),'path');r['l'].length<60 and (RD.remove(r),_L.update({'triangle of ways':1}))
@_late(411)
def _():
    n=len(AR);AR[:]=[a for a in AR if not(a['k']=='wheat' and a['g'].area<420 and a['g'].distance(Point(7140,8820))<22)];_L['slips of wheat by the road gone']+=n-len(AR)
@_late(414)
def _():
    r=_road((15569,8475),(15646,8468),'path');o=[q for q in RD if q['c']=='rural' and q['l'].distance(Point(15600,8430))<40];k=r['l'].project(nearest_points(r['l'],min(o,key=lambda q:q['l'].distance(Point(15607,8451)))['l'])[0]);x=[r['l'].project(g) for q in o for i in[r['l'].intersection(q['l'])] for g in getattr(i,'geoms',[i]) if g.geom_type=='Point']
    if x: r['l']=substring(r['l'],max(x)+3,r['l'].length);_L['salt way without the hook']+=1
@_late(417)
def _():                                                   # no two sailing boats at a mooring lie alike
    D=[i for i,p in enumerate(PT) if p[0]=='dhow']
    for i in D:
        p=PT[i];R=_rl.Random(int(p[1]*3+p[2]))
        if sum(math.dist(p[1:3],PT[j][1:3])<60 for j in D)>2: PT[i]=(R.choice(('dhow','dhow','sailer','lighter')) if R.random()<.55 else 'dhow',p[1]+R.uniform(-5,5),p[2]+R.uniform(-4,4),p[3]+R.choice((0,.5,-.6,2.7,3.4))+R.uniform(-.2,.2),R.uniform(.85,1.3));_L['sailing boats lie differently']+=1
@_late('cut by the motorway')
def _():                                                   # a field way that the motorway stops ends in a turning place with a gate
    H=W['hwy'];HL=[h['l'] for h in(H if isinstance(H,list) else [H]) if h.get('l') is not None]+[r['l'] for r in RD if r.get('hwy') or r.get('exp')];HT=STRtree(HL);RT=STRtree([r['l'] for r in RD])
    for r in list(RD):
        if r['c'] not in('track','trail','path') or r['l'].length<60: continue
        for e in(0,-1):
            c=r['l'].coords[e][:2];P=Point(c)
            if not len(HT.query(P,predicate='dwithin',distance=36)) or len(RT.query(P,predicate='dwithin',distance=4))>1: continue
            q=r['l'].interpolate(14 if e==0 else r['l'].length-14);d=min(HL[i].distance(q) for i in HT.query(q,predicate='dwithin',distance=60))
            r['l']=substring(r['l'],12,r['l'].length) if e==0 else substring(r['l'],0,r['l'].length-12);c=r['l'].coords[e][:2];g=Point(c).buffer(6.2);AR.append(dict(k='gravelc',g=g,pri=2.62));_clear(g);PT.append(('board',c[0]+3.8,c[1]-3.6,0,.8));PT.append(('barrow',c[0]-3,c[1]+2.6,.6,1));_L['turning place before the motorway']+=1
@_late(1300)
def _():                                                   # farm ways that go under the motorway have a mouth on both sides
    H=W['hwy'];HL=[h['l'] for h in(H if isinstance(H,list) else [H]) if h.get('l') is not None]
    for r in RD:
        if r['c'] not in('track','trail','path'): continue
        for h in HL:
            x=r['l'].intersection(h) if r['l'].distance(h)<1 else None
            for q in ([] if x is None or x.is_empty else getattr(x,'geoms',[x])):
                k=r['l'].project(q)
                for s9 in(-1,1):
                    for d in range(10,60):
                        u=k+s9*d
                        if not 0<u<r['l'].length: break
                        z=r['l'].interpolate(u)
                        if z.distance(h)>=17.2:
                            y=r['l'].interpolate(u+s9);t=math.atan2(y.y-z.y,y.x-z.x)
                            if not any(p[0]=='culvert' and math.dist(p[1:3],(z.x,z.y))<8 for p in PT): PT.append(('culvert',z.x,z.y,t,1.25));_L['mouths of farm ways under the motorway']+=1
                            break
@_late(1063)
def _():
    H=W['hwy'];HL=[h['l'] for h in(H if isinstance(H,list) else [H]) if h.get('l') is not None];n=0
    for l in LN:
        if l['k'] not in('canal','brook'): continue
        for h in HL:
            x=l['l'].intersection(h.buffer(16.5).exterior) if l['l'].distance(h)<17 else None
            if x is None or x.is_empty: continue
            for q in getattr(x,'geoms',[x]):
                if q.geom_type!='Point' or any(p[0]=='culvert' and math.dist(p[1:3],(q.x,q.y))<16 for p in PT): continue
                k=h.project(q);a,b=h.interpolate(max(0,k-2)),h.interpolate(min(h.length,k+2));o=h.interpolate(k);t=math.atan2(q.y-o.y,q.x-o.x);PT.append(('culvert',q.x,q.y,t,1.15));_L['mouths of culverts at the motorway']+=1
@_late(465)
def _():
    D=[a['g'] for a in AR if a['k'] in('deck','pier')];T=STRtree(D);n=len(PT)
    def on(p): c=(p[1],p[2]);return any(D[i].buffer(-.6).intersects(Point(c).buffer(3)) and D[i].area>300 for i in T.query(Point(c),predicate='dwithin',distance=5))
    PT[:]=[p for p in PT if not(p[0]=='hull' and math.dist(p[1:3],(3325,10378))<35 and on(p))];_L['hull under the cargo pier gone']+=n-len(PT)
@_late('ends')
def _():
    T=STRtree([r['l'] for r in RD])
    for x,y in((9536,10718),(8594,4100),(11160,9180),(22491,14020)):
        P=Point(x,y);c=[r for r in RD if r['c'] in('trail','path') and min(math.dist(r['l'].coords[0][:2],(x,y)),math.dist(r['l'].coords[-1][:2],(x,y)))<22]
        if not c: continue
        r=c[0];e=min((r['l'].coords[0][:2],r['l'].coords[-1][:2]),key=lambda q:math.dist(q,(x,y)))
        if len(T.query(Point(e),predicate='dwithin',distance=4))<2: _spot(*e)
@_late(1275)
def _():                                                   # yards, stone rings and stores get a way to the nearest road
    RT=STRtree([r['l'] for r in RD]);BT=STRtree([b['g'] for b in BL]);WT=STRtree([a['g'] for a in AR if a['k'] in('water','canalw','pond')]);CL=STRtree([l['l'] for l in LN if l['k'] in('canal','brook','hedge','whitewall','lowwall')])
    def ok(l): z=l.buffer(1.6);return not len(BT.query(z,predicate='intersects')) and not len(WT.query(z,predicate='intersects')) and not len(CL.query(l,predicate='intersects'))
    for x,y in((10370,10335),(10069,10464),(21164,7587),(21401,7593),(25860,11900),(13910,10655),(20585,13495),(13408,10204)):
        P=Point(x,y);A=[a for a in AR if a['k'] in('gravelc','pkwalk','shingle','court','yard','kelpyard','sandlot','asphalt') and a['g'].area<2600 and a['g'].distance(P)<14];S=min(A,key=lambda a:a['g'].distance(P))['g'] if A else P.buffer(2)
        if any(RD[int(i)]['c']!='ghost' for i in RT.query(S,predicate='dwithin',distance=4)): continue
        best=None
        for i in RT.query(P,predicate='dwithin',distance=260):
            r=RD[int(i)]
            if r['c'] in('ghost','ramp') or r.get('hwy') or r['l'].distance(S)<2: continue
            for t in range(0,int(r['l'].length)+1,5):
                q=r['l'].interpolate(t)
                if q.distance(P)>260: continue
                p=nearest_points(S,q)[0];l=LineString([(p.x,p.y),(q.x,q.y)])
                if l.length>2 and (best is None or l.length<best.length) and ok(l): best=l
        for a in AR:                                        # or to the paving close by
            if a['k'] in('pkwalk','walk','plaza') and a['g'] is not S and 2<a['g'].distance(S)<(best.length if best is not None else 60):
                p,q=nearest_points(S,a['g']);l=LineString([(p.x,p.y),(q.x,q.y)])
                if ok(l): best=l
        if best is None: print('  no way to',x,y);continue
        a,b=best.coords;m=((a[0]+b[0])/2-(b[1]-a[1])*.08,(a[1]+b[1])/2+(b[0]-a[0])*.08);l=LineString([((1-u)**2*a[0]+2*u*(1-u)*m[0]+u*u*b[0],(1-u)**2*a[1]+2*u*(1-u)*m[1]+u*u*b[1]) for u in(i/8 for i in range(9))]) if best.length>12 else best
        _way(l if ok(l) else best);_clear(l.buffer(1.7));_L['ways to a yard or a seat']+=1
@_late(487)
def _():
    for a in AR:
        if a['k']=='water' and a['g'].distance(Point(14305,10655))<15 and a['g'].area>900:
            z=a['g'].intersection(Point(14309,10637).buffer(17)).convex_hull;a['g']=a['g'].union(z).buffer(1).buffer(-1);_L['island in the ditch filled']+=1
    for l in LN:
        if l['k']=='canal' and l['l'].distance(Point(14305,10663))<6:
            W8=[a['g'] for a in AR if a['k']=='water' and a['g'].distance(Point(14305,10655))<15 and a['g'].area>900]
            if W8: q=l['l'].difference(W8[0].buffer(-1));l['l']=max(getattr(q,'geoms',[q]),key=lambda u:u.length)
@_late(699)
def _():
    for b in BL:
        if b['k']=='silo' and b['g'].distance(Point(10364,6892))<4: b['g']=_afl.translate(b['g'],27,8);b['parts']=[(p[0]+27,p[1]+8,*p[2:]) for p in b['parts']];_L['silo off the ditch']+=1
@_late(790)
def _():
    T=STRtree([r['l'] for r in W['rails'] if not r.get('ug')]);n=len(BL);k=[b for b in BL if b['k'] in('barn','shed','greenhouse') and b['g'].area<120 and not b.get('n') and len(T.query(b['g'],predicate='dwithin',distance=5.5)) and b['g'].distance(Point(8755,8075))<40];BL[:]=[b for b in BL if not any(b is q for q in k)];_L['shed against the rails gone']+=n-len(BL)
@_late(640)
def _():
    n=len(AR);AR[:]=[a for a in AR if not(a['k']=='pasture' and a['g'].area<1300 and a['g'].distance(Point(6735,4865))<4)];_L['scrap of pasture gone']+=n-len(AR);LN[:]=[l for l in LN if not(l['k'] in('fence','lowwall','hedge') and l['l'].distance(Point(6732,4863))<28 and l['l'].within(Point(6732,4863).buffer(40)))]
@_late(573)
def _():
    K=('palm','round','pine','sakura','maple','redmaple','ginkgo','birch','bamboo','olive','cypress');R=[r['l'].buffer(max(.6,r['w']/2-.1)) for r in RD if r['c'] not in('ghost',) and not r.get('us') and not r.get('tn')];T=STRtree(R);n=len(PT);S={i for i,p in enumerate(PT) if p[0] in K};Q=[(i,Point(PT[i][1],PT[i][2])) for i in S];bad=set()
    ia,ib=T.query([q for _,q in Q],predicate='within');[bad.add(Q[a][0]) for a in ia]
    PT[:]=[p for i,p in enumerate(PT) if i not in bad];_L['trees out of the road']+=n-len(PT)
@_late(547)
def _():
    n=0
    for a,b in(((6471,14687),(6460,14720)),((6451,14717),(6438,14750)),((6438,14750),(6424,14764)),((6415,14781),(6409,14791)),((6400,14810),(6409,14791))):
        r=_road(a,b,'path')
        if r['l'].length<40: RD.remove(r);n+=1
    _L['second way along the windmills gone']+=n
@_late('springs')
def _():                                                   # where a brook begins there is a spring: stones round it, reeds, a wet patch
    X=[Point(l['l'].coords[e][:2]) for l in LN if l['k'] in('brook','drain') for e in(0,)];AW=[a['g'] for a in AR if a['k']=='water' and a['g'].area>30];n=0;LT=STRtree([l['l'] for l in LN if l['k'] in('brook','canal')]);RT=STRtree([r['l'].buffer(r['w']/2+3) for r in RD]);BT=STRtree([b['g'] for b in BL]);S=[Point(p[1],p[2]) for p in PT if p[0] in('rocks','reeds')];ST=STRtree(S)
    for P in X:
        if len(LT.query(P,predicate='dwithin',distance=3))>1 or len(ST.query(P,predicate='dwithin',distance=6))>1 or len(BT.query(P,predicate='dwithin',distance=6)): continue
        R=_rl.Random(int(P.x*7+P.y));m=0
        for i in range(9):
            t=i*.7+R.uniform(-.2,.2);d=4.3+R.uniform(-.5,1.2);x,y=P.x+d*math.cos(t),P.y+d*math.sin(t);q=Point(x,y)
            if len(LT.query(q,predicate='dwithin',distance=2.3)) or len(RT.query(q,predicate='intersects')): continue
            PT.append((('rocks','reeds','fern')[i%3],x,y,R.uniform(0,6.28) if i%3==0 else 0,R.uniform(.35,.6) if i%3==0 else R.uniform(.6,.9)));m+=1
        n+=m>0
    _L['springs dressed']+=n
@_late(1016)
def _():                                                   # both ends of the elves' path lie on the same side of the road: they are joined beside it, no crossing
    a=_road((8370,6470),(8277,6280),'trail');b=_road((8241,6262),(3350,4270),'trail');h=min((r for r in RD if r['c']=='hw'),key=lambda r:r['l'].distance(Point(8259,6271)))['l']
    def cut(r,n): l=r['l'];return [p[:2] for p in (substring(l,n,l.length).coords if Point(l.coords[0]).distance(Point(8259,6271))<Point(l.coords[-1]).distance(Point(8259,6271)) else list(substring(l,0,l.length-n).coords)[::-1])]
    A,B=cut(a,40),cut(b,40);u,v=h.project(Point(A[0])),h.project(Point(B[0]));q=h.interpolate(u);o=h.interpolate(u+1);sd=1 if (o.x-q.x)*(A[0][1]-q.y)-(o.y-q.y)*(A[0][0]-q.x)>0 else -1;m=[]
    for i in range(1,8):
        k=u+(v-u)*i/8;q,o=h.interpolate(k),h.interpolate(k+1);d=math.dist((q.x,q.y),(o.x,o.y));m.append((q.x-(o.y-q.y)/d*sd*12,q.y+(o.x-q.x)/d*sd*12))
    b['l']=LineString([*A[:1],*m,*B]);a['l']=LineString(A[::-1]);_clear(LineString([A[0],*m,B[0]]).buffer(2.2),());_L['elves\' path kept on its side']+=1
@_late(669)
def _():
    for a in AR:
        if a['k']!='mown' or a['g'].area<1500 or a['g'].distance(Point(9075,5775))>60: continue
        for r in W['rails']:
            x=r['l'].intersection(a['g'])
            for g in getattr(x,'geoms',[x]):
                if g.is_empty or g.length<1: continue
                q=g.interpolate(.5,normalized=True);b=g.interpolate(.6,normalized=True);PT.append(('xing',q.x,q.y,math.atan2(b.y-q.y,b.x-q.x),1.));_L['boards on the flower ring']+=1
@_late(104)
def _():
    for i,p in enumerate(PT):
        if p[0] in('roller','paver') and math.dist(p[1:3],(26073,10599))<30:
            x,y,t=p[1:4];c,s=math.cos(t),math.sin(t)
            for u in(-7,7): PT.append(('barrier',x+c*u,y+s*u,t+1.57,.5))
            for u in range(-6,7,2): PT.append(('cone',x+c*u+s*2.4*(1 if s*1>0 else -1),y+s*u-c*2.4*(1 if s*1>0 else -1),0,1))
            _L['road works fenced']+=1
@_late(206)
def _():                                                   # field ditches of the palm gardens end with the garden
    F=[a['g'] for a in AR if a['k'] in('date1','date2','date3','veg','flower','herb') and a['g'].distance(Point(13980,7200))<420];U=unary_union([g.buffer(5) for g in F]).buffer(-4.2)
    for l in LN:
        if l['k']!='ditch' or l['l'].distance(Point(13980,7200))>420: continue
        q=l['l'].intersection(U)
        if q.is_empty: continue
        q=[g for g in getattr(q,'geoms',[q]) if g.geom_type=='LineString'];a,b=min(l['l'].project(Point(g.coords[0])) for g in q),max(l['l'].project(Point(g.coords[-1])) for g in q)
        if l['l'].length-(b-a)>1 and b-a>20: l['l']=substring(l['l'],a,b);_L['ditches end with the garden']+=1
    PT[:]=[p for p in PT if p[0]!='notch']
@_late(246)
def _():
    for a in AR:
        if a['k']=='snowlot' and a['g'].distance(Point(6755,1190))<4 and 1500<a['g'].area<2300:
            g=a['g'];c=g.centroid;R=_rl.Random(5);k=[Point(p).buffer(R.uniform(7,11)) for p in[g.exterior.interpolate(i/11,normalized=True).coords[0] for i in range(11)]];a['g']=unary_union([g.buffer(-5)]+[q.intersection(g.buffer(5)) for q in k]).buffer(3).buffer(-3).difference(unary_union([r['l'].buffer(r['w']/2+3) for r in RD if r['l'].distance(g)<12])).buffer(0);a['g']=max(getattr(a['g'],'geoms',[a['g']]),key=lambda q:q.area);_L['snow lies as snow does']+=1
@_late(1072)
def _():
    if not any(b['k']=='lighthouse' and b['g'].distance(Point(23430,9865))<60 for b in BL):
        o=next(b for b in BL if b['k']=='lighthouse');p=o['parts'][0];g=Point(23430,9865).buffer(4);BL.append({**o,'n':'海心灯塔','parts':[(23430,9865,7.4,7.4,0,'cone','#e8e2d4')],'g':g});AR.append(dict(k='gravelc',g=Point(23430,9865).buffer(8),pri=2.6));_L['lighthouse built']+=1
@_late(259)
def _():
    n=0
    for b in BL:
        if b['k']!='tree_house': continue
        c=b['g'].centroid
        if any(p[0]=='ladder' and math.dist(p[1:3],(c.x,c.y))<16 for p in PT): continue
        P=min((r['l'].interpolate(r['l'].project(c)) for r in RD if r['c'] in('path','trail','alley','track') and r['l'].distance(c)<60),key=lambda q:q.distance(c),default=None);t=math.atan2(P.y-c.y,P.x-c.x) if P is not None else 1.2;d=math.sqrt(b['g'].area/math.pi)+1.2;PT.append(('ladder',c.x+d*math.cos(t),c.y+d*math.sin(t),t+math.pi/2,1.6));n+=1
    _L['ladders up to the tree houses']+=n
print('late24',dict(_L),flush=True)
