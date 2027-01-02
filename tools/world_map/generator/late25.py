# last places of the checking list after version 0ea4. exec'd by mend17.py after late24.py and yards24.py
import pickle as _p5,random as _r5
from shapely.geometry import MultiLineString,MultiPolygon
_M=collections.Counter()
def _l25(no):
    def f(fn):
        try: fn()
        except Exception: print('late25',no,'failed',_tl.format_exc()[-350:],flush=True)
        return fn
    return f
_poly=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1]
_line=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>1]
LB=W['labels'];_LAND5=_p5.load(open('/tmp/h/coast9.pkl','rb'))['LAND']
def _pts5(g): return [c for q in getattr(g,'geoms',[g]) for c in([(q.x,q.y)] if q.geom_type=='Point' else list(q.coords))]
def linemerge5(g):
    from shapely.ops import linemerge
    L_=_line(g);return linemerge(MultiLineString(L_)) if len(L_)>1 else (L_[0] if L_ else LineString())
def _near5(p,b,R=60): return _LAND5.intersection(p.buffer(R)).buffer(b)
import shapely as _s5;_s5.prepare(_LAND5)
@_l25(858)
def _():                                                   # moss grows round water; a patch without any goes
    W_=[a['g'] for a in AR if a['k'] in('water','pond','lake','spring')]+[r['g'] if isinstance(r,dict) and 'g' in r else r for r in W.get('rivers',[]) if hasattr(r,'geom_type') or isinstance(r,dict) and 'g' in r];T=STRtree(W_)
    LW=[l['l'] for l in LN if l['k'] in('brook','canal','ditch','drain','rill')];TL=STRtree(LW);gone=[]
    for a in list(AR):
        if a['k']=='mossbed' and a['g'].area<2500 and not len(T.query(a['g'].buffer(4),predicate='intersects')) and not len(TL.query(a['g'].buffer(4),predicate='intersects')): gone.append(a)
    ids={id(a) for a in gone};AR[:]=[a for a in AR if id(a) not in ids];_M['moss without water gone']+=len(gone)
    for a in gone: _clear(a['g'],('tree','round','birch','rock','lamp','bench'))
@_l25(487)
def _():
    n=len(AR);AR[:]=[a for a in AR if not(a['k']=='water' and a['g'].area<140 and a['g'].distance(Point(14313,10633))<1)];_M['hook of the ditch gone']+=n-len(AR)
    b=next(l for l in LN if l['k']=='brook' and math.dist(l['l'].coords[0][:2],(14311.4,10622.8))<2);d=next(l for l in LN if l['k']=='drain' and math.dist(l['l'].coords[-1][:2],(14310,10626))<2)
    c=[p[:2] for p in b['l'].coords];i=min(range(len(c)),key=lambda i:math.dist(c[i],(14308.3,10644.2)));b['l']=LineString(c[i:]);e=[p[:2] for p in d['l'].coords];j=min(range(len(e)),key=lambda j:math.dist(e[j],(14322.1,10620.9)));d['l']=LineString([*e[:j+1],(14319.4,10628),(14315.2,10634.6),(14311,10639.8),c[i]])
    for a in AR:
        if a['k']=='water' and a['g'].distance(Point(14311,10623))<1: g=a['g'].difference(box(14300,10615,14322,10641));a['g']=max(_poly(g),key=lambda q:q.area)
@_l25('lots')
def _():                                                   # two gravel plots kept the name of a car park though no road reaches them
    for x,y in((4033,7776),(6086,10850)):
        a=next((a for a in AR if a['k']=='court' and a['g'].contains(Point(x,y)) and a['g'].area<1800),None)
        if a is None or any(p[0].startswith('bay') and a['g'].contains(Point(p[1:3])) for p in PT): continue
        AR.remove(a);_clear(a['g'].buffer(1),('lamp',));rr=_r5.Random(int(x));b=a['g'].bounds;n=0
        LB[:]=[l for l in LB if not('停车场' in l.get('t','') and a['g'].buffer(3).contains(Point(l['x'],l['y'])))]
        for _ in range(60):
            q=Point(rr.uniform(b[0]+3,b[2]-3),rr.uniform(b[1]+3,b[3]-3))
            if n<9 and a['g'].contains(q) and all(math.dist(p[1:3],(q.x,q.y))>4.5 for p in PT[-12:]): PT.append((rr.choice(('round','birch','shrub','round')),q.x,q.y,rr.uniform(0,6),rr.uniform(.6,.95)));n+=1
        _M['car park without a road taken back']+=1
@_l25(394)
def _():
    a=next(a for a in AR if a['k']=='grass_p' and a['g'].contains(Point(16950,7770)));g=a['g']
    if any(p[0].startswith('bay') and g.contains(Point(p[1:3])) for p in PT): return
    r=min((r for r in RD if r['c']=='rural'),key=lambda r:r['l'].distance(Point(16975,7764)));y=7764.4;hit=LineString([(16950,y),(17010,y)]).intersection(r['l']);h=min(_pts5(hit),key=lambda p:p[0])
    AR.append(dict(k='gravelc',g=LineString([(16938,y),(16966.5,y),(h[0]-r['w']/2-.2,y+.6)]).buffer(2.9,cap_style=2,join_style=1),pri=2.61));_clear(box(16936,y-10,h[0]-4,y+10))
    for l in list(LN):
        if l['k']=='swale' and l['l'].distance(Point(h[0]-5,y))<4:
            for q in _line(l['l'].difference(Point(h[0]-5,y).buffer(5))): LN.append(dict(l,l=q))
            LN.remove(l)
    rr=_r5.Random(4)
    for i in range(6):
        x=16940.4+i*4.45
        for s,an in((1,0),(-1,math.pi)):
            if i==5 and s==-1: continue
            PT.append(('bayh' if i==4 and s==1 else 'bayg',x,y+s*6.2,an,1))
            if rr.random()<.5: PT.append((rr.choice(('car_r','car_g','car_w')),x,y+s*6,an+math.pi/2,1))
    PT.extend([('lamp',16938,y+10.6,0,.9),('lamp',16960,y+10.6,0,.9),('paypost',16966,y+4,0,1),('arrow',16952,y,math.pi,.8),('round',16943,7779.4,1,.6),('round',16956,7779.6,3,.65),('bikeshed',16962,7752,0,1)]);_M['station car park with bays']+=1
@_l25('seawall')
def _():                                                   # made ground in the sea: stones at the foot, a wall on the edge
    sh=[a['g'].buffer(.5) for a in AR if a['k'] in('quay','pier','mole','riprap','deck')];T=STRtree(sh)
    for a in list(AR):
        if a['k'] not in('yard','asphalt','court') or a['g'].area<900 or _s5.contains_properly(_LAND5,a['g']): continue
        g=a['g'].buffer(0)
        L0=_LAND5.intersection(box(*g.buffer(30).bounds))
        if g.difference(L0).area<25: continue
        L5,L6=L0.buffer(.5),L0.buffer(-1)
        for q in _poly(g):
            E=LineString(q.exterior.coords);s=E.difference(L5);k=[sh[i] for i in T.query(q)]
            if k: s=s.difference(unary_union(k))
            for l in _line(linemerge5(s)):
                if l.length<9: continue
                band=l.buffer(4.6,cap_style=2,join_style=1).difference(q).difference(L6)
                if k: band=band.difference(unary_union(k))
                for b in _poly(band.buffer(-.4).buffer(.4)):
                    if b.area>14: AR.append(dict(k='riprap',g=b,pri=1.2))
                LN.append(dict(k='lowwall',l=l.simplify(.1)));_M['m of sea wall round made ground']+=round(l.length)
@_l25(971)
def _():                                                   # the paving stops at the bank of a pond
    WT=[a for a in AR if a['k']=='water' and not a.get('brook')];T=STRtree([w['g'] for w in WT])
    for a in AR:
        if a['k'] not in('yard','court') or a['g'].area<300: continue
        for i in T.query(a['g'],predicate='intersects'):
            w=WT[i]['g']
            if w.area<60 or w.within(a['g'].buffer(-1)) or a['g'].intersection(w).area<6: continue
            g=a['g'].difference(w.buffer(2.6))
            q=_poly(g.buffer(-1).buffer(1))
            if q and max(q,key=lambda q:q.area).area>a['g'].area*.7: a['g']=max(q,key=lambda q:q.area);_M['yards kept off the pond']+=1
@_l25(1077)
def _():                                                   # the inn's little lawn: washing, a table, flowers all round
    a=next(a for a in AR if a['k']=='garden' and a['g'].contains(Point(3927,10135)));c=a['g'].centroid;b=a['g'].buffer(-1.5).exterior
    for i in range(9): q=b.interpolate(i/9,normalized=True);PT.append((('blooms','flowerbed')[i%2],q.x,q.y,i*.7,.6))
    PT.extend([('tableset',c.x+4,c.y+1,0,.9),('bench',c.x+7,c.y-2,1.2,1)]);_M['lawn of the inn']+=1
@_l25(1277)
def _():                                                   # a channel opens like a funnel where it meets the sea or a pond
    WP=[a for a in AR if a['k']=='water' and not a.get('brook') and a['g'].area>200];T=STRtree([a['g'] for a in WP]);SEA5=_LAND5.boundary
    for l in LN:
        if l['k'] not in('canal','drain'): continue
        c=l['l'];w=l.get('w',3)
        for e in(0,1):
            p=Point(c.coords[-e]);
            if SEA5.distance(p)>9: continue
            L0=c.length;d=SEA5.distance(p);s=[c.interpolate(max(0,min(L0,(t if e==0 else L0-t)))) for t in(0,2,5,9,13)];f=[3.6,2.9,2.1,1.5,1.1]
            if L0<30: continue
            g=unary_union([MultiPolygon([q.buffer(w/2*m),q2.buffer(w/2*m2)]).convex_hull for q,q2,m,m2 in zip(s,s[1:],f,f[1:])]);g=g.intersection(_near5(p,.6));_o=l['l'];_k=substring(_o,0,min(60,L0)) if e==0 else substring(_o,max(0,L0-60),L0);_cut=_k.difference(_near5(p,.4,90));_w=_line(_o.difference(_cut.buffer(.05))) if _cut.length>.2 else [];l['l']=max(_w,key=lambda q:q.length) if _w else _o
            for q in _poly(g): AR.append(dict(k='water',g=q,brook=1))
            _M['channels opening to the sea']+=1
@_l25(1252)
def _():                                                   # the 104 orchards of 椰风村 were all alike: six kinds now, neighbours never the same
    P=[a for a in AR if a.get('t')=='街坊的椰子园'];T=STRtree([a['g'] for a in P]);own=collections.defaultdict(list);kind={}
    for j,p in enumerate(PT):
        for i in T.query(Point(p[1:3]),predicate='intersects'): own[int(i)].append(j);break
    for i,a in enumerate(P):
        near={kind[int(k)] for k in T.query(a['g'].buffer(9),predicate='intersects') if int(k) in kind};kind[i]=next((k for k in sorted(range(6),key=lambda k:(k*7+i*5)%6) if k not in near),i%6)
    dele=set();add=[]
    NEW={1:('街坊的吊床园','椰子树之间挂着吊床。谁先睡着，谁就负责看园子。'),2:('街坊的花圃','种来编花环的花，傍晚剪，早上卖。'),3:('养蜂的椰子园','蜂箱放在树荫下，蜜有一点椰子花的味道。'),4:('晒椰干的园子','椰子剖开，晒三天，榨油。'),5:('街坊的芭蕉和水果园','果子熟了挂一块红布，路过的人可以摘一个。')}
    for i,a in enumerate(P):
        k=kind[i];_M['orchards, kind %d'%k]+=1
        if not k: continue
        a['t'],a['d']=NEW[k];J=own[i];O=[j for j in J if PT[j][0]=='orange_t'];Q=[j for j in J if PT[j][0]=='palm'];WL=[j for j in J if PT[j][0]=='well'];an=a.get('a',0)
        if k!=4: dele|=set(WL[:1])
        if k==1:
            for m,j in enumerate(O): dele.add(j);m%4==1 and add.append(('hammock',PT[j][1],PT[j][2],an+(m%3-1)*.3,1))
            for j in WL: add.append(('tableset',*PT[j][1:3],an,.9))
        elif k==2:
            for m,j in enumerate(O): dele.add(j);add.append((('flowerbed','blooms','flowerbed','roundbed')[(m+i)%4],PT[j][1],PT[j][2],an,(.75,.9,.7,.4)[(m+i)%4]))
            for j in WL: add.append(('barrow',*PT[j][1:3],an,1))
        elif k==3:
            for m,j in enumerate(O): m%3==0 and (dele.add(j),add.append(('hive',PT[j][1],PT[j][2],an,1)))
            dele|=set(Q[::3])
        elif k==4:
            for m,j in enumerate(O): dele.add(j);m%2==0 and add.append((('rack','crate','rack','barrel')[m//2%4],PT[j][1],PT[j][2],an,.8))
        elif k==5:
            for m,j in enumerate(Q): m%2 and (dele.add(j),add.append(('banana',PT[j][1],PT[j][2],m*.9,1)))
            for j in WL: add.append(('pottedtree',*PT[j][1:3],0,1))
    PT[:]=[p for j,p in enumerate(PT) if j not in dele]+add
@_l25(518)
def _():                                                   # the drying grounds of 染井村: every one hung its own way
    P=[a for a in AR if a['k']=='park' and Point(22200,13010).distance(a['g'])<260];rr=_r5.Random(518);n=0
    for m,a in enumerate(P):
        J=[j for j,p in enumerate(PT) if p[0]=='cloth' and a['g'].contains(Point(p[1:3]))]
        if len(J)<14: continue
        n+=1;c=a['g'].centroid;an=PT[J[0]][3];u=(math.cos(an),math.sin(an));v=(-u[1],u[0]);dele=set()
        for j in J:
            p=PT[j];x,y=p[1]-c.x,p[2]-c.y;s,t=x*u[0]+y*u[1],x*v[0]+y*v[1]
            if n==1 and abs(t)<4.5: dele.add(j)                                   # a way through the middle
            elif n==2 and s>3: dele.add(j)                                       # half of it for the vats
            elif n==3 and math.hypot(s,t)<9: dele.add(j)                         # a ring round the well
        PT[:]=[p for j,p in enumerate(PT) if j not in dele]
        at=lambda s,t:(c.x+u[0]*s+v[0]*t,c.y+u[1]*s+v[1]*t)
        if n==2: PT.extend([('barrel',*at(6+2.2*i,-6+4*j),0,1) for i in range(4) for j in range(4) if (i+j)%3]+[('bench',*at(12,9),an,1),('barrow',*at(5,10),an,1)])
        if n==3: PT.extend([('well',c.x,c.y,0,1),('bench',*at(4,3),an,1),('bench',*at(-4,-3),an+math.pi,1),('barrel',*at(2.6,-3),0,1),('sakura',*at(-5,4.5),0,.8)])
        if n==1: PT.extend([('lantern',*at(-13+6.5*i,(-1)**i*2.2),0,1) for i in range(5)])
        _M['drying grounds of their own']+=1
@_l25(523)
def _(): r=_road((22168,13048),(22201,13069),'path');math.dist(r['l'].coords[0][:2],(22168,13048))+math.dist(r['l'].coords[-1][:2],(22201,13069))<6 and (RD.remove(r),_M.update({'second way to the drying ground gone':1}))
@_l25(38)
def _():                                                   # one tunnel, one mouth: the line runs under the hill right to the ladder of tracks
    import numpy as _n5
    P=(6125.9,10654.46);t=next(r for r in W['rails'] if r.get('n')=='南环线' and math.dist(r['l'].coords[0][:2],(6120.6,10614.8))<1)
    D=math.dist(P,t['l'].coords[0][:2]);n0=len(t['l'].coords[0]);t['l']=LineString([P if n0==2 else (*P,t['l'].coords[0][2]),*t['l'].coords]);a=min(t['tn'],key=lambda u:u.distance(Point(6120.6,10614.8)));i=t['tn'].index(a);c=[q[:2] for q in a.coords]
    if math.dist(c[-1],(6120.6,10614.8))<math.dist(c[0],(6120.6,10614.8)): c=c[::-1]
    t['tn'][i]=LineString([P,*c])
    if 'vs' in t: t['vs']=_n5.concatenate([[0],_n5.asarray(t['vs'])+D]);t['vz']=_n5.concatenate([[23.39],t['vz']]);t['vg']=_n5.concatenate([[40.],t['vg']]);t['vk']=_n5.concatenate([[t['vk'][0]],t['vk']])
    for r in W['rails']:
        if r.get('sd') and math.dist(r['l'].coords[0][:2],P)<1 and r.get('tn'): r['tn']=[u for u in r['tn'] if u.distance(Point(P))>3]
    _M['one tunnel mouth instead of three']+=1
@_l25(1241)
def _():                                                   # the seaside walk goes on over the beach on boards where the sea wall has a gap
    Q=[a for a in AR if a['k']=='quay' and a['g'].distance(Point(6262,11285))<260 and a['g'].area>60];n=0
    for i,a in enumerate(Q):
        for b in Q[i+1:]:
            d=a['g'].distance(b['g'])
            if not 1<d<34: continue
            p,q=nearest_points(a['g'],b['g']);l=LineString([(p.x,p.y),(q.x,q.y)])
            if any(l.crosses(c['g']) for c in Q if c is not a and c is not b): continue
            l=LineString([l.interpolate(-0.0),l.interpolate(l.length)]);u=((q.x-p.x)/d,(q.y-p.y)/d);l=LineString([(p.x-u[0]*2.4,p.y-u[1]*2.4),(q.x+u[0]*2.4,q.y+u[1]*2.4)])
            if any(h['g'].distance(l)<2.2 for h in BL if abs(h['g'].centroid.x-p.x)<60 and abs(h['g'].centroid.y-p.y)<60): continue
            AR.append(dict(k='boardwalk',g=l.buffer(2.1,cap_style=2),pri=2.7));_clear(l.buffer(3),('lamp',));n+=1
    _M['seaside walk joined over the beach']+=n
@_l25(832)
def _():                                                   # the blind channel of the bird marsh ends in a pool for the ducks
    a=next(a for a in AR if a['k']=='water' and a['g'].area>9000 and a['g'].distance(Point(4400,9620))<60);a['g']=a['g'].union(_afl.rotate(_afl.scale(Point(4441,9623).buffer(1),14,9.5),35)).buffer(2.5).buffer(-2.5);PT.extend([('duck',4442,9624,1,1),('lily',4437,9620,0,1),('reeds',4452,9630,1,1.2),('reeds',4433,9632,2,1.1)]);_M['blind channel ends in a pool']+=1
@_l25(502)
def _():
    r=_road((4321,11710),(4309,11749),'path');c=[p[:2] for p in r['l'].coords]
    if r['l'].length<60 and math.dist(c[0],(4321,11710))<3: r['l']=LineString([c[0],(4323.5,11717),(4320.5,11726.5),(4313.5,11736),c[-1]]);_M['shaky path made straight']+=1
def _join5(P,cls=('track','lane','rural','street','main','path'),R=420,c='track',w=2.6,avoid=()):   # a way from P to the nearest road that can be reached over open ground
    B9=P.buffer(R);ob=[b['g'].buffer(2) for b in BL if b['g'].intersects(B9)]+[a['g'] for a in AR if a['k'] in('water','lake','moat','canalw','yard','reedbed',*avoid) and a['g'].intersects(B9) and not a['g'].contains(P)]+[l['l'].buffer(1) for l in LN if l['k'] in('brook','canal','drain','ditch') and l['l'].intersects(B9)]+[r['l'].buffer(4) for r in W['rails'] if r['l'].intersects(B9)]+[r['l'].buffer(8) for r in RD if r['c'] in('hw','ramp') and r['l'].intersects(B9)]
    T=STRtree(ob);best=None
    for r in RD:
        if r['c'] not in cls or r['l'].length<25 or r['l'].distance(P)>R or r.get('br') and r['l'].length<80: continue
        s0=r['l'].project(P)
        for d in(0,-20,20,-45,45,-90,90,-140,140):
            q=r['l'].interpolate(max(0,min(r['l'].length,s0+d)));L0=P.distance(q)
            if L0<2 or best and L0>=best[0]: continue
            for bend in(.07,-.07,.16,-.16,.3,-.3):
                m=((P.x+q.x)/2-(q.y-P.y)*bend,(P.y+q.y)/2+(q.x-P.x)*bend);l=LineString([((1-u)**2*P.x+2*u*(1-u)*m[0]+u*u*q.x,(1-u)**2*P.y+2*u*(1-u)*m[1]+u*u*q.y) for u in [i/12 for i in range(13)]])
                if not len(T.query(l,predicate='intersects')): best=(L0,l,r);break
    if best is None: print('  late25 no way from',[round(v) for v in(P.x,P.y)]);return None
    l=best[1];_way(l,c,w);_clear(l.buffer(w/2+1.2),('lamp','bench'))
    for h in list(LN):
        if h['k'] in('hedge','fence','swale') and h['l'].intersects(l):
            LN.remove(h)
            for q in _line(h['l'].difference(l.buffer(w/2+1.6))): LN.append(dict(h,l=q))
    return l
@_l25('farm ways')
def _():
    for x,y in((15262,10040),(14735,9470),(12476,5560),(12541,5360)):
        F_=[a for a in AR if a['k'] in('farm','fr_apple','hayfield','swath','green') and a['g'].distance(Point(x,y))<30 and a['g'].area<90000]
        if not F_: print('  no field at',x,y);continue
        a=max(F_,key=lambda a:a['g'].area);g=a['g'];R=[r['l'] for r in RD if r['c'] in('track','lane','rural','main','street') and r['l'].distance(g)<420]
        if not R: continue
        e=nearest_points(g,min(R,key=lambda l:l.distance(g)))[0]
        l=_join5(e,avoid=('paddy',))
        if l is not None: _M['farm ways to the road']+=1;p=l.coords[0];PT.extend([('barrow',p[0]+2.6,p[1]+2,.5,1)])
@_l25('water works')
def _():
    a=min((a for a in AR if a['k'] in('lawn','yard') and a['g'].area>4000),key=lambda a:a['g'].distance(Point(8046,6267)));t=min((r for r in RD if r['c']=='trail'),key=lambda r:r['l'].distance(a['g']));p,q=nearest_points(a['g'],t['l']);k=t['l'].project(q);L0=p.distance(q)
    l=LineString([(p.x,p.y),((p.x+q.x)/2-(q.y-p.y)*.08,(p.y+q.y)/2+(q.x-p.x)*.08),(q.x,q.y)])
    if L0<120: _way(l,'track',3.2);_clear(l.buffer(2.6));_M['way to the water works']+=1
    for h in list(LN):
        if h['k'] in('hedge','fence') and h['l'].distance(l)<.6:
            LN.remove(h)
            for q in _line(h['l'].difference(l.buffer(2.6))): LN.append(dict(h,l=q))
@_l25('pastures')
def _():                                                   # two pastures at 半山驿 were twins: the lower one gets a rounded shape, a pond for the beasts and trees
    a=min((a for a in AR if a['k'] in('pasture','green','meadow','grass','turfgrass','paddock') and 2000<a['g'].area<30000),key=lambda a:a['g'].centroid.distance(Point(4960,7408)))
    if a['g'].centroid.distance(Point(4960,7408))>60: print('  pasture not found',a['k'],a['g'].centroid);return
    g0=a['g'];c=g0.centroid;f=[l for l in LN if l['k'] in('fence','ropef') and l['l'].distance(g0.exterior)<1.5 and l['l'].length>20];g=g0.buffer(-24).buffer(24).intersection(g0);a['g']=g
    if f:
        gate=[p for p in PT if 'gate' in p[0] and g0.buffer(3).contains(Point(p[1:3]))];cut=unary_union([Point(p[1:3]).buffer(3) for p in gate]) if gate else Point(c.x,c.y).buffer(.1)
        cut=unary_union([cut]+[b['g'].buffer(.6) for b in BL if b['g'].distance(g)<2])
        for l in f: LN.remove(l)
        for q in _line(LineString(g.exterior.coords).difference(cut)): LN.append(dict(f[0],l=q))
    w_=_afl.rotate(_afl.scale(Point(c.x+12,c.y-6).buffer(1),9,6),25);_clear(w_.buffer(2));AR.append(dict(k='water',g=w_,small=1));PT.extend([('reeds',c.x+20,c.y-4,0,1),('rock',c.x+4,c.y-11,0,1),('round',c.x-16,c.y+9,0,1.1),('round',c.x-11,c.y+13,2,.9)]);_M['pasture with a pond']+=1
@_l25('temple ways')
def _():                                                   # every temple yard has a stone way out to the street
    for q in W['pois']:
        if not any(n in str(q.get('n') or q.get('t') or '') for n in('鹤寿寺','雨音寺','眠风小堂','春杉小祠','落花寺')): continue
        P=Point(q['x'],q['y']);Y=[a for a in AR if a['k'] in('yard','court','gravelc','sandlot','plaza') and a['g'].contains(P) and a['g'].area<9000]
        if not Y: continue
        g=min(Y,key=lambda a:a['g'].area)['g'];cl=('street','lane','path','trail','ped','main','rural','alley');N9=[r for r in RD if r['c'] in cl and r['l'].distance(g)<60]
        if not N9 or min(r['l'].distance(g)-r['w']/2 for r in N9)<1.2 or any(a['k']=='pkwalk' and a['g'].distance(g)<.5 and not g.buffer(2).contains(a['g']) for a in AR if a['g'].distance(P)<90): continue
        e=nearest_points(g,min(N9,key=lambda r:r['l'].distance(g))['l'])[0];l=_join5(e,cl,70,'path',3.)
        if l is not None: _M['way from the street to a temple']+=1
@_l25('temple gates')
def _():
    r=min((r for r in RD if r['c']=='path' and r['l'].length<40),key=lambda r:r['l'].distance(Point(26208.5,11822)));c=[p[:2] for p in r['l'].coords]
    if r['l'].distance(Point(26208.5,11822))<4:
        if math.dist(c[0],(26208.5,11822))<math.dist(c[-1],(26208.5,11822)): c=c[::-1]
        r['l']=LineString([c[0],(26200.5,11822.6),(26204.2,11819),(26205.4,11813),(26208.4,11808.6)])
        for h in list(LN):
            if h['k'] in('fence','whitewall') and h['l'].distance(Point(26208.4,11808.6))<1.2:
                LN.remove(h)
                for q in _line(h['l'].difference(Point(26208.4,11808.6).buffer(1.9))): LN.append(dict(h,l=q))
        _M['temple way led to its gate']+=1
    l=LineString([(26204.8,11888.6),(26213,11898.5),(26221.5,11904)]);AR.append(dict(k='pkwalk',g=l.buffer(1.05,cap_style=2,join_style=1),pri=2.4));_clear(l.buffer(1.6));_M['temple way led to its gate']+=1
@_l25(668)
def _():                                                   # the bands of 野花坡 end in one round outline, not in torn strips
    F9=[a for a in AR if a['k'].startswith('flw_') and a['g'].distance(Point(9061,5780))<200 and a['g'].area>800];U=unary_union([a['g'].buffer(1) for a in F9]);H9=U.convex_hull;R=H9.buffer(-52).buffer(40);done9=Polygon()
    for a in sorted(F9,key=lambda a:a['g'].centroid.y):
        g=a['g'].buffer(9).intersection(R).difference(done9);done9=done9.union(g);q=_poly(g)
        if q: a['g']=max(q,key=lambda q:q.area)
    _M['flower bands with one outline']+=len(F9)
@_l25('washing')
def _():                                                   # a line of washing hangs in its own garden: never over the street, the pavement or a roof
    S9=[g for q in W['surf'].values() if isinstance(q,(list,tuple)) for g in q if hasattr(g,'geom_type') and g.geom_type in('Polygon','MultiPolygon')]
    ob=[r['l'].buffer(r['w']/2+.3) for r in RD if not r.get('tn')]+[b['g'].buffer(.2) for b in BL if b['k'] not in('canopy','arcade','footbridge')]+[a['g'] for a in AR if a['k'] in('walk','water','canalw','plaza')]+[l['l'].buffer(.3) for l in LN if l['k'] in('fence','hedge','lowwall','whitewall','stonewall')]
    T=STRtree(ob);LEN={'cloth':11.2,'linen':5.6};bad=0
    def hit(x,y,a,L): q=LineString([(x-math.cos(a)*L/2,y-math.sin(a)*L/2),(x+math.cos(a)*L/2,y+math.sin(a)*L/2)]).buffer(.5,cap_style=2);return len(T.query(q,predicate='intersects'))
    drop=set()
    for i,p in enumerate(PT):
        if p[0] not in LEN: continue
        L=LEN[p[0]]*p[4]
        if not hit(p[1],p[2],p[3],L): continue
        bad+=1;best=None
        for m in(1,.8,.62,.48):
            for d in(0,1.5,3,4.5):
                for w in range(8 if d else 1):
                    x,y=p[1]+d*math.cos(w*.785),p[2]+d*math.sin(w*.785)
                    for t in(0,1.571,.785,-.785,.39,-.39,1.18,-1.18):
                        if not hit(x,y,p[3]+t,L*m): best=(p[0],x,y,p[3]+t,p[4]*m);break
                    if best: break
                if best: break
            if best: break
        if best: PT[i]=best;_M['washing hung inside the garden']+=1
        else: drop.add(i);_M['washing without room gone']+=1
    PT[:]=[p for i,p in enumerate(PT) if i not in drop]
@_l25('things on roads')
def _():                                                   # nothing big lies on a carriageway or half under a house
    import json as _j9
    t=open('/tmp/h/site/things.js').read();T0=_j9.loads(t[t.index('{'):t.rindex('}')+1]);KD={'logs','hedge','flowerbed','pebbles','greens','reeds','hay','blooms','boat','sled','reedstack','mushlog','drift','camel','taps','tools','cont_b','cont_r','skip_g','bench','umbrella','forklift','logpile','stone','tableset','hammock','crate','barrow','hive'}
    R=[r['l'].buffer(max(.6,r['w']/2-.6),cap_style=2) for r in RD if r['c'] in('main','street','lane','rural') and not r.get('tn')];T=STRtree(R);B=[b['g'].buffer(-.6) for b in BL if b['k'] not in('canopy','arcade','footbridge','cloud','tree_house')];BT=STRtree(B);out=set()
    for i,p in enumerate(PT):
        if p[0] not in KD or p[0] not in T0: continue
        w,h=T0[p[0]][2]*p[4]*.42,T0[p[0]][3]*p[4]*.42
        if max(w,h)<.7: continue
        g=_afl.translate(_afl.rotate(box(-w,-h,w,h),p[3],origin=(0,0),use_radians=True),p[1],p[2])
        if sum(T.geometries[k].intersection(g).area for k in T.query(g,predicate='intersects'))>.25*g.area or sum(BT.geometries[k].intersection(g).area for k in BT.query(g,predicate='intersects'))>.2*g.area: out.add(i);_M['things off roads and roofs']+=1
    PT[:]=[p for i,p in enumerate(PT) if i not in out]
@_l25('lanes kept free')
def _():
    n=len(PT);PT[:]=[p for p in PT if not((p[0]=='ballcourt' and math.dist(p[1:3],(25662.5,10528.9))<1.5) or (p[0] in('bay','car','van') and 25346<p[1]<25350 and 9836<p[2]<9848))];_M['things off a lane']+=n-len(PT)
    AR[:]=[a for a in AR if not(a['k']=='court' and 100<a['g'].area<150 and a['g'].distance(Point(25662.5,10528.9))<2)]
    D=next(a for a in AR if a['k']=='court' and a['g'].contains(Point(23840,13029)));r=next(r for r in RD if r.get('n')=='仓库路');e=nearest_points(D['g'],r['l'].intersection(Point(23846,13040).buffer(30)))[0];q=r['l'].interpolate(r['l'].project(e));d=math.dist((e.x,e.y),(q.x,q.y));u=((q.x-e.x)/d,(q.y-e.y)/d)
    l=LineString([(e.x-u[0]*1.5,e.y-u[1]*1.5),(q.x-u[0]*(r['w']/2-.1),q.y-u[1]*(r['w']/2-.1))]);AR.append(dict(k='asphalt',g=l.buffer(3.1,cap_style=2),pri=3.6))
    for h in list(LN):
        if h['k'] in('fence','hedge','lowwall') and h['l'].distance(l)<.8:
            LN.remove(h)
            for q9 in _line(h['l'].difference(l.buffer(3.6))): LN.append(dict(h,l=q9))
    _clear(l.buffer(3),());_M['way out for the trolley buses']+=1
@_l25('folds')
def _():                                                   # a drain that folds back on itself, or loops out of a brook into the same brook
    WT=[l for l in LN if l['k'] in('brook','drain','canal','ditch')]
    for l in list(WT):
        if l['k'] not in('drain','ditch') : continue
        c=l['l'];L0=c.length;s=0;f=None
        while s<L0-6:
            e=min(L0,s+25);d=c.interpolate(s).distance(c.interpolate(e))
            if e-s>9 and d<(e-s)*.62:
                f=(s,e);break
            s+=1.5
        if not f: continue
        a,b=Point(c.coords[0]),Point(c.coords[-1]);oth=[o['l'] for o in WT if o is not l and o['l'].distance(c)<9];tie=lambda p:min((o.distance(p) for o in oth),default=99);m=(f[0]+f[1])/2;q=c.interpolate(m)
        if l['k']=='ditch' and L0>60: continue
        if L0<60 and tie(a)<9 and tie(b)<9: LN.remove(l);n='drains looping back gone'
        elif m<34: l['l']=substring(c,min(L0-3,m+2),L0);n='folded ends of drains cut'
        elif m>L0-34: l['l']=substring(c,0,max(3,m-2));n='folded ends of drains cut'
        elif L0<100: l['l']=substring(c,0,m-1) if tie(a)<tie(b) or a.distance(Point(q))>0 and tie(a)==tie(b) and _LAND5.boundary.distance(a)<_LAND5.boundary.distance(b) else substring(c,m+1,L0);n='doubled drains made one'
        else: continue
        _M[n]+=1;print('  fold',l['k'],round(q.x),round(q.y),round(L0),n)
print('late25',dict(_M),flush=True)
