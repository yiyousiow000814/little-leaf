# the ground round the way down to an underground car park: no remains of an old yard, one lawn or paved court, a path from the stairs to the street
import math,random,collections,json
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,nearest_points
from shapely.strtree import STRtree
_u=collections.Counter()
def ps(g,t='Polygon'): return [u for u in getattr(g,'geoms',[g]) if u.geom_type==t and not u.is_empty]
def uu(L):
    L=[g for g in L if not g.is_empty]
    if not L: return Polygon()
    try: return unary_union(L)
    except Exception: return shapely.union_all([g.buffer(0) for g in L],grid_size=.01)
SI=[q for q in json.load(open('/tmp/h/sites52.json')) if q['kd'] in('ug','tw')]
BT=STRtree([b['g'] for b in BL]);AT=STRtree([a['g'] for a in AR]);LT=STRtree([l['l'] for l in LN]);PTT=STRtree([Point(p[1:3]) for p in PT]);HARD=[g for m in S['m'] for g in S['m'][m]];MT=STRtree(HARD);WT=STRtree(S['w']);FT=STRtree(S['f'])
YARD={'garden','jgarden','court','court_d','yard','sandlot','snowlot','lawn','gravelc','moss','mossbed','raked'};BED={'veg','vegbed','flower','stall_k'};WALL={'fence','hedge','lowwall','whitewall','mudwall','stonewall','adobewall','wall2','wall'};HOME={'house','machiya','stone','cabin','adobe','chalet','shop_b','tower_b','hut','shop','gassho','public','school','station','market','hospital','temple','funaya','cloud','tree_house','ware','factory','barn'}
goneA=set();goneP=set();goneB=set();newA=[];newP=[];wcut=collections.defaultdict(list);acut=collections.defaultdict(list)
FIX={'lamp','signal','walksig','hydrant','dropw','dropk','tactile','busbox','grate','psign'}
for q in SI:
    x,y=q['x'],q['y'];t=q['t'];n=q['n'];w,d=q['size'];F=lambda u,v:(x+t[0]*u+n[0]*v,y+t[1]*u+n[1]*v);R=Polygon([F(-w/2,-d/2),F(w/2,-d/2),F(w/2,d/2),F(-w/2,d/2)]);z=R.buffer(22);zb=box(*z.bounds);old=[]
    for i in AT.query(R.buffer(.6),predicate='intersects'):
        a=AR[int(i)]
        if a['k'] in YARD|BED:
            hb=[int(j) for j in BT.query(a['g'],predicate='dwithin',distance=1.2) if BL[int(j)]['k'] in HOME and BL[int(j)]['g'].area>34]
            if a['k'] in YARD and not hb and a['g'].area<900: goneA.add(int(i));old.append(a['g']);_u['yards without a house taken away']+=1
            elif a['k'] in BED and a['g'].intersection(R).area>.5: goneA.add(int(i));_u['beds']+=1
            elif a['k'] in YARD: acut[int(i)].append(R.buffer(.45,join_style=2));_u['yards cut to size']+=1
    O=uu(old)
    for i in AT.query(O,predicate='intersects') if old else []:
        a=AR[int(i)]
        if a['k'] in BED and O.contains(a['g'].centroid): goneA.add(int(i))
    for i in BT.query(O.buffer(4) if old else R,predicate='intersects'):
        b=BL[int(i)]
        if b['k']=='shed' and b['g'].distance(R)<9 and not b.get('n') and not any(BL[int(j)]['k'] in HOME and BL[int(j)]['g'].area>34 for j in BT.query(b['g'],predicate='dwithin',distance=7)): goneB.add(int(i));_u['sheds of nobody']+=1
    zone=uu([R.buffer(.7,join_style=2),O.buffer(.9)])
    for i in LT.query(zone,predicate='intersects'):
        if LN[int(i)]['k'] in WALL: wcut[int(i)].append(zone)
    for i in PTT.query(uu([R.buffer(.2),O]),predicate='intersects'):
        p=PT[int(i)]
        if p[0] in FIX or p[0].startswith(('neon','bs_','zeb','sp_')): continue
        if R.buffer(.2).contains(Point(p[1:3])) or p[0] not in('round','pine','sakura','ginkgo','redmaple','birch','palm','lamp'): goneP.add(int(i));_u['things']+=1
    # the free ground round it, up to the pavements and the yards beside it
    occ=[R]+[b['g'] for j in BT.query(zb,predicate='intersects') if int(j) not in goneB for b in[BL[int(j)]]]+[AR[int(j)]['g'] if not int(j) in acut else AR[int(j)]['g'].difference(uu(acut[int(j)])) for j in AT.query(zb,predicate='intersects') if int(j) not in goneA and AR[int(j)]['k'] not in('urban','glade','meadow','graze','longgrass','swath','walk','tact')]
    hard=uu([shapely.clip_by_rect(G[int(j)],*zb.bounds) for T,G in((MT,HARD),(WT,S['w']),(FT,S['f'])) for j in T.query(zb,predicate='intersects')])
    tr=[r['l'].buffer(r['w']/2+.2) for r in RD if not r.get('gone') and r['c'] in('track','trail','path','steps','ped','alley') and r['l'].distance(R)<30]
    free=zb.difference(uu(occ+[hard]+tr).buffer(.3,join_style=2).buffer(-.3,join_style=2));L=[u for u in ps(free) if u.distance(R)<.5 and not u.intersects(zb.exterior) and u.area<620]
    wild=[u for u in ps(free) if u.distance(R)<.5 and u.intersects(zb.exterior)]
    G=L+[u for w_ in wild for u in ps(w_.intersection(R.buffer(5,join_style=2))) if u.area>4 and u.distance(R)<.5]
    paved=q['st'] in('city','sand')
    G=[u for g in G for u in ps(g.buffer(-.7).buffer(.7)) if u.area>5]
    for g in G: newA.append(dict(k='gravelc' if q['st']=='sand' else 'lawn',g=g,a=0,pri=2.0));_u['lawns']+=1
    # path: out of the stair house to the nearest pavement or street path
    U=uu(G+[R]);best=None
    B_=uu([b['g'].buffer(.7) for j in BT.query(zb,predicate='intersects') if int(j) not in goneB for b in[BL[int(j)]]]);ram=Polygon([F(-w/2-.1,-d/2),F(w/2+.1,-d/2),F(w/2+.1,d/2-6),F(-w/2-.1,d/2-6)])
    way=hard.difference(R.buffer(.5));pvO=uu([a['g'] for a in[AR[int(j)] for j in AT.query(zb,predicate='intersects') if int(j) not in goneA] if a['k'] in('garden','jgarden','court','veg','vegbed','paddy','water')])
    if not way.is_empty:
        for u,v,m in((w/2,d/2-3,(1,0)),(-w/2,d/2-3,(-1,0)),(0,d/2,(0,1))):
            a=F(u-m[0]*.4,v-m[1]*.4);b=F(u+m[0]*1.4,v+m[1]*1.4)
            C=[nearest_points(Point(b),way)[1]];ray=LineString([a,F(u+m[0]*26,v+m[1]*26)]).intersection(way)
            if not ray.is_empty: C.append(nearest_points(Point(a),ray)[1])
            for s in(-1,1):                                              # along the side of the ramp back to the street
                if m[0]: 
                    e=F(u+m[0]*1.4,-d/2);r2=LineString([b,F(u+m[0]*1.4,-d/2-9)]).intersection(way)
                    if not r2.is_empty: C.append(nearest_points(Point(b),r2)[1])
            for c in C:
                e=LineString([b,(c.x,c.y)]);ex=((c.x-b[0])/(e.length or 1),(c.y-b[1])/(e.length or 1));l=LineString([a,b,(c.x+ex[0]*.4,c.y+ex[1]*.4)])
                cost=l.length+30*e.buffer(.8).intersection(ram).area+60*l.intersection(B_).length+8*l.intersection(pvO).length
                if best is None or cost<best[0]: best=(cost,l)
    if best and best[0]<60:
        g=best[1].buffer(.8,cap_style=2,join_style=1).difference(R);newA+=[dict(k={'town':'dvf','city':'dvc','wood':'dvs','stone':'dvs','sand':'dvf'}.get(q['st'],'dvf'),g=u,a=0,pri=3.32) for u in ps(g) if u.area>.3];_u['paths from the stairs']+=1
        for i in LT.query(g,predicate='intersects'):
            if LN[int(i)]['k'] in WALL: wcut[int(i)].append(g.buffer(.3))
        for i in PTT.query(g.buffer(.3),predicate='contains'):
            if PT[int(i)][0] not in FIX and not PT[int(i)][0].startswith(('neon','bs_','zeb','sp_')): goneP.add(int(i))
    else: _u['no path found']+=1;print('no path',q['kd'],round(x),round(y),best and round(best[0]))
    rg=random.Random(int(x));pg=best[1].buffer(1.6) if best else Point(0,0)
    for g in G:
        if q['st']=='sand' or g.area<40: continue
        for _ in range(min(3,int(g.area/45))):
            for k in range(20):
                b=g.bounds;p=Point(rg.uniform(b[0],b[2]),rg.uniform(b[1],b[3]))
                if g.buffer(-1.9).contains(p) and not pg.contains(p) and all(math.dist((p.x,p.y),z_[1:3])>5 for z_ in newP) and not any(PT[int(i)][0] in('round','pine','sakura','lamp','ginkgo','redmaple') for i in PTT.query(p,predicate='dwithin',distance=3.6)): newP.append(('round',round(p.x,2),round(p.y,2),round(rg.random()*6,2),round(rg.uniform(.55,.85),2)));_u['trees']+=1;break
for i,c in acut.items():
    if i in goneA: continue
    P=[u for u in ps(AR[i]['g'].difference(uu(c)).buffer(-.3).buffer(.3)) if u.area>2.5];AR[i]['g']=max(P,key=lambda u:u.area) if P else Polygon();newA+=[dict(AR[i],g=u) for u in P if u is not AR[i]['g']]
ex=[]
for i,c in wcut.items():
    l=LN[i]['l'];q=[u for u in ps(l.difference(uu(c)),'LineString') if u.length>1.9];LN[i]['l']=q[0] if q else LineString([(0,0),(0,.01)]);ex+=[dict(LN[i],l=u) for u in q[1:]]
LN.extend(ex);AR[:]=[a for i,a in enumerate(AR) if i not in goneA and not a['g'].is_empty]+newA;BL[:]=[b for i,b in enumerate(BL) if i not in goneB];PT[:]=[p for i,p in enumerate(PT) if i not in goneP]+newP;print(dict(_u),flush=True)
